"""Private S3 object storage. Credentials use the SDK's scoped identity chain."""

import hashlib
import boto3


class MediaStore:
    def __init__(self, settings):
        if not settings.media_bucket:
            raise ValueError("MEDIA_BUCKET is not configured")
        self.bucket = settings.media_bucket
        self.client = boto3.client("s3", endpoint_url=settings.object_endpoint)

    def put(self, key, data, content_type="audio/mp4"):
        digest = hashlib.sha256(data).hexdigest()
        self.client.put_object(
            Bucket=self.bucket,
            Key=key,
            Body=data,
            ContentType=content_type,
            Metadata={"sha256": digest},
        )
        return digest

    def read(self, key):
        return self.client.get_object(Bucket=self.bucket, Key=key)["Body"].read()

    def delete(self, key):
        # Erasure includes every historical version and delete marker, not merely the visible object.
        if not key.startswith("learners/"):
            raise ValueError("learner erasure must not remove immutable production content")
        paginator = self.client.get_paginator("list_object_versions")
        found = False
        for page in paginator.paginate(Bucket=self.bucket, Prefix=key):
            objects = [
                {"Key": item["Key"], "VersionId": item["VersionId"]}
                for item in [*page.get("Versions", []), *page.get("DeleteMarkers", [])]
                if item["Key"] == key
            ]
            for start in range(0, len(objects), 1000):
                found = True
                result = self.client.delete_objects(
                    Bucket=self.bucket, Delete={"Objects": objects[start : start + 1000], "Quiet": True}
                )
                if result.get("Errors"):
                    raise RuntimeError("object_version_deletion_failed")
        if not found:
            self.client.delete_object(Bucket=self.bucket, Key=key)

    def url(self, key):
        head = self.client.head_object(Bucket=self.bucket, Key=key)
        return {
            "url": self.client.generate_presigned_url(
                "get_object", Params={"Bucket": self.bucket, "Key": key}, ExpiresIn=300
            ),
            "expires_in": 300,
            "checksum": head.get("Metadata", {}).get("sha256"),
        }


def inspect_audio(data, mime, hinted_seconds=0):
    """Bound media cost using parsed container metadata, never a client assertion."""
    import io
    import math
    from mutagen import File

    try:
        media = File(io.BytesIO(data))
        duration = float(media.info.length)
        permitted = {"audio/mp4": {"MP4"}, "audio/mpeg": {"MP3"}, "audio/wav": {"WAVE"}}
        if type(media).__name__ not in permitted.get(mime, set()):
            raise ValueError()
        if not math.isfinite(duration) or not 0 < duration <= 120:
            raise ValueError()
        if hinted_seconds and abs(hinted_seconds - duration) > max(2, duration * 0.1):
            raise ValueError()
    except Exception as exc:
        raise ValueError("invalid_audio_metadata") from exc
    return math.ceil(duration)
