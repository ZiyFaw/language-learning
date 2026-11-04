"""Produce a bounded draft audio version for editorial import using configured provider/storage."""

import argparse
import asyncio
from pathlib import Path
from packages.contracts import Asset
from content.audio import produce_audio_draft


def main():
    parser = argparse.ArgumentParser(
        description="Synthesize and store private draft content audio; never publish"
    )
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--new-asset-id", required=True)
    parser.add_argument("--new-version", type=int, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("output already exists; inspect the prior draft receipt rather than regenerate")
    if not args.output.parent.is_dir():
        parser.error("output parent directory must exist")
    from packages.ai_adapters.service import AIService
    from services.api.app.media import MediaStore
    from services.api.app.config import Settings

    service = AIService()
    if service.config.provider == "mock":
        parser.error("real approved synthesis provider required; mock does not produce Mandarin audio")
    source = Asset.model_validate_json(args.candidate.read_text())
    result = asyncio.run(
        produce_audio_draft(
            source,
            new_asset_id=args.new_asset_id,
            new_version=args.new_version,
            provider=service,
            storage=MediaStore(Settings.from_env()),
            voice=service.config.voice,
            model_version=service.config.speech_model,
        )
    )
    # Exclusive output prevents overwriting a prior version/receipt. Audio object key is content addressed.
    with args.output.open("x") as output:
        output.write(result.model_dump_json(indent=2) + "\n")
    print(f"Draft created: {result.id} v{result.version}; human audio review is pending.")


if __name__ == "__main__":
    main()
