"""Re-fit the WT means and residual banks from prepared folds with fixed depth laws."""
import argparse
import csv
from pathlib import Path
import numpy as np
import torch
from spread_spatial.model import SPREAD
from spread_spatial.statistics import DepthLaw, JointCalibration, energy_score


def stratified_quantiles(pos, salt, seed):
    """Historical Monte Carlo stream for a site in a block of 96 rows."""
    blocks = salt + pos // 96 * 96
    starts, inv = np.unique(blocks, return_inverse=True)
    jitter = np.array([np.random.RandomState(int(seed + s)).rand(96, 64) for s in starts])
    return (np.arange(64) + jitter[inv, pos % 96]) / 64


def evaluate(data, fold):
    units = data["units"]
    test = data["test"]
    if test.dtype.kind != "b":
        raise ValueError("test must be a Boolean vector")
    for train, query in [("groups", "units"), ("slides", "query_slides")]:
        if set(data[train]) & set(data[query]) or set(data[query][test]) & set(data[query][~test]):
            raise ValueError(f"Overlap between splits in {train}")
    n = len(units)
    result = np.zeros((n, 5))
    fx = data["fraction"]
    if set(fx) != set(data["depths"]):
        raise ValueError("Supply a depth law for each fraction")
    for seed in (11, 23, 37):
        model = SPREAD(seed=seed, n_neighbors=int(data["k"])).fit(
            data["x"], data["y"], data["groups"], slides=data["slides"], folds=data["folds"]
        )
        uniforms = stratified_quantiles(data["pos"], data["salt"], seed)
        for fraction, coefs in zip(data["depths"], data["law"]):
            ix = np.flatnonzero(fx == fraction)
            ca = ~test[ix]
            if not ca.any() or ca.all():
                raise ValueError("Each fraction requires separate calibration and test animals")
            pred = model.predict_distribution(
                data["xq"][ix], data["depth"][ix], law=DepthLaw(*coefs), uniforms=uniforms[ix]
            )
            y = data["yq"][ix]
            err = pred.mean - y
            lo, hi = np.quantile(pred.samples, [0.05, 0.95], axis=1).astype("f4")
            fit = JointCalibration.from_quantiles(lo[ca], hi[ca], y[ca])
            l, h = fit.adjust(lo, hi, floor=data["floor"])
            cover = ((l <= y + 1e-6) & (y <= h + 1e-6)).all(1)
            result[ix] += (
                np.column_stack(
                    (
                        energy_score(pred.samples, y),
                        np.mean(err ** 2, 1),
                        np.mean(abs(err), 1),
                        cover,
                        (h - l).mean(1),
                    )
                )
                / 3
            )
    for unit in np.unique(units[test]):
        for fraction in data["depths"]:
            keep = test & (units == unit) & (fx == fraction)
            if not keep.any():
                raise ValueError("A test animal lacks an input fraction")
            yield [fold, unit, fraction, *result[keep].mean(0)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "directory", type=Path, help="Prepared WT fold arrays. See reproduction/README.md"
    )
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--folds", nargs="+", type=int, default=list(range(1, 6)))
    args = parser.parse_args()
    torch.set_num_threads(1)
    rows = []
    for f in args.folds:
        with np.load(args.directory / f"fold{f}.npz", allow_pickle=False) as infile:
            rows.extend(evaluate(dict(infile), f))
        print(f"Evaluated fold {f}", flush=True)
    with args.out.open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["fold", "unit", "fraction", "ES", "MSE", "MAE", "coverage", "width"])
        writer.writerows(rows)


if __name__ == "__main__":
    main()
