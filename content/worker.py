"""python -m content.worker --repository services.api.app.content_jobs:create_store --once"""

import argparse
import importlib
import os
import time
from content.jobs import GenerationWorker
from content.provider import OpenAICandidateGenerator


def main():
    parser = argparse.ArgumentParser(description="Process approved generation jobs into reviewable drafts")
    parser.add_argument("--repository", default="services.api.app.content_jobs:create_store")
    parser.add_argument("--once", action="store_true")
    parser.add_argument("--poll-seconds", type=float, default=2)
    args = parser.parse_args()
    if not 0.1 <= args.poll_seconds <= 30:
        parser.error("poll-seconds must be between 0.1 and 30")
    module, attribute = args.repository.split(":", 1)
    repository = getattr(importlib.import_module(module), attribute)()
    model = os.environ.get("AI_TEXT_MODEL")
    key = os.environ.get("AI_API_KEY")
    if not model or not key:
        parser.error("AI_TEXT_MODEL and AI_API_KEY are required; no implicit mock provider")
    provider = OpenAICandidateGenerator(
        api_key=key, model=model, base_url=os.environ.get("AI_BASE_URL", "https://api.openai.com/v1")
    )
    worker = GenerationWorker(repository, provider)
    while True:
        processed = worker.run_once()
        if args.once:
            return
        if not processed:
            time.sleep(args.poll_seconds)


if __name__ == "__main__":
    main()
