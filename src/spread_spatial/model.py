"""Neural programme means with whole-vector, cross-fitted reference residuals."""
from dataclasses import dataclass
from hashlib import sha256
import numpy as np
from scipy.spatial.distance import cdist
from .statistics import DepthLaw, _array, _depth, _labels, balanced_prior, rescale_draws


def _integer(value, name, minimum=1):
    if (
        isinstance(value, (bool, np.bool_))
        or not isinstance(value, (int, np.integer))
        or value < minimum
    ):
        raise ValueError(f"{name} must be an integer >= {minimum}")
    return int(value)


def _train(x, y, w, width, steps, seed):
    import torch
    from torch import nn

    # CPU only. Preserve the calling application's random state.
    with torch.random.fork_rng(devices=[]):
        torch.random.default_generator.manual_seed(seed)
        model = nn.Sequential(
            nn.Linear(x.shape[1], width),
            nn.SiLU(),
            nn.Linear(width, width),
            nn.SiLU(),
            nn.Linear(width, y.shape[1]),
        ).float()
        opt = torch.optim.Adam(model.parameters(), lr=0.001, weight_decay=1e-4)
        xt, yt, wt = (torch.tensor(a, dtype=torch.float32) for a in (x, y, w))
        for _ in range(steps):
            i = torch.multinomial(wt, 128, replacement=True)
            loss = (model(xt[i]) - yt[i]).square().mean()
            if not torch.isfinite(loss):
                raise FloatingPointError("Non-finite loss. Check feature and target scales.")
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
    return model.eval()


def _forward(net, x):
    import torch

    with torch.no_grad():
        return net(torch.tensor(x, dtype=torch.float32)).numpy().astype(float)


def _blocks(groups, slides, folds):
    if folds is None:
        labels = sorted(set(slides), key=lambda v: sha256(v.encode()).hexdigest())
        mapping = {v: i % 3 for i, v in enumerate(labels)}
        f = np.array([mapping[v] for v in slides])
    else:
        f = np.asarray(folds)
        if f.shape != groups.shape or f.dtype.kind not in "iu" or np.min(f) < 0:
            raise ValueError("folds must be non-negative integer labels, one per row")
    if len(np.unique(f)) < 2:
        raise ValueError("Cross-fitting requires at least two folds")
    for label, values in [("donor", groups), ("slide", slides)]:
        pairs = set(zip(values, f))
        if len(pairs) != len(set(values)):
            raise ValueError(f"A {label} occurs in multiple folds")
    return f


@dataclass(frozen=True)
class Prediction:
    """Samples, means, reference row indices and pre-sampling effective reference size."""

    mean: np.ndarray
    samples: np.ndarray
    indices: np.ndarray
    effective_size: np.ndarray

    def shuffled(self, seed=0):
        """Break programme dependence while retaining every univariate sample."""
        return np.random.default_rng(seed).permuted(self.samples, axis=1)


