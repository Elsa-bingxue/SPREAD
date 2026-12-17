"""Command line tools for SPREAD."""
import argparse
import json
from pathlib import Path
import numpy as np
from . import __version__, run_spread
from .demo import FRACTIONS, demo


def main(argv=None):
    parser = argparse.ArgumentParser(prog="spread-omics", description=__doc__)
    parser.add_argument("--version", action="version", version="%(prog)s " + __version__)
    commands = parser.add_subparsers(dest="command", required=True)
    test = commands.add_parser("demo", help="Run a synthetic example offline")
    test.add_argument("--fraction", type=float, choices=FRACTIONS, default=1.0)
    task = commands.add_parser("predict", help="Fit and predict using prepared NPZ arrays")
    task.add_argument("input", type=Path)
    task.add_argument("output", type=Path)
    task.add_argument("--seed", type=int, default=11)
    task.add_argument("--neighbors", type=int, default=256)
    args = parser.parse_args(argv)
    import torch

    torch.set_num_threads(1)
    try:
        if args.command == "demo":
            print(json.dumps(demo(args.fraction), indent=2, allow_nan=False))
        else:
            if args.output.exists() or args.output.suffix.lower() != ".npz":
                parser.error("Choose a new .npz output path")
            with np.load(args.input, allow_pickle=False) as data:
                result = run_spread(dict(data), seed=args.seed, n_neighbors=args.neighbors)
            with args.output.open("xb") as fh:
                np.savez_compressed(fh, **result)
            print(f"Saved predictions for {len(result['mean'])} sites to {args.output}")
    except (OSError, ValueError, TypeError) as exc:
        parser.error(str(exc))
