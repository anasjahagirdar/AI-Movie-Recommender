import logging
from typing import Dict, List, Optional, Sequence, Tuple

import pandas as pd

from config import CHROMA_DB_PATH, DEFAULT_BATCH_SIZE, DEFAULT_RESULTS
from embedding_utils import get_backend_name, get_embedding, get_embedding_single
from recommender.collection_manager import (
    collection_counts,
    collection_name_for_dataset,
    get_collection,
    normalize_dataset,
    resolve_targets,
)
from utils import build_document, build_explanation, build_movie_metadata, clean_text, make_result, matches_filters, normalize_metadata, serialize_metadata, top_keywords_from_document


logger = logging.getLogger(__name__)


def load_movies_dataframe(csv_path: str) -> pd.DataFrame:
    dataframe = pd.read_csv(csv_path).fillna("")
    if dataframe.empty:
        raise ValueError(f"No movie rows found in {csv_path}")
    return dataframe


def import_dataset(
    dataset: Optional[str] = None,
    csv_path: Optional[str] = None,
    chroma_path: str = CHROMA_DB_PATH,
    batch_size: int = DEFAULT_BATCH_SIZE,
) -> int:
    normalized_dataset, resolved_csv_path, resolved_collection_name = resolve_targets(dataset, csv_path)
    dataframe = load_movies_dataframe(str(resolved_csv_path))
    collection = get_collection(normalized_dataset, chroma_path=chroma_path)

    ids: List[str] = []
    documents: List[str] = []
    metadatas: List[Dict[str, object]] = []

    for index, row in dataframe.iterrows():
        row_dict = {column: clean_text(value) for column, value in row.to_dict().items()}
        movie_id = row_dict.get("id") or f"movie_{index}"
        metadata = build_movie_metadata(row_dict)
        ids.append(movie_id)
        documents.append(build_document(row_dict))
        metadatas.append(serialize_metadata(metadata))

    logger.info(
        "Importing %s %s movies into '%s' from %s using %s embeddings.",
        len(ids),
        normalized_dataset,
        resolved_collection_name,
        resolved_csv_path.name,
        get_backend_name(),
    )

    for start in range(0, len(ids), batch_size):
        end = min(start + batch_size, len(ids))
        batch_ids = ids[start:end]
        batch_documents = documents[start:end]
        batch_metadatas = metadatas[start:end]
        batch_embeddings = get_embedding(batch_documents)
        collection.upsert(
            ids=batch_ids,
            documents=batch_documents,
            metadatas=batch_metadatas,
            embeddings=batch_embeddings,
        )
        logger.info("Upserted %s batch %s-%s of %s.", normalized_dataset, start + 1, end, len(ids))

    return collection.count()


def _get_movie_by_id(movie_id: str, dataset: Optional[str] = None) -> Optional[Dict[str, object]]:
    collection = get_collection(dataset)
    payload = collection.get(ids=[movie_id], include=["documents", "metadatas"])
    if not payload["ids"]:
        return None
    return {
        "id": payload["ids"][0],
        "document": payload["documents"][0],
        "metadata": normalize_metadata(payload["metadatas"][0]),
    }


def _query_collection(dataset: Optional[str], query: str, n_results: int, offset: int):
    collection = get_collection(dataset)
    count = collection.count()
    if count == 0:
        return {"ids": [[]], "metadatas": [[]], "documents": [[]], "distances": [[]]}

    query_text = (query or "").strip() or "cinematic stories with strong emotion and visual spectacle"
    query_embedding = get_embedding_single(query_text)
    requested = min(max(n_results + offset + 16, 16), count)
    return collection.query(
        query_embeddings=[query_embedding],
        n_results=requested,
        include=["metadatas", "documents", "distances"],
    )


def _format_results(
    query: str,
    payload: dict,
    genres: Sequence[str],
    min_rating: float,
    year_min: int,
    year_max: int,
    offset: int,
    n_results: int,
    exclude_id: str = "",
) -> Tuple[List[Dict[str, object]], int]:
    formatted: List[Dict[str, object]] = []
    ids = payload.get("ids", [[]])[0]
    metadatas = payload.get("metadatas", [[]])[0]
    documents = payload.get("documents", [[]])[0]
    distances = payload.get("distances", [[]])[0]

    seen_ids = set()
    for movie_id, metadata, document, distance in zip(ids, metadatas, documents, distances):
        if exclude_id and movie_id == exclude_id:
            continue
        if movie_id in seen_ids:
            continue
        if not matches_filters(metadata, genres, min_rating, year_min, year_max):
            continue
        seen_ids.add(movie_id)
        formatted.append(make_result(movie_id, metadata, document, distance, query))

    return formatted[offset : offset + n_results], len(formatted)


def search_movies(payload: Dict[str, object]) -> Dict[str, object]:
    dataset = normalize_dataset(payload.get("industry"))
    query = (payload.get("query") or "").strip()
    genres = payload.get("genres") or []
    min_rating = float(payload.get("min_rating", 0.0) or 0.0)
    year_min = int(payload.get("year_min", 1900) or 1900)
    year_max = int(payload.get("year_max", 2100) or 2100)
    n_results = int(payload.get("n_results", DEFAULT_RESULTS) or DEFAULT_RESULTS)
    offset = int(payload.get("offset", 0) or 0)

    raw_results = _query_collection(dataset, query, n_results, offset)
    results, total_estimate = _format_results(
        query=query or "movies",
        payload=raw_results,
        genres=genres,
        min_rating=min_rating,
        year_min=year_min,
        year_max=year_max,
        offset=offset,
        n_results=n_results,
    )
    return {
        "results": results,
        "total_estimate": total_estimate,
        "industry": dataset,
        "collection_name": collection_name_for_dataset(dataset),
    }


def similar_movies(payload: Dict[str, object]) -> Dict[str, object]:
    dataset = normalize_dataset(payload.get("industry"))
    movie_id = payload.get("id", "")
    n_results = int(payload.get("n_results", 4) or 4)

    movie = _get_movie_by_id(movie_id, dataset)
    if not movie:
        raise LookupError("Movie not found.")

    collection = get_collection(dataset)
    embedding = get_embedding_single(movie["document"])
    raw_results = collection.query(
        query_embeddings=[embedding],
        n_results=min(max(collection.count(), 1), n_results + 8),
        include=["metadatas", "documents", "distances"],
    )
    results, total_estimate = _format_results(
        query=movie["metadata"]["title"],
        payload=raw_results,
        genres=[],
        min_rating=0.0,
        year_min=1900,
        year_max=2100,
        offset=0,
        n_results=n_results,
        exclude_id=movie_id,
    )
    return {
        "results": results,
        "total_estimate": total_estimate,
        "industry": dataset,
        "collection_name": collection_name_for_dataset(dataset),
    }


def explain_movie(payload: Dict[str, object]) -> Dict[str, object]:
    dataset = normalize_dataset(payload.get("industry"))
    movie_id = payload.get("id", "")
    query = payload.get("query", "")
    movie = _get_movie_by_id(movie_id, dataset)
    if not movie:
        raise LookupError("Movie not found.")
    return {
        "id": movie_id,
        "industry": dataset,
        "collection_name": collection_name_for_dataset(dataset),
        "explanation": build_explanation(query, movie["metadata"], movie["document"]),
        "keywords": top_keywords_from_document(movie["document"]),
    }


def health_payload() -> Dict[str, object]:
    return {
        "status": "ok",
        "embedding_backend": get_backend_name(),
        "collections": {
            dataset: {
                "name": collection_name_for_dataset(dataset),
                "count": count,
            }
            for dataset, count in collection_counts().items()
        },
    }
