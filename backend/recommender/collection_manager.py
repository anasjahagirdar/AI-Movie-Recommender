import logging
from pathlib import Path
from typing import Dict, Optional, Tuple

import chromadb

from config import BOLLYWOOD_CSV_PATH, CHROMA_DB_PATH, DEFAULT_DATASET, HOLLYWOOD_CSV_PATH


logger = logging.getLogger(__name__)

DATASET_FILES = {
    "hollywood": Path(HOLLYWOOD_CSV_PATH),
    "bollywood": Path(BOLLYWOOD_CSV_PATH),
}

DATASET_COLLECTIONS = {
    "hollywood": "hollywood_movie_collection",
    "bollywood": "bollywood_movie_collection",
}

_CLIENTS: Dict[str, object] = {}
_COLLECTION_CACHE: Dict[Tuple[str, str], object] = {}


def available_datasets() -> Dict[str, Path]:
    return {name: path for name, path in DATASET_FILES.items() if path.exists()}


def normalize_dataset(dataset: Optional[str]) -> str:
    normalized = str(dataset or DEFAULT_DATASET).strip().lower()
    if normalized in available_datasets():
        return normalized
    return "hollywood"


def dataset_csv_path(dataset: Optional[str]) -> Path:
    normalized = normalize_dataset(dataset)
    return DATASET_FILES[normalized]


def collection_name_for_dataset(dataset: Optional[str]) -> str:
    normalized = normalize_dataset(dataset)
    return DATASET_COLLECTIONS[normalized]


def get_client(chroma_path: str = CHROMA_DB_PATH):
    resolved_path = str(Path(chroma_path).resolve())
    if resolved_path not in _CLIENTS:
        _CLIENTS[resolved_path] = chromadb.PersistentClient(path=resolved_path)
    return _CLIENTS[resolved_path]


def get_collection(dataset: Optional[str] = None, chroma_path: str = CHROMA_DB_PATH, create: bool = True):
    normalized = normalize_dataset(dataset)
    resolved_path = str(Path(chroma_path).resolve())
    cache_key = (resolved_path, normalized)

    if cache_key not in _COLLECTION_CACHE:
        client = get_client(resolved_path)
        collection_name = collection_name_for_dataset(normalized)
        if create:
            collection = client.get_or_create_collection(name=collection_name, metadata={"hnsw:space": "cosine"})
        else:
            collection = client.get_collection(name=collection_name)
        _COLLECTION_CACHE[cache_key] = collection
        logger.info("Collection ready: %s at %s (%s items)", collection_name, resolved_path, collection.count())
    return _COLLECTION_CACHE[cache_key]


def clear_collection_cache(chroma_path: Optional[str] = None) -> None:
    if chroma_path is None:
        _COLLECTION_CACHE.clear()
        return

    resolved_path = str(Path(chroma_path).resolve())
    stale_keys = [key for key in _COLLECTION_CACHE if key[0] == resolved_path]
    for key in stale_keys:
        _COLLECTION_CACHE.pop(key, None)


def resolve_targets(dataset: Optional[str], csv_path: Optional[str] = None) -> Tuple[str, Path, str]:
    normalized = normalize_dataset(dataset)
    resolved_csv = Path(csv_path) if csv_path else dataset_csv_path(normalized)
    resolved_collection = collection_name_for_dataset(normalized)
    return normalized, resolved_csv, resolved_collection


def collection_counts(chroma_path: str = CHROMA_DB_PATH) -> Dict[str, int]:
    counts = {}
    for dataset in available_datasets():
        try:
            counts[dataset] = get_collection(dataset, chroma_path=chroma_path).count()
        except Exception:
            counts[dataset] = 0
    return counts
