import argparse
import json
from pathlib import Path
from .metrics import report


def main():
    parser = argparse.ArgumentParser(
        description="Report reviewed Mandarin evaluation results; no provider calls"
    )
    parser.add_argument("rows", type=Path)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    rows = [json.loads(line) for line in args.rows.read_text().splitlines() if line.strip()]
    args.output.write_text(
        json.dumps(report(rows, manifest=json.loads(args.manifest.read_text())), indent=2) + "\n"
    )


if __name__ == "__main__":
    main()
