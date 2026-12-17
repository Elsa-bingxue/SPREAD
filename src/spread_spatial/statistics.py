"""Sample scores and calibration of conditional programme distributions."""
from dataclasses import dataclass
import numpy as np
from scipy.spatial.distance import pdist
from scipy.optimize import nnls


def _array(value, ndim, name):
    x = np.asarray(value)
    if x.ndim != ndim or not x.size or x.dtype.kind not in "ifu" or not np.isfinite(x).all():
        raise ValueError(f"{name} must be a finite non-empty {ndim}-dimensional numeric array")
    return x.astype(float, copy=False)


def _depth(values, n):
    d = _array(values, 1, "depth")
    if d.shape != (n,) or (d <= 0).any():
        raise ValueError("One positive exposure is required per site")
    return d


def _labels(x, n, name="groups"):
    a = np.asarray(x)
    if a.shape != (n,) or a.dtype.kind not in "iufSU":
        raise ValueError(f"Supply one text or numeric {name} identifier per row")
    if a.dtype.kind == "f" and not np.isfinite(a).all():
        raise ValueError(f"Missing values in {name}")
    if any(not s.strip() for s in np.unique(a.astype(str))):
        raise ValueError(f"Empty identifier in {name}")
    return a.astype(str)


def balanced_prior(groups):
    """Give each animal or donor equal total mass across all its reference rows."""
    a = np.asarray(groups)
    if not a.size or a.ndim != 1:
        raise ValueError("groups must be a non-empty vector")
    _, ix, n = np.unique(_labels(a, len(a)), return_inverse=True, return_counts=True)
    return 1.0 / (n[ix] * len(n))


def _paired(samples, y):
    z = _array(samples, 3, "samples")
    y = _array(y, 2, "observations")
    if (z.shape[0], z.shape[2]) != y.shape:
        raise ValueError("Observed targets must match the site and programme dimensions")
    return z, y


def energy_score(samples, y):
    """Per-site empirical Energy score divided by sqrt(number of programmes)."""
    z, y = _paired(samples, y)
    first = np.linalg.norm(z - y[:, None], axis=2).mean(axis=1)
    spread = np.array([pdist(row).sum() for row in z]) / z.shape[1] ** 2
    return (first - spread) / np.sqrt(y.shape[1])


def variogram_score(samples, y):
    """Mean squared variogram error of order one half, over unordered programme pairs."""
    z, y = _paired(samples, y)
    if y.shape[1] < 2:
        raise ValueError("At least two programmes are required")
    a, b = np.triu_indices(y.shape[1], 1)
    out = []
    for i in range(0, len(y), 128):
        s = z[i : i + 128]
        v = np.sqrt(np.abs(s[:, :, a] - s[:, :, b])).mean(1)
        u = np.sqrt(np.abs(y[i : i + 128, a] - y[i : i + 128, b]))
        out.append(np.square(v - u).mean(1))
    return np.concatenate(out)


def _psd(m):
    v, u = np.linalg.eigh((m + m.T) * 0.5)
    p = (u * np.maximum(v, 0.0)) @ u.T
    return 0.8 * p + 0.2 * np.diag(p.diagonal())


@dataclass(frozen=True)
class DepthLaw:
    """Diagonals of the intercept, depth slope and between-mask noise for one fraction."""

    a: np.ndarray
    b: np.ndarray
    v: np.ndarray

    def __post_init__(self):
        for key in ("a", "b", "v"):
            x = _array(getattr(self, key), 1, key)
            if np.any(x < 0) or x.shape != np.shape(self.a):
                raise ValueError("Depth coefficients must be equal-length non-negative vectors")
            object.__setattr__(self, key, x.copy())

    @classmethod
    def fit(cls, r, s, depth_r, depth_s, groups):
        """Fit on paired residuals for the same sites and fixed target measurements."""
        r, s = _array(r, 2, "r"), _array(s, 2, "s")
        if r.shape != s.shape:
            raise ValueError("Paired residual arrays must have identical shapes")
        n, p = r.shape
        w = balanced_prior(_labels(groups, n))
        z = 500 / _depth(depth_r, n) + 500 / _depth(depth_s, n)
        h = r[:, :, None] * s[:, None, :]
        h = (h + h.transpose(0, 2, 1)) * 0.5
        x = np.column_stack((np.ones(n), z))
        scale = np.sqrt(w[:, None])
        if np.ptp(z) == 0:
            a = np.einsum("i,ijk->jk", w, h)
            b = np.zeros_like(a)
        else:
            a, b = np.linalg.lstsq(x * scale, h.reshape(n, -1) * scale, rcond=None)[0].reshape(
                2, p, p
            )
        v = 0.5 * ((r - s).T * (w * z)) @ (r - s) / (w @ (z ** 2))
        return cls(*(_psd(m).diagonal() for m in (a, b, v)))

    def variance(self, depth):
        d = _array(depth, 1, "depth")
        return self.a + 1000 / _depth(d, len(d))[:, None] * (self.b + self.v)