class SPREAD:
    """Fit a single reference model to prepared spatial features and target scores.

    All target scores must be in the desired prediction units. Use a common
    training-only standardisation for the WT analysis. Donor IDs define priors.
    Specify slide IDs or integer fold assignments for cross-fitting.
    """

    def __init__(self, *, n_neighbors=256, n_draws=64, steps=100, width=64, seed=11):
        self.n_neighbors = _integer(n_neighbors, "n_neighbors")
        self.n_draws = _integer(n_draws, "n_draws", 2)
        self.steps = _integer(steps, "steps")
        self.width = _integer(width, "width")
        self.seed = _integer(seed, "seed", 0)

    def fit(self, x, y, groups, *, slides=None, folds=None, depth=None):
        """Learn the mean and residual library from training rows only.

        Passing depth estimates a full-input law from out-of-fold errors.
        For separately estimated or paired-mask laws, use law= at prediction.
        """
        x = _array(x, 2, "x").astype(np.float32)
        y = _array(y, 2, "y").astype(np.float32)
        if len(y) != len(x):
            raise ValueError("Training inputs and targets must have equal length")
        g = _labels(groups, len(x))
        sl = g if slides is None else _labels(slides, len(x), "slides")
        cf = _blocks(g, sl, folds)
        if depth is not None:
            depth = _depth(depth, len(x))
        w = (balanced_prior(g) * len(x)).astype(np.float32)
        prior = w / w.sum()
        centre = (x * prior[:, None]).sum(0)
        scale = np.maximum(np.sqrt(((x - centre) ** 2 * prior[:, None]).sum(0)), 1e-4)
        ref = (x - centre) / scale
        net = _train(ref, y, w, self.width, self.steps, self.seed)
        predicted = np.empty_like(y)
        for k in np.unique(cf):
            tr = cf != k
            model = _train(ref[tr], y[tr], w[tr], self.width, self.steps, self.seed + int(k))
            predicted[~tr] = _forward(model, ref[~tr])
        r = (y - predicted).astype(float)
        depth_law = None if depth is None else DepthLaw.fit(r, r, depth, depth, g)
        self.network_ = net
        self.centre_, self.scale_ = centre, scale
        self.reference_ = ref.astype(float)
        # Use the same global centre as the reference library. Sampling centres again.
        self.residuals_ = r - (r * prior[:, None]).sum(0) / prior.sum()
        self.groups_, self.slides_, self.folds_ = g.copy(), sl.copy(), cf.copy()
        self.prior_, self.depth_law_ = prior, depth_law
        return self

    def _transform(self, x):
        if not hasattr(self, "network_"):
            raise RuntimeError("Call fit before prediction")
        x = _array(x, 2, "query")
        if x.shape[1] != len(self.centre_):
            raise ValueError("Query features differ from the reference")
        return (x.astype(np.float32) - self.centre_) / self.scale_

    def predict(self, x):
        """Predict the conditional mean. No measured target is used."""
        return _forward(self.network_, self._transform(x))

    def _match(self, x):
        k = min(len(self.reference_), self.n_neighbors)
        d = cdist(x, self.reference_, metric="sqeuclidean")
        idx = np.argpartition(d, k - 1, axis=1)[:, :k]
        local = np.take_along_axis(d, idx, axis=1)
        h2 = np.maximum(1e-6, np.median(local, axis=1))[:, None]
        w = np.exp(-local / (2 * h2)) * self.prior_[idx]
        return idx, w / w.sum(1, keepdims=True)

    def reference_weights(self, x):
        """Return (indices, local probabilities) for each query."""
        return self._match(self._transform(x))

    def predict_distribution(self, x, depth, *, law=None, seed=None, uniforms=None, batch_size=128):
        """Draw complete residual vectors, centre them and correct their scales.

        'uniforms' provides fixed stratified quantiles for exact numerical replay.
        Use a separate fitted law per retained fraction when thinning counts.
        """
        q = self._transform(x)
        d = _depth(depth, len(q))
        batch_size = _integer(batch_size, "batch_size")
        law = self.depth_law_ if law is None else law
        if not isinstance(law, DepthLaw):
            raise ValueError("Fit with depth= or supply a fitted DepthLaw")
        variance = law.variance(d)
        if variance.shape[1] != self.residuals_.shape[1]:
            raise ValueError("Depth law and target dimensions differ")
        if uniforms is None:
            rng = np.random.default_rng(self.seed if seed is None else seed)
            uniforms = (np.arange(self.n_draws) + rng.random((len(q), self.n_draws))) / self.n_draws
        else:
            uniforms = _array(uniforms, 2, "uniforms")
            if (
                uniforms.shape != (len(q), self.n_draws)
                or (uniforms < 0).any()
                or (uniforms >= 1).any()
            ):
                raise ValueError("Supply one quantile in [0,1) per query and draw")
        mu = _forward(self.network_, q)
        picks = np.empty(uniforms.shape, dtype=np.int64)
        ess = np.empty(len(q))
        for start in range(0, len(q), batch_size):
            sl = slice(start, start + batch_size)
            ids, w = self._match(q[sl])
            ess[sl] = 1 / np.square(w).sum(1)
            cw = w.cumsum(1)
            cw[:, -1] = 1
            ix = np.stack(
                [np.searchsorted(row, u, side="right") for row, u in zip(cw, uniforms[sl])]
            )
            picks[sl] = np.take_along_axis(ids, ix, axis=1)
        draws = rescale_draws(mu, self.residuals_[picks], variance)
        return Prediction(mu, draws, picks, ess)
