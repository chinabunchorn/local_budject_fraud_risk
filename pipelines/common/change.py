import boto3

from common.settings import (
    aws_access_key_id,
    aws_secret_access_key,
    aws_session_token,
    aws_region,
    corpus_bucket,
)

client = boto3.client(
    "s3",
    aws_access_key_id=aws_access_key_id(),
    aws_secret_access_key=aws_secret_access_key(),
    aws_session_token=aws_session_token(),
    region_name=aws_region(),
)

bucket = corpus_bucket()

old_prefix = (
    "ตำบลหัวเขา/projects/2566/"
    "โครงการก่อสร้างก่อสร้างถนนคอนกรีตเสริมเหล็ก หมู่ที่ ๔ บ้านวัดไทร_/"
)

new_prefix = (
    "ตำบลหัวเขา/projects/2566/"
    "โครงการก่อสร้างก่อสร้างถนนคอนกรีตเสริมเหล็ก หมู่ที่ ๔ บ้านวัดไทร/"
)

response = client.list_objects_v2(Bucket=bucket, Prefix=old_prefix)

for obj in response.get("Contents", []):
    old_key = obj["Key"]
    new_key = old_key.replace(old_prefix, new_prefix, 1)

    print(f"Copying:\n  {old_key}\n→ {new_key}")

    client.copy_object(
        Bucket=bucket,
        CopySource={"Bucket": bucket, "Key": old_key},
        Key=new_key,
    )

    client.delete_object(
        Bucket=bucket,
        Key=old_key,
    )

print("Done!")