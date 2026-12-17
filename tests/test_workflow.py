import json
import numpy as np
import pytest
import torch
from spread_spatial import SPREAD, run_spread
from spread_spatial.cli import main
from spread_spatial.demo import example_inputs


@pytest.fixture(scope="module")
def ds():
    torch.set_num_threads(1)
    return example_inputs(0.25)


def test_fit_is_local_and_reproducible(ds):
    random_state = torch.random.get_rng_state()
    m = SPREAD(steps=4, n_neighbors=24, n_draws=12).fit(
        ds["train_x"], ds["train_y"], ds["train_groups"], depth=ds["train_depth"]
    )
    assert torch.equal(torch.random.get_rng_state(), random_state)
    q = ds["query_x"]
    d = ds["query_depth"]
    p = m.predict_distribution(q, d, batch_size=3)
    other = m.predict_distribution(q, d, batch_size=99)
    np.testing.assert_array_equal(p.indices, other.indices)
    np.testing.assert_allclose(p.samples.mean(1), m.predict(q), atol=1e-12)
    np.testing.assert_allclose(np.sort(p.shuffled(65), axis=1), np.sort(p.samples, axis=1))
    assert not np.array_equal(p.samples, p.shuffled(65))
    idx, w = m.reference_weights(q)
    np.testing.assert_allclose(w.sum(1), 1)
    assert np.all([set(a) <= set(b) for a, b in zip(p.indices, idx)])
    assert (p.effective_size <= 24 + 1e-8).all()


def test_queries_have_no_target_dependency(ds):
    bare = {k: v for k, v in ds.items() if k != "query_y"}
    out = run_spread(bare, steps=5)
    assert "energy" not in out and "lower" in out
    scored = run_spread(ds, steps=5)
    for k in out:
        np.testing.assert_array_equal(out[k], scored[k])
    assert "energy" in scored and "variogram" in scored
    uncal = run_spread({k: v for k, v in bare.items() if not k.startswith("cal_")}, steps=5)
    assert "lower" not in uncal
    np.testing.assert_array_equal(uncal["samples"], out["samples"])


def test_train_test_overlap(ds):
    mix = dict(ds, query_groups=ds["train_groups"][:16])
    with pytest.raises(ValueError, match="disjoint"):
        run_spread(mix)


def test_slide_overlap(ds):
    mix = dict(
        ds,
        train_slides=ds["train_groups"],
        cal_slides=ds["cal_groups"],
        query_slides=ds["cal_groups"][:16],
    )
    with pytest.raises(ValueError, match="disjoint"):
        run_spread(mix)


def test_fold_leakage(ds):
    with pytest.raises(ValueError, match="multiple folds"):
        SPREAD().fit(
            ds["train_x"],
            ds["train_y"],
            ds["train_groups"],
            folds=np.arange(len(ds["train_y"])) % 2,
        )


def test_required_fields(ds):
    with pytest.raises(ValueError, match="cal_y"):
        run_spread({k: v for k, v in ds.items() if k != "cal_y"})
    with pytest.raises(ValueError, match="two folds"):
        SPREAD().fit([[1], [2]], [[1], [2]], [1, 1])


def test_demo_json(capsys):
    main(["demo", "--fraction", "0.1"])
    info = json.loads(capsys.readouterr().out)
    assert info["source"] == "synthetic" and info["sample_shape"] == [16, 64, 14]


def test_npz_cli(ds, tmp_path):
    src = tmp_path / "input.npz"
    target = tmp_path / "pred.npz"
    np.savez(src, **ds)
    main(["predict", str(src), str(target)])
    with np.load(target, allow_pickle=False) as out:
        assert out["samples"].shape == (16, 64, 14)
    with pytest.raises(SystemExit):
        main(["predict", str(src), str(target)])
