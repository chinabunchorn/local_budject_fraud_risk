"""Upload the normalized real corpus + generated manifest to AWS S3.

Idempotent: objects overwrite under their normalized keys, manifest.yaml is
regenerated from the tree every run. Originals on disk stay untouched.

    uv run python -m common.corpus_upload [tree_root]
"""

from __future__ import annotations

import sys
from pathlib import Path

import boto3

from common.corpus_catalog import walk_corpus
from common.manifest_gen import generate_manifest
from common.settings import (
    corpus_bucket,
    aws_access_key_id,
    aws_secret_access_key,
    aws_session_token,
    aws_region,
    aws_endpoint_url
)

MANIFEST_KEY = "manifest.yaml"


def _s3_client():
    return boto3.client(
        "s3",
        aws_access_key_id=aws_access_key_id(),
        aws_secret_access_key=aws_secret_access_key(),
        aws_session_token=aws_session_token(),
        region_name=aws_region(),
    )


def upload_corpus(root: Path) -> int:
    entries = walk_corpus(root)

    problems = [
        e for e in entries
        if not e.is_pdf or "unrecognized-layout" in e.anomalies
    ]

    if problems:
        for e in problems:
            print(f"REFUSING: {e.source_path} → {e.anomalies}", file=sys.stderr)
        raise SystemExit(
            "corpus contains unrecognized/non-PDF files — fix before upload"
        )

    manifest_yaml = generate_manifest(entries)

    client = _s3_client()
    bucket = corpus_bucket()

    # Upload every PDF
    for entry in entries:
        client.upload_file(
            Filename=str(root / entry.source_path),
            Bucket=bucket,
            Key=entry.normalized_key,
        )

    # Upload manifest
    client.put_object(
        Bucket=bucket,
        Key=MANIFEST_KEY,
        Body=manifest_yaml.encode("utf-8"),
        ContentType="text/yaml",
    )

    print(f"uploaded {len(entries)} objects + {MANIFEST_KEY} to bucket '{bucket}'")
    return len(entries)


if __name__ == "__main__":
    upload_corpus(
        Path(sys.argv[1] if len(sys.argv) > 1 else "../data/corpus/real_data")
    )