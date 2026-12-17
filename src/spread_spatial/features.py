"""Disjoint gene panels and neighbourhood features for spatial RNA."""
import csv
from dataclasses import dataclass
from hashlib import sha256
from importlib.resources import files
import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.distance import pdist
from .statistics import _array, _labels, _depth, balanced_prior
from .model import _integer


def programme_panel():
    """Gene names and their roles. The panel contains no expression values."""
    path = files("spread_spatial") / "data" / "programmes.csv"
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


@dataclass(frozen=True)
class Scores:
    inputs: np.ndarray
    targets: np.ndarray | None
    depth: np.ndarray
    input_names: tuple
    target_names: tuple


def programme_scores(counts, genes, *, species="mouse", include_targets=True, exposure=None):
    """Score a dense raw count matrix in panel order.

    Supply the full gene list or explicit input-plus-background exposure.
    Score the original targets once before thinning the input.
    """
    if species not in ("mouse", "human"):
        raise ValueError("species must be 'mouse' or 'human'")
    x = _array(counts, 2, "counts")
    if (x < 0).any():
        raise ValueError("Raw counts must be non-negative")
    symbols = _labels(genes, x.shape[1], "genes")
    ix = {g: i for i, g in enumerate(symbols)}
    if len(ix) != len(symbols):
        raise ValueError("Gene names must be unique")
    records = programme_panel()
    key = species + " symbol"
    excluded = {r[key] for r in records if r["partition"] in ("B", "C")}
    if exposure is None:
        exposure = x[:, [s not in excluded for s in symbols]].sum(1)
    d = _depth(exposure, len(x))

    def score(role):
        sets = {}
        for row in records:
            if row["role"] == role:
                sets.setdefault(row["programme"], []).append(row[key])
        missing = sorted({g for lst in sets.values() for g in lst if g not in ix})
        if missing:
            raise ValueError(f"Missing {role} genes: " + ", ".join(missing))
        out = [
            np.log1p(x[:, [ix[g] for g in gs]] * (1e4 / d[:, None])).mean(1) for gs in sets.values()
        ]
        return np.column_stack(out), tuple(sets)

    a, na = score("Input")
    c, nc = score("Target") if include_targets else (None, ())
    return Scores(a, c, d, na, nc)


def section_neighbors(coords, sections, k=8):
    """Return row indices of up to k other sites in each section. Pad with -1."""
    xy = _array(coords, 2, "coordinates")
    sections = _labels(sections, len(xy), "sections")
    k = _integer(k, "k")
    nn = np.full((len(xy), k), -1, dtype=int)
    for s in np.unique(sections):
        rows = np.flatnonzero(sections == s)
        if len(rows) < 2:
            continue
        idx = cKDTree(xy[rows]).query(xy[rows], k=min(len(rows), k + 1))[1]
        for j, near in enumerate(idx):
            keep = near[near != j][:k]
            nn[rows[j], : len(keep)] = rows[keep]
    return nn


def _scale(x):
    if len(x) < 2:
        raise ValueError("Provide at least two training sites")
    if len(x) > 1000:
        idx = sorted(range(len(x)), key=lambda i: sha256(str(i).encode()).hexdigest())[:1000]
        x = x[idx]
    return np.sqrt(max(float(np.median(pdist(x, "sqeuclidean"))), 1e-8))


def _context(z, neighbors, freq, phase):
    nn = np.asarray(neighbors)
    if (
        nn.ndim != 2
        or nn.shape[0] != len(z)
        or not nn.shape[1]
        or nn.dtype.kind not in "iu"
        or (nn < -1).any()
        or (nn >= len(z)).any()
        or (nn == np.arange(len(z))[:, None]).any()
    ):
        raise ValueError(
            "Invalid neighbour indices. Exclude the query itself and use -1 for padding."
        )
    ordered = np.sort(nn, axis=1)
    if ((ordered[:, 1:] == ordered[:, :-1]) & (ordered[:, 1:] != -1)).any():
        raise ValueError("Duplicate neighbour indices")
    phi = np.sqrt(2 / len(phase)) * np.cos(z @ freq + phase)
    valid = nn >= 0
    out = np.zeros_like(phi)
    for ids, mask in zip(nn.T, valid.T):
        out[mask] += phi[ids[mask]]
    out /= valid.sum(1).clip(min=1)[:, None]
    alone = ~valid.any(1)
    out[alone] = phi[alone]
    return out


class SpatialFeatures:
    """Train-only scaling and a random Fourier representation of the local RNA distribution."""

    def __init__(self, n_components=128, seed=20261210):
        self.n_components = _integer(n_components, "n_components")
        self.seed = _integer(seed, "seed", 0)

    def fit(self, inputs, neighbors, groups, *, roots=None):
        """Fit on full-input training sections. roots optionally selects reference site indices."""
        x = _array(inputs, 2, "inputs")
        w = balanced_prior(_labels(groups, len(x)))
        rows = np.arange(len(x)) if roots is None else np.asarray(roots)
        if (
            rows.ndim != 1
            or rows.dtype.kind not in "iu"
            or (rows < 0).any()
            or (rows >= len(x)).any()
            or len(set(rows)) != len(rows)
        ):
            raise ValueError("roots must contain unique training row indices")
        centre = w @ x
        std = np.sqrt(w @ (x - centre) ** 2).clip(min=0.1)
        a = np.clip((x - centre) / std, -4, 4)
        own = _scale(a[rows])
        rng = np.random.RandomState(self.seed)
        freq = rng.normal(size=(x.shape[1], self.n_components)) / own
        phase = rng.uniform(0, 2 * np.pi, size=self.n_components)
        local = _scale(_context(a, neighbors, freq, phase)[rows])
        self.centre_, self.std_, self.freq_, self.phase_ = centre, std, freq, phase
        self.own_scale_, self.local_scale_ = own, local
        return self

    def transform(self, inputs, neighbors):
        """Apply fixed training parameters to a self-contained set of sections."""
        if not hasattr(self, "freq_"):
            raise RuntimeError("Call fit before transform")
        x = _array(inputs, 2, "inputs")
        if x.shape[1] != len(self.centre_):
            raise ValueError("Input dimensions differ from training")
        a = np.clip((x - self.centre_) / self.std_, -4, 4)
        loc = _context(a, neighbors, self.freq_, self.phase_)
        return np.column_stack((a / self.own_scale_, loc / self.local_scale_))
