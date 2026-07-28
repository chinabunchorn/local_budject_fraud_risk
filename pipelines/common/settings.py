"""Pipeline settings — env-only, per the secrets rule in CLAUDE.md.

Defaults target the docker-compose stack as seen FROM THE HOST (the Prefect
worker runs on the app VM / dev machine, not inside compose), so service
hostnames like `postgres:5432` from .env are remapped to localhost ports here
unless explicitly overridden.
"""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")


def database_url() -> str:
    return os.environ.get(
        "PIPELINES_DATABASE_URL",
        "postgresql+psycopg://mission3:change-me-postgres@localhost:5432/mission3",
    )


def tei_embed_url() -> str:
    return os.environ.get("PIPELINES_TEI_EMBED_URL", "http://localhost:8081")

# AWS S3
def aws_region() -> str:
    return os.environ.get("AWS_REGION", "ap-southeast-1")


def aws_access_key_id() -> str:
    return os.environ.get("AWS_ACCESS_KEY_ID", "mock-access-key")


def aws_secret_access_key() -> str:
    return os.environ.get("AWS_SECRET_ACCESS_KEY", "mock-secret-key")


def aws_endpoint_url() -> str | None:
    endpoint = os.environ.get("AWS_ENDPOINT_URL", "")
    return endpoint or None

def aws_session_token() -> str:
    return os.environ.get("AWS_SESSION_TOKEN", "")


def corpus_bucket() -> str:
    return os.environ.get("S3_BUCKET_CORPUS", "mission3-corpus")

def vllm_base_url() -> str:
    # local end of the SSH tunnel to the LANTA compute node (ephemeral by design)
    return os.environ.get("VLLM_BASE_URL", "http://127.0.0.1:8000/v1")


def vllm_model_id() -> str:
    """Provenance recorded in risk_results.model_id and Langfuse — the real
    model, independent of whatever alias the server is started under."""
    return os.environ.get("VLLM_MODEL_ID") or os.environ.get(
        "VLLM_CHAT_MODEL", "scb10x/typhoon2.5-qwen3-30b-a3b"
    )


def vllm_served_model() -> str:
    """The OpenAI `model` field for requests — MUST equal the server's
    --served-model-name (e.g. an alias like 'typhoon-chat'), else vLLM 404s.
    Defaults to the provenance id when no alias override is set."""
    return os.environ.get("VLLM_SERVED_MODEL") or vllm_model_id()


def langfuse_config() -> dict[str, str] | None:
    """Langfuse creds for tracing, or None when unset (tracing then no-ops).

    The Prefect worker runs on the host, so the compose-internal
    `http://langfuse-web:3000` is remapped to localhost unless overridden."""
    public_key = os.environ.get("LANGFUSE_PUBLIC_KEY")
    secret_key = os.environ.get("LANGFUSE_SECRET_KEY")
    if not (public_key and secret_key):
        return None
    host = os.environ.get("LANGFUSE_HOST")
    if not host:
        configured = os.environ.get("LANGFUSE_URL", "http://localhost:3000")
        host = configured.replace("langfuse-web", "localhost")
    return {"public_key": public_key, "secret_key": secret_key, "host": host}
