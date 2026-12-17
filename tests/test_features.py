import numpy as np
import pytest
from spread_spatial import SpatialFeatures, section_neighbors, programme_scores, programme_panel


@pytest.mark.parametrize("species", ["mouse", "human"])
def test_target_genes_do_not_enter_inputs(species):
    key = species + " symbol"
    panel = programme_panel()
    genes = sorted(set(r[key] for r in panel))
    a = np.full((3, len(genes)), 4)
    raw = programme_scores(a, genes, species=species)
    assert raw.inputs.shape == (3, 11) and raw.targets.shape == (3, 14)
    for row in panel:
        if row["partition"] != "A":
            a[:, genes.index(row[key])] += 100
    edit = programme_scores(a, genes, species=species)
    np.testing.assert_array_equal(raw.depth, edit.depth)
    np.testing.assert_array_equal(raw.inputs, edit.inputs)
    assert not np.array_equal(raw.targets, edit.targets)
    subset = sorted({r[key] for r in panel if r["partition"] == "A"})
    q = programme_scores(
        np.full((3, len(subset)), 4), subset, species=species, include_targets=False
    )
    np.testing.assert_array_equal(q.inputs, raw.inputs)
    assert q.targets is None
    with pytest.raises(ValueError, match="Missing Target"):
        programme_scores(np.ones((3, len(subset))), subset, species=species)


def test_duplicate_genes_rejected():
    with pytest.raises(ValueError, match="unique"):
        programme_scores([[3, 2]], ["X", "X"])


def test_sections_ties_and_singleton():
    xy = np.zeros((6, 2))
    g = np.array([1, 1, 1, 2, 2, 3])
    idx = section_neighbors(xy, g)
    for row, near in enumerate(idx):
        assert set(near[near >= 0]) == set(np.flatnonzero(g == g[row])) - {row}
    x = np.random.default_rng(7).normal(size=(6, 11))
    m = SpatialFeatures().fit(x, idx, g)
    assert m.transform(x, idx).shape == (6, 139)
    np.testing.assert_allclose(m.transform(x[-1:], np.full((1, 8), -1))[0], m.transform(x, idx)[-1])
    with pytest.raises(ValueError):
        m.transform(x, np.arange(6)[:, None])


def test_duplicate_neighbours():
    with pytest.raises(ValueError, match="Duplicate"):
        SpatialFeatures().fit([[1], [2]], [[1, 1], [0, 0]], [0, 1])
