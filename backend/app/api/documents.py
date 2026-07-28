"""Source-document streaming for the citation viewer.

The reasoning-evidence viewer shows the real PDF instead of just the OCR/
Docling-extracted chunk text, jumped to the cited page via a `#page=N`
fragment on the frontend — this endpoint is what makes that possible. Content
is streamed straight from MinIO through the app (never exposing MinIO to the
browser); the stored object's content-type is unreliable (verified
application/octet-stream on real uploads) so `application/pdf` is forced here.
"""

from __future__ import annotations

import uuid
from urllib.parse import quote

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from botocore.exceptions import ClientError
from sqlalchemy import select

from app.core.dependencies import SessionDep, get_current_user
from app.core.settings import get_settings
from app.db.models import Document
import boto3

router = APIRouter(
    prefix="/documents", tags=["documents"], dependencies=[Depends(get_current_user)]
)


@router.get("/{document_id}/file")
async def get_document_file(document_id: uuid.UUID, session: SessionDep) -> StreamingResponse:
    doc = (
        await session.execute(select(Document).where(Document.id == document_id))
    ).scalar_one_or_none()
    if doc is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="ไม่พบเอกสาร")

    settings = get_settings()
    client = boto3.client(
    "s3",
    aws_access_key_id=settings.aws_access_key_id,
    aws_secret_access_key=settings.aws_secret_access_key,
    aws_session_token=settings.aws_session_token,
    region_name=settings.aws_region,
    )
    try:
        print("Opening:", repr(doc.minio_key))
        resp = client.get_object(
            Bucket=settings.s3_bucket_corpus,
            Key=doc.minio_key,
        )
    except ClientError:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="ไม่สามารถดึงไฟล์เอกสารต้นฉบับได้",
    )
    

    def iterfile():
        body = resp["Body"]
        try:
            while True:
                chunk = body.read(64 * 1024)
                if not chunk:
                    break
                yield chunk
        except Exception as e:
            print("STREAM ERROR:", repr(e))
            raise
        finally:
            body.close()

    # HTTP headers are latin-1; Thai filenames (most of the corpus) must go in
    # the RFC 5987 filename* parameter, with a plain-ASCII fallback filename.
    encoded = quote(doc.filename, safe="")
    disposition = f"inline; filename=\"document.pdf\"; filename*=UTF-8''{encoded}"
    return StreamingResponse(
        iterfile(),
        media_type="application/pdf",
        headers={"Content-Disposition": disposition},
    )
