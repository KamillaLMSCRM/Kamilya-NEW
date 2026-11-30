"""Private CPU embedding service for the pinned BGE-M3 ONNX export."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal

import numpy as np
import onnxruntime as ort
from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field, StrictStr, ValidationError
from starlette.concurrency import run_in_threadpool
from tokenizers import Tokenizer

MODEL = "bge-m3"
MODEL_PATH = Path("/model")
DIMENSIONS = 1024
MAX_TOKENS = 1024
MAX_INPUT_BYTES = 4096
MAX_ITEMS = 8
MAX_BODY_BYTES = MAX_INPUT_BYTES * MAX_ITEMS * 6 + 1024


class EmbeddingRequest(BaseModel):
    model: Literal["bge-m3"]
    input: list[StrictStr] = Field(min_length=1, max_length=MAX_ITEMS)


class BGEEncoder:
    def __init__(self, directory: Path):
        self.tokenizer = Tokenizer.from_file(str(directory / "tokenizer.json"))
        self.tokenizer.no_truncation()
        self.tokenizer.enable_padding(pad_id=self.tokenizer.token_to_id("<pad>"), pad_token="<pad>")
        options = ort.SessionOptions()
        options.intra_op_num_threads = 2
        options.inter_op_num_threads = 1
        options.execution_mode = ort.ExecutionMode.ORT_SEQUENTIAL
        self.session = ort.InferenceSession(
            str(directory / "model.onnx"), options, providers=["CPUExecutionProvider"]
        )
        self.input_names = {item.name for item in self.session.get_inputs()}
        output_names = {item.name for item in self.session.get_outputs()}
        self.output_name = "sentence_embedding" if "sentence_embedding" in output_names else "last_hidden_state"
        if self.output_name not in output_names:
            raise RuntimeError("bge_output_unavailable")

    def encode(self, texts: list[str]) -> list[list[float]]:
        batch = self.tokenizer.encode_batch(texts)
        if len(batch[0].ids) > MAX_TOKENS:
            raise HTTPException(422, "embedding_input_exceeds_token_limit")
        payload = {
            "input_ids": np.asarray([item.ids for item in batch], dtype=np.int64),
            "attention_mask": np.asarray([item.attention_mask for item in batch], dtype=np.int64),
            "token_type_ids": np.asarray([item.type_ids for item in batch], dtype=np.int64),
        }
        output = self.session.run([self.output_name], {key: payload[key] for key in self.input_names})[0]
        pooled = output[:, 0] if output.ndim == 3 else output
        if pooled.shape != (len(texts), DIMENSIONS) or not np.isfinite(pooled).all():
            raise RuntimeError("bge_invalid_embedding")
        norms = np.linalg.norm(pooled, axis=1, keepdims=True)
        if np.any(norms <= 0):
            raise RuntimeError("bge_zero_embedding")
        return (pooled / norms).tolist()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    encoder = BGEEncoder(MODEL_PATH)
    encoder.encode(["Проверка готовности", "Қолжетімділікті тексеру"])
    app.state.encoder = encoder
    app.state.inference = asyncio.Lock()
    yield


app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)


@app.get("/health")
def health() -> dict[str, str | int]:
    return {"status": "ok", "model": MODEL, "dimensions": DIMENSIONS}


@app.post("/v1/embeddings")
async def embeddings(request: Request) -> dict:
    content = bytearray()
    async for block in request.stream():
        if len(content) + len(block) > MAX_BODY_BYTES:
            raise HTTPException(413, "embedding_request_too_large")
        content.extend(block)
    try:
        payload = EmbeddingRequest.model_validate_json(content)
    except ValidationError as exc:
        raise HTTPException(422, "invalid_embedding_request") from exc
    if any(not value.strip() or len(value.encode("utf-8")) > MAX_INPUT_BYTES for value in payload.input):
        raise HTTPException(422, "invalid_embedding_input")
    lock = request.app.state.inference
    if lock.locked():
        raise HTTPException(503, "embedding_service_busy")
    async with lock:
        vectors = await run_in_threadpool(request.app.state.encoder.encode, payload.input)
    return {
        "model": MODEL,
        "data": [{"index": i, "embedding": vector} for i, vector in enumerate(vectors)],
    }
