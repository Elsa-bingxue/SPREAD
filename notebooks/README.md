# Spatial RNA tutorials

| Notebook | Data | Analysis |
| --- | --- | --- |
| [Joint prediction](01_spatial_prediction.ipynb) | One simulated test section | Joint samples, simultaneous coverage and a programme shuffling control |
| [Count sensitivity](02_count_sensitivity.ipynb) | Fixed sites at five input fractions | Energy score, coverage and interval width |

Both notebooks include output. To rerun them, execute these commands from the repository root.

```bash
python -m pip install ".[notebooks]"
jupyter lab notebooks
```

[Input format](../docs/input_format.md) · [Study data](../docs/data.md) · [WT evaluation](../reproduction/README.md)
