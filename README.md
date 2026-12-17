# SPREAD

SPREAD predicts how molecular programmes vary together at a tissue site.
It estimates their joint distribution from spatial RNA measured at the site
and its neighbours. In the 5xFAD study, wild-type (WT) brain sections
provide the reference. Where target programmes have been measured, the
Energy score quantifies how far the observed profile departs from the WT prediction.

[![PyPI](https://img.shields.io/pypi/v/spread-omics)](https://pypi.org/project/spread-omics/) [![Package checks](https://github.com/Elsa-bingxue/SPREAD/actions/workflows/test.yml/badge.svg)](https://github.com/Elsa-bingxue/SPREAD/actions/workflows/test.yml)

![SPREAD workflow showing spatial RNA inputs, the WT reference, joint prediction and local deviation scores](docs/figures/Figure1.png)

[Figure 1 (PDF)](docs/figures/Figure1.pdf) · [Model](docs/model.md) · [Study data](#data-sources)

## Install

```bash
python -m pip install "spread-omics==0.2.4"
```

Use Python 3.10–3.12. The package installs NumPy, SciPy and PyTorch.
Import it as `spread_spatial`. The examples run on CPU.

## Inputs

For a new tissue section, start with a sites-by-genes count matrix,
gene names, spatial coordinates, section identifiers and animal or donor
identifiers. Keep the site order consistent across arrays.

The [count example](examples/from_counts.py) builds neighbourhoods within
each section. The [gene panel](src/spread_spatial/data/programmes.csv)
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

Each of the 64 draws contains all 14 programme activities. A neural network
estimates the mean profile. SPREAD samples a complete residual vector from
a reference site with similar RNA features. It centres the draws and adjusts
each programme’s scale for RNA depth before adding the predicted mean.

| Output | Interpretation |
| --- | --- |
| `mean` | Predicted activity of each programme at each site |
| `samples` | Joint profiles, ordered by site, draw and programme |
| `indices` | Training row that supplied each residual vector |
| `lower`, `upper` | Simultaneous prediction bounds when calibration data are supplied |

For [prepared arrays](docs/input_format.md), the command line writes the
[predictions](docs/output_schema.md) to a compressed NumPy file.

```bash
spread-omics predict prepared.npz predictions.npz
```

## Notebooks

Both notebooks include results for simulated tissue sections.

| Analysis | Example | Notebook |
| --- | --- | --- |
| Joint prediction | Shuffle draws within each programme to test the effect of programme dependence | [Open notebook](notebooks/01_spatial_prediction.ipynb) |
| RNA depth | Compare Energy score, coverage and interval width at five input depths | [Open notebook](notebooks/02_count_sensitivity.ipynb) |

To rerun the examples, download the [source code](https://github.com/Elsa-bingxue/SPREAD/archive/refs/tags/v0.2.4.zip)
and run these commands from the extracted directory.

```bash
python -m pip install "spread-omics[notebooks]==0.2.4"
jupyter lab notebooks
```

## Data sources

| Original record | Tissue | Use in SPREAD | Figure |
| --- | --- | --- | --- |
| [GSE233208](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE233208) | 5xFAD and WT mouse brain | WT training, calibration, prediction and plaque analysis | 1–3, 5 |
| [GSE233208](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE233208) | Human AD and control cortex | Age-matched comparison using conditional means | 5e |
| [GSE152506](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE152506) | AppNL-G-F study, WT sections | External transfer and myelination example | 1a, 1c, 3 |
| [GSE282203](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE282203) | APP23 study, WT sections | External transfer to naturally sparse sites | 1a, S3 |
| [GSE233983](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE233983) | Young and aged mouse brain | Transfer across ages | 1a, S3 |
| [GSE298680](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE298680) | PD study, 24 striatal sections | Predict programme activity with the fixed WT model | 1a, S3 |
| [GSE220442](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE220442) | Human middle temporal gyrus | Reference removal and restoration across donors | 4 |
| [Mendeley Data v1](https://data.mendeley.com/datasets/w7nw4km7xd/1) | PD study, paired RNA and MSI in three mice | Fit on two mice and predict two ion intensities in the third | 1a, 6 |

The [data guide](docs/data.md) describes cohort selection and sample sizes.
The [five-fold WT evaluation](reproduction/README.md) uses processed study
arrays. The package excludes study matrices, split files and fitted weights.

## Documentation

[Installation](docs/installation.md) · [Inputs](docs/input_format.md) · [Outputs](docs/output_schema.md) · [Software citation](CITATION.cff) · [Release notes](CHANGELOG.md) · [Copyright](NOTICE) · [Issues](https://github.com/Elsa-bingxue/SPREAD/issues)
