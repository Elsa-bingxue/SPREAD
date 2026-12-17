# SPREAD notebooks

The two notebooks run on simulated spatial RNA sections. Cells include example outputs so the analyses can be read on GitHub. Results in these notebooks illustrate the interfaces and have no biological interpretation.

| Notebook | What it demonstrates | Paper context |
| --- | --- | --- |
| [01 · Joint prediction](01_spatial_prediction.ipynb) | Sample joint profiles, inspect a two-programme projection, calculate simultaneous coverage and shuffle programme pairings | Figs. 1–2 |
| [02 · Count sensitivity](02_count_sensitivity.ipynb) | Compare five reductions of RNA input while holding sites and targets fixed | Fig. 3 |

Run from the repository root in a Python 3.11 environment.

```bash
python -m pip install ".[notebooks]"
jupyter lab notebooks
```

For new samples, see [the count example](../examples/from_counts.py) and [input guide](../docs/input_format.md). The [data index](../docs/data.md) links to the original studies. The [WT evaluation script](../reproduction/README.md) accepts processed folds.
