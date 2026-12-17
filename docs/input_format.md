# Inputs

Start with [the count example](../examples/from_counts.py) for new sections or [the quick start](../examples/quickstart.py) for prepared arrays. All rows within a split must be in the same order. Fit transformations on training data only.

## From counts

1. Assign whole animals or donors to training, calibration and query sets. Keep each slide in one partition. Use a unique section identifier for every coordinate system.
2. Pass a dense sites-by-genes count matrix and case-sensitive gene symbols to `programme_scores`. Choose `species="mouse"` or `species="human"`. The [gene panel](../src/spread_spatial/data/programmes.csv) defines 11 input and 14 target scores. Missing required symbols and repeated columns raise errors. An unmeasured gene should never be silently filled with zero.
3. Provide the full gene matrix or supply `exposure=` explicitly. Exposure includes input and background counts and excludes genes assigned to the tuning and target panels. Exposure-only genes contribute to the denominator. Programme scores average `log1p(10000 * counts / exposure)` over the assigned genes. Use `include_targets=False` for a query with no target observations.
4. Compute `section_neighbors(xy, sections)` within each set of sections. Supply coordinates in common physical units. Up to eight sites in the same section contribute. A lone site uses its own Fourier features. For custom indices, use local zero-based row numbers and −1 for padding. Never mix sections in one neighbourhood.
5. Fit `SpatialFeatures` on training inputs. Apply the same transform to calibration and test sections. Fit the target centre and scale on training animals with equal weight per animal and a minimum SD of 0.1. Store both so the predictions can be returned to programme units.

## Reducing input depth

Score the original targets once. Thin input and background counts at the site and its neighbours, keep the spatial graph fixed and recalculate input exposure. Do not thin the target measurements or recalculate their original exposure. Retain only sites with positive input exposure. Fit the depth correction and interval calibration separately for each input condition. Keep donor and slide labels unchanged across views.

## Prepared arrays

Use a dictionary with `run_spread` or save the fields with `numpy.savez_compressed`. Numeric arrays must be finite. Use plain numeric or Unicode labels. The command line reads NPZ with pickled objects disabled.

| Field | Shape | Meaning |
| --- | --- | --- |
| `train_x`, `query_x` | sites × features | Spatial features in identical column order |
| `train_y` | training sites × programmes | Measured training profiles in model units |
| `train_groups`, `query_groups` | sites | Disjoint animal or donor identifiers |
| `train_depth` | training sites | Positive exposure, used for the default full-input scale estimate |
| `query_depth` | query sites | Positive exposure at the chosen input fraction |
| `cal_x`, `cal_y`, `cal_groups`, `cal_depth` | analogous calibration arrays | Supply all four for joint intervals |
| `train_slides`, `cal_slides`, `query_slides` | sites | Optional slide IDs for all supplied partitions |
| `folds` | training sites | Optional non-negative integer cross-fitting labels, fixed per animal and slide |
| `law` | 3 × programmes | Optional pre-estimated depth coefficients, in order a, b, v. Replaces `train_depth` |
| `floor` | programmes | Optional lower limits in model units, e.g. −mean / SD |
| `query_y` | query sites × programmes | Optional measured targets used for scoring only |

The 139 input columns in the mouse study were 11 site features and 128 neighbourhood features. Other dimensions are supported. With multiple slides for one donor, supply compatible `folds` that keep connected donors and slides together.

## Try the file interface

```python
import numpy as np
from spread_spatial.demo import example_inputs

arrays = example_inputs(0.25)
np.savez_compressed("prepared.npz", **arrays)
```

```bash
spread-omics predict prepared.npz predictions.npz
```

The output path must be new. See [output fields](output_schema.md).
