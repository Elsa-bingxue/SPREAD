# Re-evaluating the WT models

The [source record](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE233208) is the starting point for the 5xFAD study. The analysis here begins with processed folds. Each fold contains spatial features, training and query labels, training-derived scale coefficients and mask order. The raw GEO archive and the package do not include these study-specific NPZ files. See [input preparation](../docs/input_format.md) to work with new data.

## Evaluation

With prepared files `fold1.npz` through `fold5.npz` in a folder named `wt_folds`, run the following from the repository root.

```bash
python reproduction/evaluate_wt.py wt_folds --out wt_metrics.csv
```

This fits the mean and the three cross-fitting networks for each of seeds 11, 23 and 37 within each fold. It reconstructs the local residual banks, uses frozen depth coefficients and recalibrates simultaneous intervals at each input fraction. Training, calibration and test slides and animals must be disjoint.

## Array contract

Each file uses plain numeric or Unicode arrays and no Python objects. Fields in each row block must share row order.

| Field | Contents |
| --- | --- |
| `x`, `y` | Training features and targets. Full and 25% views of the same training sites use identical targets. |
| `groups`, `slides`, `folds` | Training animal, slide and integer inner cross-fitting labels. |
| `k` | Scalar number of selected reference profiles, 256 in fold 1 and 512 in folds 2–5. |
| `xq`, `yq` | Calibration and test features and measured targets in training units. |
| `units`, `query_slides`, `test` | Query animal IDs, slide IDs and a Boolean test flag. False denotes calibration. |
| `depth`, `fraction` | Realised input exposure and retained fraction per query. |
| `depths`, `law` | Five fractions and an array of shape (5, 3, 14) with the diagonals of A, B and V for each fraction. |
| `floor` | Lower limit for each standardised target, computed as −training mean / training SD. |
| `pos`, `salt` | Zero-based query positions in the original sampling stream and its seed offset. Historical blocks contain 96 rows. The original and additional batches used offsets 0 and 1000000. |

The study used 64 training sites per mouse, each represented twice, and 128 calibration or test sites per mouse. There was one full input and two independently masked inputs at each of 75%, 50%, 25% and 10%. Evaluation kept the original targets and exposure for target scoring.

## Output

Each test animal contributes one row per retained fraction. The five metrics are the normalised Energy score, mean squared error, mean absolute error, simultaneous 90% coverage and mean interval width. Average masks and seeds within each animal. Repeated views are not independent biological replicates. This check concerns the main WT predictor and does not rerun the external benchmarks.
