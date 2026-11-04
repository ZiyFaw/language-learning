import argparse
import json
from pathlib import Path
from content.sources import CurriculumImport
from content.validation import validate_asset
from packages.contracts import Asset


def main():
    parser = argparse.ArgumentParser(description="Validate licensed catalog and content candidate JSON")
    parser.add_argument("catalog", type=Path, help="CurriculumImport JSON, including source manifests")
    parser.add_argument("--asset", type=Path)
    parser.add_argument("--audio-key", action="append", default=[])
    args = parser.parse_args()
    catalog = CurriculumImport.model_validate_json(args.catalog.read_text())
    issues = []
    if args.asset:
        asset = Asset.model_validate_json(args.asset.read_text())
        issues = validate_asset(asset, catalog.entries, available_audio_keys=args.audio_key)
    print(json.dumps({"valid": not issues, "issues": issues, "entries": len(catalog.entries)}))
    raise SystemExit(1 if issues else 0)


if __name__ == "__main__":
    main()
