# Conditional prediction and local deviation

## Estimating the reference distribution

The site RNA vector and the mean Fourier features of nearby sites enter a two-hidden-layer neural network. The reference fit gives each animal the same total weight. The default network uses 64 units per layer, SiLU activations and 100 Adam updates.

The WT study split the training slides into three groups. Each group was held out once when constructing the residual library. A residual is the measured target profile minus the mean from a model that excluded its fold. A separate model trained on the full training set predicts the query mean.

The Gaussian kernel weights reference profiles by their distance from the query in standardised feature space. Each row also receives a prior inversely proportional to its donor's number of rows. Physical proximity defines the neighbourhood features. Feature similarity selects residuals and can connect distinct animals.

```python
from spread_spatial import SPREAD, DepthLaw, energy_score
from spread_spatial.demo import example_inputs

d = example_inputs(0.25)
m = SPREAD(seed=11).fit(d["train_x"], d["train_y"], d["train_groups"])
rows, weights = m.reference_weights(d["query_x"])
pred = m.predict_distribution(d["query_x"], d["query_depth"], law=DepthLaw(*d["law"]))
intact = energy_score(pred.samples, d["query_y"])
shuffled = energy_score(pred.shuffled(seed=31), d["query_y"])
```

Each of 64 stratified draws uses one complete residual vector. The WT study retained 256 profiles in fold 1 and 512 in folds 2–5. A training site contributes both a full-count and a 25% input profile, with the same observed target vector. Centring the draws keeps the sample average equal to the neural mean. Comparing intact and independently permuted components keeps every marginal sample set fixed. A lower score for intact draws supports an additional contribution from programme pairing on those data.

## RNA depth

For an input fraction, obtain two independently thinned views of the same inner training sites. Predict both with a model that excluded these sites. Keep the original targets fixed. Fit `DepthLaw.fit(r, s, depth_r, depth_s, groups)` with the paired residual matrices. At full depth, use the same errors and exposures twice. The per-programme depth variance is `a + (1000 / depth) * (b + v)`.

The model averages this estimate with the local residual variance before rescaling each component. Positive diagonal rescaling preserves the correlation between nonconstant programmes. Passing `depth=` to `SPREAD.fit` is a convenience for full input that estimates coefficients from training cross-fit errors. The study evaluation instead supplies the stored inner estimates for each fraction.

## Intervals and deviation

Use `JointCalibration.fit(cal_samples, cal_y)` on a separate reference set. The largest normalised error over programmes determines the correction for each calibration site. The default target is 90% simultaneous coverage. Check empirical coverage again when tissues or cohorts change.

For a measured query, `DeviationCalibration.fit` uses inner reference errors to estimate depth dependence and reserved control scores to form a distribution of adjusted Energy scores. Its `percentile` method ranks a new measured score against that distribution. A high percentile indicates disagreement with the conditional reference. It does not measure causal effects, pathology burden or the probability of a diagnosis.

## What the benchmark measures

Simultaneous coverage asks whether all 14 target values fall within their bounds at one site. A 90% target for these intervals differs from the 95th percentile used to flag a high depth-adjusted Energy score. The latter requires measured targets. A flag indicates disagreement with the reference and does not determine plaque status.

The distributional comparison includes a mixture density network, a score and flow matching model and distributional random forests. Adaptations of PASTA, SpaGE and VISTA are evaluated for point error and marginal intervals under a common TISSUE-style calibration. The empirical gain from retaining programme dependence was small. Myeloid activity alone ranked higher plaque burden more accurately than the joint score in the two retrospective plaque comparisons.
