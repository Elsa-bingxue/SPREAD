# SPREAD

Molecular programmes that are active together near a lesion can also occur together in unaffected tissue. SPREAD estimates which combinations to expect at a given site from the RNA measured there and in neighbouring sites.

In the 5xFAD study, a neural network learns the mean programme activities in wild-type (WT) tissue. SPREAD samples entire residual profiles from similar WT sites to preserve associations among programmes, adjusts their scale for RNA depth and calibrates simultaneous prediction intervals in separate WT mice.

The input RNA panel is sufficient for prediction. To assess how far a site deviates from its WT prediction, measure the separate target panel at that site and compare the observed profile with the predicted distribution.

[![PyPI](https://img.shields.io/pypi/v/spread-omics)](https://pypi.org/project/spread-omics/)

![SPREAD workflow showing spatial RNA inputs, the WT reference, joint prediction and local deviation scores](https://raw.githubusercontent.com/Elsa-bingxue/SPREAD/v0.2.5/docs/figures/Figure1.png)

[Figure 1 (PDF)](https://raw.githubusercontent.com/Elsa-bingxue/SPREAD/v0.2.5/docs/figures/Figure1.pdf) · [Model](https://github.com/Elsa-bingxue/SPREAD/blob/v0.2.5/docs/model.md) · [GitHub](https://github.com/Elsa-bingxue/SPREAD)

## Install

```bash
python -m pip install "spread-omics==0.2.5"
```

Use Python 3.10–3.12. The package installs NumPy, SciPy and PyTorch.
Import it as `spread_spatial`. The examples run on CPU.

## Inputs

For a new tissue section, start with a sites-by-genes count matrix,
gene names, spatial coordinates, section identifiers and animal or donor
identifiers. Keep the site order consistent across arrays.

The [count example](https://github.com/Elsa-bingxue/SPREAD/blob/v0.2.5/examples/from_counts.py) builds neighbourhoods within
each section. The [gene panel](https://github.com/Elsa-bingxue/SPREAD/blob/v0.2.5/src/spread_spatial/data/programmes.csv)
defines 11 input and 14 target programmes. The training sections supply
both panels. Separate controls provide calibration data for simultaneous
prediction intervals. At a query site, SPREAD can predict from the input
panel alone.

## Quick start

This example retains 25% of the input counts at 16 simulated test sites.
The measured targets stay fixed. We set them aside before prediction and
use them to score the predicted profiles.

```python
from spread_spatial import energy_score, run_spread
from spread_spatial.demo import example_inputs

data = example_inputs(fraction=0.25)
observed = data.pop("query_y")
pred = run_spread(data)

print(pred["samples"].shape)  # (16, 64, 14)
scores = energy_score(pred["samples"], observed)
print(scores.mean())
```

Each of the 64 draws contains 14 programme activities. The example uses simulated data and one fit. Figure 2a,b traces one draw from mouse 623 to a prediction for mouse 343. The study aggregated performance across three fits per fold.

| Output | Interpretation |
| --- | --- |
| `mean` | Predicted activity of each programme at each site |
| `samples` | Joint profiles, ordered by site, draw and programme |
| `indices` | Training row that supplied each residual vector |
| `lower`, `upper` | Simultaneous prediction bounds when calibration data are supplied |

For [prepared arrays](https://github.com/Elsa-bingxue/SPREAD/blob/v0.2.5/docs/input_format.md), the command line writes the
[predictions](https://github.com/Elsa-bingxue/SPREAD/blob/v0.2.5/docs/output_schema.md) to a compressed NumPy file.

```bash
spread-omics predict prepared.npz predictions.npz
```

## Notebooks

Both notebooks include results for simulated tissue sections.

| Analysis | Example | Notebook |
| --- | --- | --- |
| Joint prediction | Shuffle draws within each programme to test the effect of programme dependence | [Open notebook](https://github.com/Elsa-bingxue/SPREAD/blob/v0.2.5/notebooks/01_spatial_prediction.ipynb) |
| RNA depth | Compare Energy score, coverage and interval width at five input depths | [Open notebook](https://github.com/Elsa-bingxue/SPREAD/blob/v0.2.5/notebooks/02_count_sensitivity.ipynb) |

To rerun the examples, download the [source code](https://github.com/Elsa-bingxue/SPREAD/archive/refs/tags/v0.2.5.zip)
and run these commands from the extracted directory.

```bash
python -m pip install "spread-omics[notebooks]==0.2.5"
jupyter lab notebooks
```

## Data sources

| Data | Tissue | Analysis | Figures |
| --- | --- | --- | --- |
| [GSE233208](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE233208) | 5xFAD study | 38 WT mice for reference fitting and evaluation, 42 5xFAD mice for disease analyses | 1–3, 5, 6, S1–S2, S5 |
| [GSE233208](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE233208) | Human AD and control cortex | Four matched donor pairs. Human conditional means only | 5e |
| [GSE152506](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE152506) | AppNL-G-F study | Six WT mice for transfer. Six disease mice for plaque-index and age comparisons with WT | 1, 3, 6, S2–S3, S5 |
| [GSE282203](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE282203) | APP23 study | 33 WT mice for transfer. 32 disease and 33 WT mice for regional contrasts | 1, 6, S2–S3, S5 |
| [GSE233983](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE233983) | Normal ageing | Six young and six old mice. Transfer and whole-section age contrasts | 1, 6, S2–S3, S5 |
| [GSE298680](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE298680) | 6-OHDA striatal RNA | 24 sections from six mice. Fixed WT reference | 1, S2–S3 |
| [GSE220442](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE220442) | Human middle temporal gyrus | Reference removal and restoration with six donors, one held out per fit | 4 |
| [Mendeley Data v1](https://data.mendeley.com/datasets/w7nw4km7xd/1) | 6-OHDA paired RNA and MSI | 7,111 sites in three other mice. Separate fit on two mice and prediction in the third | 1, 6a–c, S4 |

The [APP23 regional counts](https://doi.org/10.5281/zenodo.23022287) support the expanded cortical analysis. The 5xFAD plaque labels were reconstructed from [published maps](https://doi.org/10.1038/s41588-024-01961-x). The AppNL-G-F analysis uses the original plaque index.

The [data guide](https://github.com/Elsa-bingxue/SPREAD/blob/v0.2.5/docs/data.md) describes cohort selection and sample sizes.
The [five-fold WT evaluation](https://github.com/Elsa-bingxue/SPREAD/blob/v0.2.5/reproduction/README.md) uses processed study
arrays. The package excludes study matrices, split files and fitted weights.

## Documentation

[Installation](https://github.com/Elsa-bingxue/SPREAD/blob/v0.2.5/docs/installation.md) · [Inputs](https://github.com/Elsa-bingxue/SPREAD/blob/v0.2.5/docs/input_format.md) · [Outputs](https://github.com/Elsa-bingxue/SPREAD/blob/v0.2.5/docs/output_schema.md) · [Software citation](https://github.com/Elsa-bingxue/SPREAD/blob/v0.2.5/CITATION.cff) · [Release notes](https://github.com/Elsa-bingxue/SPREAD/blob/v0.2.5/CHANGELOG.md) · [Issues](https://github.com/Elsa-bingxue/SPREAD/issues)
