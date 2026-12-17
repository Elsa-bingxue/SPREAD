# SPREAD

SPREAD predicts how molecular programmes vary together at a tissue site.
It estimates their joint distribution from spatial RNA measured at the site
and its neighbours. In the 5xFAD study, wild-type (WT) brain sections
provide the reference. Where target programmes have been measured, the
Energy score quantifies how far the observed profile departs from the WT prediction.

[![PyPI](https://img.shields.io/pypi/v/spread-omics)](https://pypi.org/project/spread-omics/)

![SPREAD workflow showing spatial RNA inputs, the WT reference, joint prediction and local deviation scores](https://raw.githubusercontent.com/Elsa-bingxue/SPREAD/v0.2.4/docs/figures/Figure1.png)

[Figure 1 (PDF)](https://raw.githubusercontent.com/Elsa-bingxue/SPREAD/v0.2.4/docs/figures/Figure1.pdf) · [Model](https://github.com/Elsa-bingxue/SPREAD/blob/v0.2.4/docs/model.md) · [GitHub](https://github.com/Elsa-bingxue/SPREAD)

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

The [count example](https://github.com/Elsa-bingxue/SPREAD/blob/v0.2.4/examples/from_counts.py) builds neighbourhoods within
each section. The [gene panel](https://github.com/Elsa-bingxue/SPREAD/blob/v0.2.4/src/spread_spatial/data/programmes.csv)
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

For [prepared arrays](https://github.com/Elsa-bingxue/SPREAD/blob/v0.2.4/docs/input_format.md), the command line writes the
[predictions](https://github.com/Elsa-bingxue/SPREAD/blob/v0.2.4/docs/output_schema.md) to a compressed NumPy file.

```bash
spread-omics predict prepared.npz predictions.npz
```

## Notebooks

Both notebooks include results for simulated tissue sections.

| Analysis | Example | Notebook |
| --- | --- | --- |
| Joint prediction | Shuffle draws within each programme to test the effect of programme dependence | [Open notebook](https://github.com/Elsa-bingxue/SPREAD/blob/v0.2.4/notebooks/01_spatial_prediction.ipynb) |
| RNA depth | Compare Energy score, coverage and interval width at five input depths | [Open notebook](https://github.com/Elsa-bingxue/SPREAD/blob/v0.2.4/notebooks/02_count_sensitivity.ipynb) |

To rerun the examples, download the [source code](https://github.com/Elsa-bingxue/SPREAD/archive/refs/tags/v0.2.4.zip)
and run these commands from the extracted directory.

```bash
python -m pip install "spread-omics[notebooks]==0.2.4"
jupyter lab notebooks
```

## Data sources

- **Alzheimer’s disease.** [GSE233208](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE233208) contains the 5xFAD mouse study and human cortical samples. The human comparison uses the conditional mean. [GSE152506](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE152506) and [GSE282203](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE282203) supply WT sections from the AppNL-G-F and APP23 studies.
- **Ageing and cortical anatomy.** [GSE233983](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE233983) supplies young and aged mouse brain sections. The reference removal analysis uses human cortex from [GSE220442](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE220442).
- **Parkinson’s disease.** We applied the fixed WT model to 24 striatal sections from [GSE298680](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE298680). In the [paired RNA and mass spectrometry imaging study](https://data.mendeley.com/datasets/w7nw4km7xd/1), we fitted a separate model on two mice and predicted the intensities of ions associated with dopamine and 3-methoxytyramine in the third.

The [data guide](https://github.com/Elsa-bingxue/SPREAD/blob/v0.2.4/docs/data.md) describes cohort selection and sample sizes.
The [five-fold WT evaluation](https://github.com/Elsa-bingxue/SPREAD/blob/v0.2.4/reproduction/README.md) uses processed study
arrays. The package excludes study matrices, split files and fitted weights.

## Documentation

[Installation](https://github.com/Elsa-bingxue/SPREAD/blob/v0.2.4/docs/installation.md) · [Inputs](https://github.com/Elsa-bingxue/SPREAD/blob/v0.2.4/docs/input_format.md) · [Outputs](https://github.com/Elsa-bingxue/SPREAD/blob/v0.2.4/docs/output_schema.md) · [Software citation](https://github.com/Elsa-bingxue/SPREAD/blob/v0.2.4/CITATION.cff) · [Release notes](https://github.com/Elsa-bingxue/SPREAD/blob/v0.2.4/CHANGELOG.md) · [Issues](https://github.com/Elsa-bingxue/SPREAD/issues)
