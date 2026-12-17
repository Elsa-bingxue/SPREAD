"""An offline example of control prediction and comparison with measured targets."""
import numpy as np
import torch
from spread_spatial import run_spread
from spread_spatial.demo import example_inputs


def main():
    torch.set_num_threads(1)
    data = example_inputs(fraction=0.25)
    observed = data.pop("query_y")
    pred = run_spread(data)
    from spread_spatial import energy_score

    scores = energy_score(pred["samples"], observed)
    print("Synthetic sites, draws and targets", pred["samples"].shape)
    print("Mean Energy score", np.mean(scores))
    print(
        "Joint coverage", ((observed >= pred["lower"]) & (observed <= pred["upper"])).all(1).mean()
    )
    print("Mean interval width", (pred["upper"] - pred["lower"]).mean())


if __name__ == "__main__":
    main()