def rescale_draws(mu, residuals, depth_variance):
    """Recenter complete draws and adjust their marginal scales while holding the mean fixed."""
    r, mu = _paired(residuals, mu)
    v = _array(depth_variance, 2, "depth_variance")
    if v.shape != mu.shape or np.any(v < 0):
        raise ValueError("Supply non-negative variances of shape (sites, programmes)")
    b = r - r.mean(1, keepdims=True)
    local = np.square(b).mean(1)
    scale = np.sqrt((0.5 * (local + v) + 1e-4) / (local + 1e-4))
    return mu[:, None] + b * scale[:, None]


def _bounds(samples):
    z = _array(samples, 3, "samples")
    return np.quantile(z, [0.05, 0.95], axis=1)


@dataclass(frozen=True)
class JointCalibration:
    """Simultaneous interval adjustment estimated on reserved reference sites."""

    median_width: float
    q: float
    n_programmes: int

    @classmethod
    def fit(cls, samples, y, coverage=0.90):
        z, y = _paired(samples, y)
        return cls.from_quantiles(*_bounds(z), y, coverage=coverage)

    @classmethod
    def from_quantiles(cls, lo, hi, y, coverage=0.90):
        lo, hi, y = (_array(x, 2, "quantile or observation") for x in (lo, hi, y))
        if not 0 < coverage < 1 or lo.shape != hi.shape or lo.shape != y.shape or (lo > hi).any():
            raise ValueError("Check coverage and ordered calibration quantiles")
        w = np.maximum(hi - lo, 0.05)
        median = float(np.median(w))
        scores = (np.maximum(lo - y, y - hi) / (0.5 * (w + median))).max(1)
        rank = int(np.ceil(len(scores) * coverage)) - 1
        return cls(median, float(np.sort(scores)[rank]), y.shape[1])

    def interval(self, samples, floor=None):
        return self.adjust(*_bounds(samples), floor=floor)

    def adjust(self, lo, hi, floor=None):
        lo, hi = _array(lo, 2, "lo"), _array(hi, 2, "hi")
        if lo.shape != hi.shape or lo.shape[1] != self.n_programmes or (lo > hi).any():
            raise ValueError("Invalid bounds or number of programmes")
        if not (np.isfinite(self.q) and np.isfinite(self.median_width) and self.median_width > 0):
            raise ValueError("Invalid calibration parameters")
        scale = 0.5 * (np.maximum(hi - lo, 0.05) + self.median_width)
        q = np.maximum(self.q, np.max((lo - hi) / (2 * scale), axis=1, keepdims=True))
        low = lo - q * scale
        high = np.maximum(low, hi + q * scale)
        if floor is not None:
            f = _array(floor, 1, "floor")
            if len(f) != self.n_programmes:
                raise ValueError("Supply a lower limit for each programme")
            low, high = np.maximum(low, f), np.maximum(high, f)
        return low, high


@dataclass(frozen=True)
class DeviationCalibration:
    """Depth-adjusted percentiles of measured outcomes relative to reserved WT sites."""

    coefficients: np.ndarray
    ordered: np.ndarray

    @classmethod
    def fit(cls, residuals, depth, groups, calibration_es, calibration_depth):
        r = _array(residuals, 2, "inner WT residuals")
        z = 1000 / _depth(depth, len(r))
        w = np.sqrt(balanced_prior(_labels(groups, len(r))))
        beta = nnls(np.column_stack((w, w * z)), w * np.square(r).mean(1))[0]
        if beta.sum() <= 0:
            raise ValueError("Residuals give no positive scale for the deviation score")
        return cls(beta, np.sort(cls._adjust(calibration_es, calibration_depth, beta)))

    @staticmethod
    def _adjust(es, depth, beta):
        es = _array(es, 1, "energy scores")
        return es / np.sqrt(beta[0] + beta[1] * 1000 / _depth(depth, len(es)))

    def percentile(self, es, depth):
        a = self._adjust(es, depth, self.coefficients)
        return (
            np.searchsorted(self.ordered, a, side="left")
            + np.searchsorted(self.ordered, a, side="right")
        ) / (2 * len(self.ordered))
