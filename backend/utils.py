import math
import re
from typing import Dict, List, Sequence


TOKEN_RE = re.compile(r"[a-zA-Z0-9']+")
STOP_WORDS = {
    "a",
    "an",
    "and",
    "are",
    "at",
    "for",
    "from",
    "in",
    "into",
    "of",
    "on",
    "or",
    "the",
    "to",
    "with",
}


def clean_text(value) -> str:
    if value is None:
        return ""
    if isinstance(value, float) and math.isnan(value):
        return ""
    return str(value).strip()


def split_multi_value(value: str) -> List[str]:
    text = clean_text(value)
    if not text:
        return []
    parts = re.split(r"\s*[|,;/]\s*", text)
    return [part.strip() for part in parts if part.strip()]


def build_document(row: Dict[str, str]) -> str:
    return "\n".join(
        [
            f"Title: {clean_text(row.get('title', ''))}",
            f"Description: {clean_text(row.get('description', ''))}",
            f"Genre: {clean_text(row.get('genre', ''))}",
            f"Cast: {clean_text(row.get('cast', ''))}",
            f"Keywords: {clean_text(row.get('keywords', ''))}",
        ]
    )


def build_movie_metadata(row: Dict[str, str]) -> Dict[str, object]:
    genre_list = split_multi_value(row.get("genre", ""))
    cast_list = split_multi_value(row.get("cast", ""))
    rating_text = clean_text(row.get("rating", "0")) or "0"
    year_text = clean_text(row.get("year", "0")) or "0"

    return {
        "title": clean_text(row.get("title", "")),
        "description": clean_text(row.get("description", "")),
        "year": int(float(year_text)) if year_text else 0,
        "genre": genre_list,
        "director": clean_text(row.get("director", "")),
        "cast": cast_list,
        "rating": float(rating_text) if rating_text else 0.0,
        "poster_url": clean_text(row.get("poster_url", "")),
        "keywords": split_multi_value(row.get("keywords", "")),
    }


def serialize_metadata(metadata: Dict[str, object]) -> Dict[str, object]:
    return {
        "title": metadata.get("title", ""),
        "description": metadata.get("description", ""),
        "year": int(metadata.get("year", 0) or 0),
        "genre": "|".join(metadata.get("genre", [])),
        "director": metadata.get("director", ""),
        "cast": "|".join(metadata.get("cast", [])),
        "rating": float(metadata.get("rating", 0.0) or 0.0),
        "poster_url": metadata.get("poster_url", ""),
        "keywords": "|".join(metadata.get("keywords", [])),
    }


def normalize_metadata(metadata: Dict[str, object]) -> Dict[str, object]:
    if not metadata:
        return {
            "title": "",
            "description": "",
            "year": 0,
            "genre": [],
            "director": "",
            "cast": [],
            "rating": 0.0,
            "poster_url": "",
            "keywords": [],
        }
    return {
        "title": clean_text(metadata.get("title", "")),
        "description": clean_text(metadata.get("description", "")),
        "year": int(float(metadata.get("year", 0) or 0)),
        "genre": split_multi_value(metadata.get("genre", "")),
        "director": clean_text(metadata.get("director", "")),
        "cast": split_multi_value(metadata.get("cast", "")),
        "rating": float(metadata.get("rating", 0.0) or 0.0),
        "poster_url": clean_text(metadata.get("poster_url", "")),
        "keywords": split_multi_value(metadata.get("keywords", "")),
    }


def tokenize(text: str) -> List[str]:
    return [token.lower() for token in TOKEN_RE.findall(clean_text(text)) if token.lower() not in STOP_WORDS]


def matches_filters(metadata: Dict[str, object], genres: Sequence[str], min_rating: float, year_min: int, year_max: int) -> bool:
    normalized = normalize_metadata(metadata)
    movie_genres = {item.lower() for item in normalized["genre"]}
    requested_genres = {item.lower() for item in genres or []}

    if requested_genres and movie_genres.isdisjoint(requested_genres):
        return False
    if float(normalized["rating"]) < float(min_rating):
        return False
    year = int(normalized["year"])
    if year < int(year_min) or year > int(year_max):
        return False
    return True


def build_explanation(query: str, metadata: Dict[str, object], document: str) -> str:
    normalized = normalize_metadata(metadata)
    query_tokens = tokenize(query)
    doc_tokens = tokenize(document)
    overlap = []

    for token in query_tokens:
        if token in doc_tokens or token in {genre.lower() for genre in normalized["genre"]}:
            overlap.append(token)

    if overlap:
        top_overlap = list(dict.fromkeys(overlap))[:3]
        joined = ", ".join(top_overlap)
        return f"Recommended because it matches your keywords: {joined}."

    if normalized["keywords"]:
        return f"Recommended because it shares themes like {normalized['keywords'][0]} and {normalized['keywords'][1] if len(normalized['keywords']) > 1 else normalized['keywords'][0]}."
    if normalized["genre"]:
        return f"Recommended because it shares the {normalized['genre'][0]} vibe from your search."
    if normalized["cast"]:
        return f"Recommended because it features {normalized['cast'][0]} and similar story cues."
    return "Recommended because its plot and themes are close to your search."


def make_result(movie_id: str, metadata: Dict[str, object], document: str, distance: float, query: str) -> Dict[str, object]:
    normalized = normalize_metadata(metadata)
    return {
        "id": movie_id,
        "metadata": normalized,
        "document": document,
        "distance": float(distance),
        "match_score": round((1 - float(distance)) * 100, 1),
        "explanation": build_explanation(query, normalized, document),
    }


def top_keywords_from_document(document: str, limit: int = 5) -> List[str]:
    counts = {}
    for token in tokenize(document):
        counts[token] = counts.get(token, 0) + 1
    ordered = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return [token for token, _count in ordered[:limit]]
