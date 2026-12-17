import numpy as np
import pytest
from spread_spatial import (
    JointCalibration,
    DeviationCalibration,
    DepthLaw,
    energy_score,
    variogram_score,
    rescale_draws,
    balanced_prior,
)


def test_equal_donor_mass():
    np.testing.assert_allclose(balanced_prior(["a", "a", "b"]), [0.25, 0.25, 0.5])


@pytest.mark.parametrize("bad", [[], [1.0, float("nan")], ["a", " "], np.zeros((3, 1))])
def test_bad_identifiers(bad):
    with pytest.raises(ValueError):
        balanced_prior(bad)


def test_energy_matches_all_pairs():
    r = np.random.default_rng(0)
    s = r.normal(size=(4, 9, 3))
    y = r.normal(size=(4, 3))
    a = np.linalg.norm(s - y[:, None], axis=2).mean(1)
    b = np.linalg.norm(s[:, :, None, :] - s[:, None, :, :], axis=3).mean((1, 2))
    np.testing.assert_allclose(energy_score(s, y), (a - b / 2) / np.sqrt(3))
    assert energy_score(y[:, None], y).sum() == 0


def test_variogram_pair():
    samples = np.array([[[1, 5], [0, 4]]])
    np.testing.assert_allclose(variogram_score(samples, [[1, 2]]), [1.0])
    with pytest.raises(ValueError):
        variogram_score(samples[:, :, :1], [[1]])


def test_depth_model_paired_errors():
    rng = np.random.default_rng(43)
    r, s = rng.normal(size=(2, 30, 4))
    g = np.repeat([0, 1, 2], 10)
    fit = DepthLaw.fit(r, s, np.arange(30) + 100, np.arange(30) + 40, g)
    assert np.all(fit.variance([10, 100, 1000]) >= 0)
    assert (np.diff(fit.variance([10, 100, 1000]), axis=0) <= 0).all()
    full = DepthLaw.fit(r, r, np.ones(30) * 500, np.ones(30) * 500, g)
    np.testing.assert_allclose(full.a, (r ** 2).mean(0), atol=1e-12)
    assert full.v.sum() == full.b.sum() == 0
    with pytest.raises(ValueError):
        fit.variance([0])


def test_recentering_independent_of_depth():
    rng = np.random.default_rng(10)
    r = rng.normal(size=(6, 64, 5))
    mu = rng.normal(size=(6, 5))
    p = rescale_draws(mu, r, np.ones_like(mu) * 4)
    np.testing.assert_allclose(p.mean(1), mu, atol=1e-12)
    np.testing.assert_allclose(np.corrcoef(p[0].T), np.corrcoef(r[0].T))
    np.testing.assert_allclose(rescale_draws(mu, r + 9, np.ones_like(mu) * 4), p, atol=1e-11)


def test_joint_rank_uses_worst_programme():
    lo = np.zeros((10, 2))
    hi = lo + 1
    y = hi.copy()
    y[:, 1] += np.arange(10) / 10
    c = JointCalibration.from_quantiles(lo, hi, y)
    assert c.q == pytest.approx(0.8)
    l, h = c.adjust(lo, hi, floor=[0, -2])
    np.testing.assert_allclose(l[:, 0], 0)
    assert ((l <= y) & (y <= h)).all(1).sum() == 9


def test_flat_and_shrinking_intervals():
    z = np.ones((4, 6, 2))
    fit = JointCalibration.fit(z, np.ones((4, 2)))
    l, h = fit.interval(z)
    np.testing.assert_allclose(l, h)
    shrunk = JointCalibration(2.0, -0.9, 2)
    l, h = shrunk.adjust([[0, 0]], [[0.01, 1]])
    assert (h >= l).all()


def test_percentile_midrank():
    m = DeviationCalibration.fit(
        np.ones((3, 2)), [100, 200, 400], [0, 1, 2], [1, 1, 2], [10, 10, 10]
    )
    np.testing.assert_allclose(m.percentile([0, 1, 3], [10, 10, 10]), [0, 1 / 3, 1])
