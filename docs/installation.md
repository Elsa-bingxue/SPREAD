# Installation

Use a separate Python 3.11 environment. This release targets Python 3.10–3.12 with NumPy 1.x. The default installation uses NumPy, SciPy and PyTorch on CPU. The offline example needs no reference files or network access after installation.

## From PyPI

```bash
python -m pip install "spread-omics==0.2.5"
spread-omics demo --fraction 0.25
```

Use `python -m pip install "spread-omics[notebooks]==0.2.5"` for the notebook dependencies.

## From source

Open the directory containing `pyproject.toml`.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install .
python -m spread_spatial --version
spread-omics demo
python examples/quickstart.py
```

On Windows PowerShell, activate the environment with `.venv\Scripts\Activate.ps1`.

## From a wheel or source archive

Choose the archive you downloaded. Run one of the following commands in its directory.

```bash
python -m pip install spread_omics-0.2.5-py3-none-any.whl
python -m pip install spread_omics-0.2.5.tar.gz
```

A first installation can download dependencies. An offline installation requires a compatible PyTorch build, NumPy and SciPy already installed or available locally. The source archive also needs Hatchling.

## Tutorial

From the source directory, run

```bash
python -m pip install ".[notebooks]"
jupyter lab notebooks/01_spatial_prediction.ipynb
```

For Conda, `conda env create -f environment.yml` installs the development and notebook extras from the repository root.

## Package checks

```bash
python -m pip install ".[dev]"
python -m pytest -q
python -m build
python -m twine check --strict dist/*
```

The [study evaluation](../reproduction/README.md) uses separately prepared reference folds. The unit tests and notebook use generated data.
