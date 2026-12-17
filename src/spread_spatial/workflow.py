"""Array interface for disjoint training, calibration and query groups."""
import numpy as np
from .model import SPREAD
from .statistics import DepthLaw, JointCalibration, _array, _labels, energy_score, variogram_score


def _disjoint(arrays, splits, key):
    seen = set()
    for name in splits:
        field = f"{name}_{key}"
        ids = _labels(arrays[field], len(_array(arrays[name + "_x"], 2, name + "_x")), field)
        if seen.intersection(ids):
            raise ValueError(f"Training, calibration and query {key} must be disjoint")
        seen.update(ids)


def run_spread(arrays, *, seed=11, n_neighbors=256, n_draws=64, steps=100):
    """Run one input condition. Optional query_y is used only after prediction.

    'arrays' is a mapping of numeric arrays and plain group identifiers.
    See docs/input_format.md for required fields and the optional depth law.
    """
    cal = any(k.startswith("cal_") for k in arrays)
    splits = ["train", "query"] + (["cal"] if cal else [])
    required = {"train_y", "query_depth"}
    for s in splits:
        required.update({s + "_x", s + "_groups"})
    if cal:
        required.update({"cal_y", "cal_depth"})
    if any(s + "_slides" in arrays for s in splits):
        required.update(s + "_slides" for s in splits)
    if "law" not in arrays:
        required.add("train_depth")
    missing = required.difference(arrays)
    if missing:
        raise ValueError("Missing fields: " + ", ".join(sorted(missing)))
    _disjoint(arrays, splits, "groups")
    if "train_slides" in arrays:
        _disjoint(arrays, splits, "slides")
    law = None
    if "law" in arrays:
        coeff = _array(arrays["law"], 2, "law")
        if len(coeff) != 3:
            raise ValueError("Supply three rows for the depth law")
        law = DepthLaw(*coeff)
    model = SPREAD(n_neighbors=n_neighbors, n_draws=n_draws, seed=seed, steps=steps)
    model.fit(
        arrays["train_x"],
        arrays["train_y"],
        arrays["train_groups"],
        slides=arrays.get("train_slides"),
        folds=arrays.get("folds"),
        depth=arrays.get("train_depth") if law is None else None,
    )
    pred = model.predict_distribution(arrays["query_x"], arrays["query_depth"], law=law)
    out = dict(
        mean=pred.mean,
        samples=pred.samples,
        indices=pred.indices,
        effective_size=pred.effective_size,
    )
    if cal:
        ref = model.predict_distribution(
            arrays["cal_x"], arrays["cal_depth"], law=law, seed=seed + 1
        )
        bounds = JointCalibration.fit(ref.samples, arrays["cal_y"])
        out["lower"], out["upper"] = bounds.interval(pred.samples, floor=arrays.get("floor"))
    if "query_y" in arrays:
        y = _array(arrays["query_y"], 2, "query_y")
        out["energy"] = energy_score(pred.samples, y)
        if y.shape[1] > 1:
            out["variogram"] = variogram_score(pred.samples, y)
    return out
