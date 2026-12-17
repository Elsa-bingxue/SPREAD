# Predictions and evaluation

Both `run_spread` and `spread-omics predict` return the same fields. The command stores arrays in a compressed NPZ file. A site index follows the query row order. Programme order follows the columns of `train_y`.

| Field | Shape | Interpretation |
| --- | --- | --- |
| `mean` | sites × programmes | Neural conditional mean |
| `samples` | sites × draws × programmes | Joint profiles with a common reference row per draw |
| `indices` | sites × draws | Zero-based training row used for each residual vector |
| `effective_size` | sites | Inverse sum of squared local reference weights, before sampling |
| `lower`, `upper` | sites × programmes | Simultaneous bounds when calibration arrays are supplied |
| `energy` | sites | Empirical Energy score divided by the square root of the number of programmes, with measured targets |
| `variogram` | sites | Order-½ variogram error averaged over all programme pairs, with at least two measured target programmes |

Mean, samples and interval bounds are in the training target units. Apply the training transform in reverse for original scores. If a target was standardised, multiply predictions by its training SD and add its training mean. Reference indices address the actual training array, so repeated views of one physical site can have separate indices.

For a whole-profile interval, count a site as covered only if every observed programme lies between its bounds. Report both coverage and interval width. Summarise across animals or donors with the study design in mind. Repeated masks and random seeds measure computational variation.

Use a large Energy score as a measure of disagreement with the reference prediction. Its interpretation depends on reference coverage, tissue composition and measurement quality. The score requires observed target values.
