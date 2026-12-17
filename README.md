# SPREAD

SPREAD estimates the joint distribution of molecular programme activities at a tissue site
from its spatial RNA profile and the profiles of neighbouring sites.
In the 5xFAD mouse study, the reference consists of wild-type brain sections.
The Energy score measures how closely a site's observed programme profile
agrees with its predicted reference distribution.

[![Package checks](https://github.com/Elsa-bingxue/SPREAD/actions/workflows/test.yml/badge.svg)](https://github.com/Elsa-bingxue/SPREAD/actions/workflows/test.yml)

![SPREAD estimates joint programme activity from a WT reference. The two PD studies test RNA transfer and RNA-to-MSI prediction separately.](docs/figures/Figure1.png)

[Figure 1 (PDF)](docs/figures/Figure1.pdf) · [Model](docs/model.md) · [Input format](docs/input_format.md) · [Output fields](docs/output_schema.md) · [Study data](#data-sources)

## Installation

Python 3.10–3.12. The examples run on CPU.

```bash
python -m pip install "https://github.com/Elsa-bingxue/SPREAD/archive/refs/tags/v0.2.3.zip"
spread-omics demo --fraction 0.25
```

From a local checkout, run `python -m pip install .` in the repository root.
See [installation and tests](docs/installation.md) for environment details.

## Joint prediction

```python
from spread_spatial import energy_score, run_spread
from spread_spatial.demo import example_inputs

data = example_inputs(fraction=0.25)
observed = data.pop("query_y")
result = run_spread(data)

print(result["samples"].shape)  # (16, 64, 14)
print(energy_score(result["samples"], observed).mean())
```

The example retains 25% of input counts at 16 simulated sites. The last two
dimensions index 64 joint draws and 14 programmes. Only the Energy score
uses the measured query profiles.

The neural network estimates each programme mean. SPREAD samples whole residual
vectors from reference sites with similar RNA profiles, then adjusts the residual
scale for RNA depth. An independent set of reference animals supplies the
calibration for simultaneous prediction intervals.

## Spatial RNA sections

The [count matrix example](examples/from_counts.py) builds neighbourhoods within each
section. It keeps animals in separate training, calibration and test sets and
estimates all transformations on the training set. For [prepared arrays](docs/input_format.md),
run the command below.

```bash
spread-omics predict prepared.npz predictions.npz
```

## Notebooks

| Analysis | Notebook | Python script |
| --- | --- | --- |
| Site-level prediction and programme dependence | [Joint profiles](notebooks/01_spatial_prediction.ipynb) | [quickstart.py](examples/quickstart.py) |
| Coverage and interval width at five input depths | [Count sensitivity](notebooks/02_count_sensitivity.ipynb) | [compare_depths.py](examples/compare_depths.py) |

Both notebooks include outputs from simulated sections. To run them locally, install
`python -m pip install ".[notebooks]"` and open `jupyter lab notebooks`.

## Data sources

| Original record | Tissue | Use in SPREAD | Figure |
| --- | --- | --- | --- |
| [GSE233208](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE233208) | 5xFAD and WT mouse brain | WT training, calibration, prediction and plaque analysis | 1–3, 5 |
| [GSE233208](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE233208) | Human AD and control cortex | Age-matched comparison using conditional means | 5e |
| [GSE152506](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE152506) | AppNL-G-F study, WT sections | External transfer and myelination example | 1a,c, 3 |
| [GSE282203](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE282203) | APP23 study, WT sections | External transfer to naturally sparse sites | 1a, S3 |
| [GSE233983](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE233983) | Young and aged mouse brain | Transfer across ages | 1a, S3 |
| [GSE298680](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE298680) | PD study, 24 striatal sections | Predict programme activity with the fixed WT model | 1a, S3 |
| [GSE220442](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE220442) | Human middle temporal gyrus | Reference removal and restoration across donors | 4 |
| [Mendeley Data v1](https://data.mendeley.com/datasets/w7nw4km7xd/1) | PD study, paired RNA and MSI in three mice | Fit on two mice and predict two ion intensities in the third | 1a, 6 |

[Study design](docs/data.md) describes the samples used in each analysis.
The [five-fold WT evaluation](reproduction/README.md) starts from processed arrays.
Study matrices, split files and fitted weights are separate from the software.

[Software citation](CITATION.cff) · [Changes](CHANGELOG.md) · [Copyright](NOTICE) · [Issues](https://github.com/Elsa-bingxue/SPREAD/issues)
