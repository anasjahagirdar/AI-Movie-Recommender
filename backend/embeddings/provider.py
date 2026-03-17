import hashlib
import logging
import math
import os
from typing import List, Optional

from config import EMBEDDING_MODEL_LOCAL, EMBEDDING_MODEL_OPENAI, OPENAI_API_KEY


logger = logging.getLogger(__name__)

_backend_name: Optional[str] = None
_openai_client = None
_sentence_transformer = None


def _mock_embedding(text: str, dimensions: int = 32) -> List[float]:
    digest = hashlib.sha256(text.encode("utf-8")).digest()
    values = []
    for index in range(dimensions):
        byte = digest[index % len(digest)]
        values.append(round((byte / 255.0) * 2 - 1, 6))
    norm = math.sqrt(sum(value * value for value in values)) or 1.0
    return [value / norm for value in values]


def _load_sentence_transformer():
    global _sentence_transformer, _backend_name
    if _sentence_transformer is None:
        from sentence_transformers import SentenceTransformer

        _sentence_transformer = SentenceTransformer(EMBEDDING_MODEL_LOCAL)
        _backend_name = "sentence-transformers"
        logger.info("Embedding backend active: sentence-transformers (%s)", EMBEDDING_MODEL_LOCAL)
    return _sentence_transformer


def _load_openai_client():
    global _openai_client, _backend_name
    if _openai_client is None and OPENAI_API_KEY:
        from openai import OpenAI

        _openai_client = OpenAI(api_key=OPENAI_API_KEY)
        _backend_name = "openai"
        logger.info("Embedding backend active: openai (%s)", EMBEDDING_MODEL_OPENAI)
    return _openai_client


def get_backend_name() -> str:
    if _backend_name:
        return _backend_name
    if os.getenv("MOCK_EMBEDDINGS"):
        return "mock"
    if OPENAI_API_KEY:
        return "openai"
    return "sentence-transformers"


def get_embedding(texts: List[str]) -> List[List[float]]:
    # OpenAI `text-embedding-3-small` and sentence-transformers `all-MiniLM-L6-v2`
    # do not share the same vector dimensionality. Rebuild the Chroma collection if
    # you switch models, or Chroma will reject inserts/queries due to dim mismatch.
    if os.getenv("MOCK_EMBEDDINGS"):
        global _backend_name
        _backend_name = "mock"
        logger.info("Embedding backend active: mock")
        return [_mock_embedding(text) for text in texts]

    if OPENAI_API_KEY:
        client = _load_openai_client()
        try:
            response = client.embeddings.create(model=EMBEDDING_MODEL_OPENAI, input=texts)
            return [item.embedding for item in response.data]
        except Exception as exc:
            logger.error("OpenAI embedding call failed: %s", exc)
            try:
                model = _load_sentence_transformer()
                logger.warning("Falling back to sentence-transformers after OpenAI failure.")
                return model.encode(texts, normalize_embeddings=True).tolist()
            except Exception:
                raise

    model = _load_sentence_transformer()
    return model.encode(texts, normalize_embeddings=True).tolist()


def get_embedding_single(text: str) -> List[float]:
    return get_embedding([text])[0]
