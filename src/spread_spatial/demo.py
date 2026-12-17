"""Synthetic sections for an offline installation check."""
import numpy as np
from .features import SpatialFeatures, section_neighbors
from .workflow import run_spread
from .statistics import DepthLaw
from .model import SPREAD

FRACTIONS = (1.0, 0.75, 0.5, 0.25, 0.1)


def synthetic_sections(seed=4):
    """Simulate 12 sections and disjoint input and target channels."""
    rng = np.random.default_rng(seed)
    groups = np.repeat(np.arange(12), 16)
    xy = np.tile(np.indices((4, 4)).reshape(2, -1).T, (12, 1))
    latent = rng.normal(size=(12, 3))[groups] * 0.3 + rng.normal(size=(len(xy), 3))
    latent[:, :2] += (xy - 1.5) * 0.4
    depth = rng.integers(800, 8000, len(groups))
    p = latent @ rng.normal(scale=0.35, size=(3, 11))
    p = np.exp(p - p.max(1, keepdims=True))
    counts = np.array([rng.multinomial(d, v / v.sum()) for v, d in zip(p, depth)])
    c = latent @ rng.normal(scale=0.42, size=(3, 14)) + rng.normal(scale=0.3, size=(len(xy), 14))
    return xy, groups, counts, c


def example_inputs(fraction=1.0, seed=4):
    """Prepared data for a single synthetic count setting, with targets fixed."""
    if fraction not in FRACTIONS:
        raise ValueError(f"Choose a fraction in {FRACTIONS}")
    xy, groups, x, y = synthetic_sections(seed)
    train = groups < 7
    inner = (groups >= 7) & (groups < 9)
    cal = (groups >= 9) & (groups < 11)
    test = groups == 11
    y = (y - y[train].mean(0)) / np.maximum(0.1, y[train].std(0))

    def counts(mask, f, rng_seed):
        a = np.random.default_rng(rng_seed).binomial(x[mask], f)
        d = a.sum(1)
        if not (d > 0).all():
            raise ValueError("Zero exposure in a simulated section")
        return np.log1p(1e4 * a / d[:, None]), d

    def graph(mask):
        return section_neighbors(xy[mask], groups[mask])

    ft = SpatialFeatures().fit(counts(train, 1.0, 0)[0], graph(train), groups[train])

    def view(mask, f, rng_seed):
        a, d = counts(mask, f, rng_seed)
        return ft.transform(a, graph(mask)), d

    full, df = view(train, 1.0, seed)
    thin, dt = view(train, 0.25, seed + 1)
    arrays = dict(
        train_x=np.vstack([full, thin]),
        train_y=np.tile(y[train], (2, 1)),
        train_groups=np.tile(groups[train], 2),
        train_depth=np.r_[df, dt],
    )
    # Two additional, disjoint training sections supply paired error estimates.
    inner_fit = SPREAD(steps=30).fit(arrays["train_x"], arrays["train_y"], arrays["train_groups"])
    x1, d1 = view(inner, fraction, seed + 2)
    x2, d2 = view(inner, fraction, seed + 3)
    law = DepthLaw.fit(
        y[inner] - inner_fit.predict(x1), y[inner] - inner_fit.predict(x2), d1, d2, groups[inner]
    )
    arrays["law"] = np.stack([law.a, law.b, law.v])
    for name, ix, rs in [("cal", cal, seed + 4), ("query", test, seed + 5)]:
        arrays[name + "_x"], arrays[name + "_depth"] = view(ix, fraction, rs)
        arrays[name + "_groups"] = groups[ix]
        arrays[name + "_y"] = y[ix]
    return arrays


def demo(fraction=1.0):
    """Summarise a synthetic fit. These numbers are only an installation check."""
    data = example_inputs(fraction)
    result = run_spread(data, steps=30)
    y = data["query_y"]
    covered = ((y >= result["lower"]) & (y <= result["upper"])).all(1)
    return dict(
        source="synthetic",
        fraction=fraction,
        sample_shape=list(result["samples"].shape),
        mean_energy=float(result["energy"].mean()),
        joint_coverage=float(covered.mean()),
        mean_width=float((result["upper"] - result["lower"]).mean()),
    )
