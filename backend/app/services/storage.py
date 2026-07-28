"""MinIO client for streaming original documents to the citation viewer.

Read-only: this service never writes objects — ingestion owns that path
(pipelines/common/corpus_upload.py). Objects are stored with whatever
content-type fput_object defaulted to (application/octet-stream, verified
against the real bucket) so callers must set the response media type
explicitly rather than trust the stored metadata.
"""

from __future__ import annotations

from functools import lru_cache

import boto3

from app.core.settings import get_settings


@lru_cache
def get_s3_client():
    s = get_settings()

    return boto3.client(
        "s3",
        region_name=s.aws_region,
        aws_access_key_id=s.aws_access_key_id,
        aws_secret_access_key=s.aws_secret_access_key,
        aws_session_token=s.aws_session_token,
    )
