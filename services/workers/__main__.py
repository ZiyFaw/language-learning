import asyncio
import importlib
import os
from packages.ai_adapters import AIService
from .writing import WritingWorker


async def main():
    # Deliberate import of a configured application factory, never job-supplied code.
    factory = os.getenv("JOB_STORE_FACTORY", "services.api.app.jobs:create_job_store")
    if factory != "services.api.app.jobs:create_job_store":
        raise ValueError("Unsupported job store factory")
    module, symbol = factory.split(":")
    store = getattr(importlib.import_module(module), symbol)()
    worker = WritingWorker(store, AIService(), os.getenv("WORKER_ID", "writing-worker"))
    while True:
        if not await worker.run_once():
            await asyncio.sleep(1)


if __name__ == "__main__":
    asyncio.run(main())
