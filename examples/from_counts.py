"""Prepare dense mouse RNA sections with disjoint gene sets, then fit a reference."""
import numpy as np
import torch
from spread_spatial import (
    programme_panel,
    programme_scores,
    section_neighbors,
    SpatialFeatures,
    balanced_prior,
    run_spread,
)


def main():
    torch.set_num_threads(1)
    rng = np.random.default_rng(8)
    genes = sorted({row["mouse symbol"] for row in programme_panel()}) + ["Background"]
    coords = np.tile(np.indices((4, 5)).reshape(2, -1).T, (10, 1))
    animals = np.repeat(np.arange(10), 20)
    counts = rng.poisson(8.0, size=(len(coords), len(genes)))
    counts[:, -1] = rng.integers(1000, 4000, len(counts))
    train = animals < 7
    cal = (animals >= 7) & (animals < 9)
    query = animals == 9
    # Each simulated animal has one section. Construct graphs independently.
    def features(mask, observed):
        nn = section_neighbors(coords[mask], animals[mask])
        scores = programme_scores(counts[mask], genes, include_targets=observed)
        return nn, scores

    nn, ref = features(train, True)
    encoder = SpatialFeatures().fit(ref.inputs, nn, animals[train])
    weights = balanced_prior(animals[train])
    mean = weights @ ref.targets
    sd = np.maximum(0.1, np.sqrt(weights @ (ref.targets - mean) ** 2))
    data = {"floor": -mean / sd}
    for label, mask in [("train", train), ("cal", cal), ("query", query)]:
        graph, sc = features(mask, label != "query")
        data[label + "_x"] = encoder.transform(sc.inputs, graph)
        data[label + "_groups"] = animals[mask]
        data[label + "_depth"] = sc.depth
        if sc.targets is not None:
            data[label + "_y"] = (sc.targets - mean) / sd
    out = run_spread(data)
    print("Synthetic prediction dimensions", out["samples"].shape)
    print("Programme order", ref.target_names)


if __name__ == "__main__":
    main()
