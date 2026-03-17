from typing import Dict, List

from config import CHAT_CONTEXT_RESULTS
from recommender.service import search_movies


class MovieRetriever:
    def __init__(self, default_dataset: str = "hollywood") -> None:
        self.default_dataset = default_dataset

    def retrieve(self, message: str, dataset: str | None = None, limit: int = CHAT_CONTEXT_RESULTS) -> List[Dict[str, object]]:
        payload = {
            "query": message,
            "industry": dataset or self.default_dataset,
            "n_results": limit,
            "offset": 0,
            "genres": [],
            "min_rating": 0,
            "year_min": 1900,
            "year_max": 2100,
        }
        result = search_movies(payload)
        return result["results"]
