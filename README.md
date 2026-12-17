# SPREAD

**S**patial **P**rogramme **R**eference for **E**stimating **A**ctivity **D**istributions

SPREAD predicts which molecular programmes are likely to be active together at a tissue site.
It uses spatial RNA from the site and its neighbours to estimate a joint distribution
from reference tissue. Where target measurements are available, the model quantifies
how far the observed profile departs from that reference.

[![Package checks](https://github.com/Elsa-bingxue/SPREAD/actions/workflows/test.yml/badge.svg)](https://github.com/Elsa-bingxue/SPREAD/actions/workflows/test.yml)

![SPREAD workflow](docs/figures/Figure1.png)

[Figure 1 (PDF)](docs/figures/Figure1.pdf) · [Inputs](docs/input_format.md) · [Output fields](docs/output_schema.md) · [Notebooks](notebooks/README.md) · [Study data](#data-sources)

## Install

Use Python 3.11 in a separate environment. Install from the tagged source
and import the package as `spread_spatial`.

```bash
python -m pip install "https://github.com/Elsa-bingxue/SPREAD/archive/refs/tags/v0.2.0.zip"
spread-omics demo --fraction 0.25
```

The demo runs on CPU without downloading study files. For a local checkout,
run `python -m pip install .` from the repository root. See the
[installation guide](docs/installation.md) for development and notebook environments.

## Quick start

```python
from spread_spatial import energy_score, run_spread
from spread_spatial.demo import example_inputs

data = example_inputs(fraction=0.25)
observed = data.pop("query_y")
result = run_spread(data)

print(result["samples"].shape)  # (16, 64, 14)
print(energy_score(result["samples"], observed).mean())
```

Each of the 16 synthetic sites has 64 draws of a 14-programme profile. Each draw
uses one reference residual vector, so all 14 values retain their original pairing.
The measured targets are set aside until scoring. They are optional for prediction.

## Run on your own sections

Start with a sites-by-genes count matrix, coordinates and section identifiers. Keep
training, calibration and test animals disjoint. Use [the count example](examples/from_counts.py)
to construct within-section neighbourhoods and prepare the input and target panels.
For prepared arrays, see the [input guide](docs/input_format.md).

```bash
spread-omics predict prepared.npz predictions.npz
```

In the mouse brain analysis, wild-type (WT) animals provide the reference. A neural
network predicts the mean for each programme. SPREAD then samples complete residual
vectors from similar reference sites, rescales them for RNA depth and calibrates
simultaneous prediction intervals on separate WT animals.

The [model guide](docs/model.md) covers local reference weights, depth adjustment and
programme shuffling. A large deviation is evidence of disagreement with the reference.
Interpreting it as a disease response requires independent biological evidence.

## Tutorials

| Question | Notebook | Script |
| --- | --- | --- |
| What profiles are plausible at one site? | [Joint prediction](notebooks/01_spatial_prediction.ipynb) | [Quick start](examples/quickstart.py) |
| What changes when the input counts fall? | [Count sensitivity](notebooks/02_count_sensitivity.ipynb) | [Five input fractions](examples/compare_depths.py) |

Both notebooks include outputs from simulated sections. To run them from a checkout, use
`python -m pip install ".[notebooks]"` and `jupyter lab notebooks`.

## Data sources

| Original record | Tissue | Use in SPREAD | Figure |
| --- | --- | --- | --- |
| [GSE233208](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE233208) | 5xFAD and WT mouse brain | WT training, calibration, prediction and plaque analysis | 1–3, 5 |
| [GSE233208](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE233208) | Human AD and control cortex | Age-matched comparison using conditional means | 5e |
| [GSE152506](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE152506) | AppNL-G-F study, WT sections | External transfer and myelination example | 1c, 3 |
| [GSE282203](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE282203) | APP23 study, WT sections | External transfer to naturally sparse sites | S3 |
| [GSE233983](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE233983) | Young and aged mouse brain | Transfer across ages | S3 |
| [GSE298680](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE298680) | 6-OHDA mouse striatum | Transfer of the frozen RNA model | S3 |
| [GSE220442](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE220442) | Human middle temporal gyrus | Reference removal and restoration across donors | 4 |
| [Mendeley Data v1](https://data.mendeley.com/datasets/w7nw4km7xd/1) | Mouse PD, paired spatial RNA and MSI | Separate model for two ion intensities | 6 |

The links open the original studies. The two PD analyses use different datasets.
The human and mouse samples from GSE233208 are analysed separately. Please cite the
original studies when using their data.

The package includes the programme definitions and generates synthetic examples locally.
Study matrices, trained weights and processed folds are not distributed here. Repeating
a study analysis requires the corresponding sample selections, transformations and splits.

[Study selection and access details](docs/data.md) · [WT evaluation from prepared folds](reproduction/README.md)

## Software author

Bingxue Du

1. School of Life Science and Technology, Northwestern Polytechnical University, Xi’an, China
2. School of Biomedical Sciences, Li Ka Shing Faculty of Medicine, University of Hong Kong, Hong Kong, China

[Software citation](CITATION.cff) · [Changes](CHANGELOG.md) · [Copyright](NOTICE) · [Report an issue](https://github.com/Elsa-bingxue/SPREAD/issues)
