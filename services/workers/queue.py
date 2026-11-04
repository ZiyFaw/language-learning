"""SQS wakeups carry identifiers only; durable database jobs remain the source of truth."""

import json
from typing import Any


class SQSQueue:
    def __init__(self, client: Any, queue_url: str):
        self.client, self.queue_url = client, queue_url

    def send(self, job_id: str):
        return self.client.send_message(QueueUrl=self.queue_url, MessageBody=json.dumps({"job_id": job_id}))

    def receive(self) -> list[dict]:
        return self.client.receive_message(
            QueueUrl=self.queue_url, MaxNumberOfMessages=1, WaitTimeSeconds=20, VisibilityTimeout=120
        ).get("Messages", [])

    def acknowledge(self, receipt: str):
        self.client.delete_message(QueueUrl=self.queue_url, ReceiptHandle=receipt)

    async def drain_once(self, worker) -> bool:
        messages = self.receive()
        for message in messages:
            # Database claim handles duplicates, expiry and already deleted accounts.
            await worker.run_once()
            self.acknowledge(message["ReceiptHandle"])
        return bool(messages)
