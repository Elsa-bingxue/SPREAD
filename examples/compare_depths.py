"""Compare retained input fractions on the same synthetic sites and fixed target vectors."""
import csv
import sys
import numpy as np
import torch
from spread_spatial import run_spread
from spread_spatial.demo import FRACTIONS, example_inputs


def main():
    torch.set_num_threads(1)
    writer = csv.writer(sys.stdout)
    writer.writerow(["synthetic_fraction", "energy", "variogram", "coverage", "width"])
    original = None
    for f in FRACTIONS:
        data = example_inputs(fraction=f)
        y = data["query_y"]
        if original is None:
            original = y.copy()
        np.testing.assert_array_equal(y, original)
        res = run_spread(data)
        joint = ((res["lower"] <= y) & (res["upper"] >= y)).all(1)
        writer.writerow(
            [
                f,
                res["energy"].mean(),
                res["variogram"].mean(),
                joint.mean(),
                (res["upper"] - res["lower"]).mean(),
            ]
        )


if __name__ == "__main__":
    main()
