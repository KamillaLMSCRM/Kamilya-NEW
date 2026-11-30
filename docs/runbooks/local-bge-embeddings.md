# Local BGE-M3 embeddings

The backend appends `local-bge-m3` after Voyage and Cohere when `BGE_EMBEDDINGS_BASE_URL` is set. The local endpoint serves the OpenAI-compatible embeddings contract. Keep this endpoint private on the existing environment's Docker network. The API and workers keep their own process and resource limits. The synthetic production tenant receives only private embedding routes.

Use the Xenova BGE-M3 ONNX export at revision `4de13258303883538bd53b696b452bf8099f0858`. Keep the ONNX model and tokenizer in a read-only model mount. Mount the independently staged CPU Python dependencies read-only. The service runs `scripts/ops/bge_embedding_server.py` with the verified application image's FastAPI and Uvicorn runtime, with no tenant database credentials, public ports, or request-body logging. Prepare and verify weight SHA-256 values before starting inference.

| Asset | SHA-256 |
| --- | --- |
| `onnx/sentence_transformers_int8.onnx`, mounted as `model.onnx` | `e5b42096865cef734247dd8c7a44e35d305b70ba0c3736758065e1cad50f6453` |
| `tokenizer.json` | `6710678b12670bc442b99edc952c4d996ae309a7020c1fa0096dd245c2faf790` |

The verified CPU runtime uses ONNX Runtime 1.23.2, tokenizers 0.22.1 and NumPy 2.2.6. Use one process, two inference threads, and a memory cap. The service rejects overlong inputs instead of cutting off the source, and returns 503 while its one inference slot is occupied. The backend makes zero retries against this local endpoint in a single request. Indexing can continue from the saved text checkpoint if vectors are unavailable.

For release, verify `GET /health` and a synthetic embedding request through the intended network from the document worker. Check 1024 native dimensions, exact local provenance, restart recovery, and the Voyage → Cohere → BGE order. Existing vectors keep their original provenance. Removing `BGE_EMBEDDINGS_BASE_URL` from the next API and worker startup restores the managed-only chain without a database rewrite. Stop the sidecar after confirming the route is removed or when an incident requires immediate fallback to text.
