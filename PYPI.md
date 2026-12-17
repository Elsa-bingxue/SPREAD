# SPREAD

SPREAD estimates the joint distribution of molecular programme activities at a tissue site
from its spatial RNA profile and the profiles of neighbouring sites.
In the 5xFAD mouse study, the reference consists of wild-type brain sections.
The Energy score measures how closely a site's observed programme profile
agrees with its predicted reference distribution.

[![PyPI](https://img.shields.io/pypi/v/spread-omics)](https://pypi.org/project/spread-omics/)

![SPREAD estimates joint programme activity from a WT reference. The two PD studies test RNA transfer and RNA-to-MSI prediction separately.](https://raw.githubusercontent.com/Elsa-bingxue/SPREAD/v0.2.3/docs/figures/Figure1.png)

[Figure 1 (PDF)](https://raw.githubusercontent.com/Elsa-bingxue/SPREAD/v0.2.3/docs/figures/Figure1.pdf) · [GitHub](https://github.com/Elsa-bingxue/SPREAD) · [Model](https://github.com/Elsa-bingxue/SPREAD/blob/v0.2.3/docs/model.md) · [Notebooks](https://github.com/Elsa-bingxue/SPREAD/tree/v0.2.3/notebooks)

## Installation

Python 3.10–3.12. The examples run on CPU.

```bash
python -m pip install "spread-omics==0.2.3"
spread-omics demo --fraction 0.25
```

The distribution name is `spread-omics`. Import the package as `spread_spatial`.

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

The [count matrix example](https://github.com/Elsa-bingxue/SPREAD/blob/v0.2.3/examples/from_counts.py) starts from gene counts, spatial
coordinates and section identifiers. The file interface accepts
[prepared arrays](https://github.com/Elsa-bingxue/SPREAD/blob/v0.2.3/docs/input_format.md) and returns
[joint samples and interval bounds](https://github.com/Elsa-bingxue/SPREAD/blob/v0.2.3/docs/output_schema.md).

```bash
spread-omics predict prepared.npz predictions.npz
```

[Joint prediction notebook](https://github.com/Elsa-bingxue/SPREAD/blob/v0.2.3/notebooks/01_spatial_prediction.ipynb) · [Count sensitivity notebook](https://github.com/Elsa-bingxue/SPREAD/blob/v0.2.3/notebooks/02_count_sensitivity.ipynb)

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

Study matrices, split files and fitted weights are separate from the software.
The [study guide](https://github.com/Elsa-bingxue/SPREAD/blob/v0.2.3/docs/data.md) lists the samples used in each analysis.

[Software citation](https://github.com/Elsa-bingxue/SPREAD/blob/v0.2.3/CITATION.cff) · [Release notes](https://github.com/Elsa-bingxue/SPREAD/releases/tag/v0.2.3) · [Issues](https://github.com/Elsa-bingxue/SPREAD/issues)
