"""Private S3 object storage. Credentials use the SDK's scoped identity chain."""
import hashlib
import boto3

class MediaStore:
    def __init__(self,settings):
        if not settings.media_bucket: raise ValueError("MEDIA_BUCKET is not configured")
        self.bucket=settings.media_bucket
        self.client=boto3.client("s3",endpoint_url=settings.object_endpoint)
    def put(self,key,data,content_type="audio/mp4"):
        digest=hashlib.sha256(data).hexdigest()
        self.client.put_object(Bucket=self.bucket,Key=key,Body=data,ContentType=content_type,
            ServerSideEncryption="AES256",Metadata={"sha256":digest})
        return digest
    def read(self,key): return self.client.get_object(Bucket=self.bucket,Key=key)["Body"].read()
    def delete(self,key): self.client.delete_object(Bucket=self.bucket,Key=key)
    def url(self,key):
        head=self.client.head_object(Bucket=self.bucket,Key=key)
        return {"url":self.client.generate_presigned_url("get_object",Params={"Bucket":self.bucket,"Key":key},ExpiresIn=300),
            "expires_in":300,"checksum":head.get("Metadata",{}).get("sha256")}
