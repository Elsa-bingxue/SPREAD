# SPREAD

**S**patial **P**rogramme **R**eference for **E**stimating **A**ctivity **D**istributions

SPREAD predicts which molecular programmes are likely to be active together at a tissue site.
It uses spatial RNA from the site and its neighbours to estimate a joint distribution
from reference tissue. Where target measurements are available, the model quantifies
how far the observed profile departs from that reference.

[![PyPI](https://img.shields.io/pypi/v/spread-omics)](https://pypi.org/project/spread-omics/)

![SPREAD workflow](https://raw.githubusercontent.com/Elsa-bingxue/SPREAD/v0.2.0/docs/figures/Figure1.png)

[Figure 1 (PDF)](https://raw.githubusercontent.com/Elsa-bingxue/SPREAD/v0.2.0/docs/figures/Figure1.pdf) · [GitHub](https://github.com/Elsa-bingxue/SPREAD) · [Tutorials](https://github.com/Elsa-bingxue/SPREAD/tree/v0.2.0/notebooks) · [Data sources](https://github.com/Elsa-bingxue/SPREAD/blob/v0.2.0/docs/data.md)

## Install

Use Python 3.11 in a separate environment. Install the distribution `spread-omics`
and import it as `spread_spatial`.

```bash
python -m pip install "spread-omics==0.2.0"
spread-omics demo --fraction 0.25
```

The default example runs on CPU and generates synthetic data locally.
For interactive analysis, use `python -m pip install "spread-omics[notebooks]==0.2.0"`
and open the [example notebooks](https://github.com/Elsa-bingxue/SPREAD/tree/v0.2.0/notebooks).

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

## Inputs and outputs

In the mouse brain analysis, wild-type (WT) animals provide the reference. A neural
network predicts the mean for each programme. SPREAD then samples complete residual
vectors from similar reference sites, rescales them for RNA depth and calibrates
simultaneous prediction intervals on separate WT animals.

Start with [raw counts and coordinates](https://github.com/Elsa-bingxue/SPREAD/blob/v0.2.0/examples/from_counts.py)
or use [prepared arrays](https://github.com/Elsa-bingxue/SPREAD/blob/v0.2.0/docs/input_format.md).
The command line and Python interfaces return the same
[output fields](https://github.com/Elsa-bingxue/SPREAD/blob/v0.2.0/docs/output_schema.md).

```bash
spread-omics predict prepared.npz predictions.npz
```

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

## Software author

Bingxue Du

1. School of Life Science and Technology, Northwestern Polytechnical University, Xi’an, China
2. School of Biomedical Sciences, Li Ka Shing Faculty of Medicine, University of Hong Kong, Hong Kong, China

[Software citation](https://github.com/Elsa-bingxue/SPREAD/blob/v0.2.0/CITATION.cff) · [Release notes](https://github.com/Elsa-bingxue/SPREAD/releases/tag/v0.2.0) · [Report an issue](https://github.com/Elsa-bingxue/SPREAD/issues)
