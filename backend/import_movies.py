import argparse
import logging
from pathlib import Path
from typing import Optional

from config import CHROMA_DB_PATH, DEFAULT_BATCH_SIZE, DEFAULT_DATASET
from embedding_utils import get_embedding
from recommender.collection_manager import get_client
from recommender.service import import_dataset, load_movies_dataframe
from utils import build_document, build_movie_metadata, clean_text, serialize_metadata


logger = logging.getLogger(__name__)


def _import_to_custom_collection(
    csv_path: str,
    chroma_path: str,
    collection_name: str,
    batch_size: int,
) -> int:
    dataframe = load_movies_dataframe(csv_path)
    client = get_client(chroma_path)
    collection = client.get_or_create_collection(name=collection_name, metadata={"hnsw:space": "cosine"})

    ids = []
    documents = []
    metadatas = []

    for index, row in dataframe.iterrows():
        row_dict = {column: clean_text(value) for column, value in row.to_dict().items()}
        movie_id = row_dict.get("id") or f"movie_{index}"
        ids.append(movie_id)
        documents.append(build_document(row_dict))
        metadatas.append(serialize_metadata(build_movie_metadata(row_dict)))

    logger.info("Importing %s rows into custom collection '%s'.", len(ids), collection_name)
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
    return collection.count()


def import_movies(
    csv_path: Optional[str] = None,
    chroma_path: str = CHROMA_DB_PATH,
    collection_name: Optional[str] = None,
    batch_size: int = DEFAULT_BATCH_SIZE,
    dataset: str = DEFAULT_DATASET,
) -> int:
    if collection_name:
        if not csv_path:
            raise ValueError("csv_path is required when importing into a custom collection_name.")
        return _import_to_custom_collection(
            csv_path=csv_path,
            chroma_path=chroma_path,
            collection_name=collection_name,
            batch_size=batch_size,
        )

    return import_dataset(
        dataset=dataset,
        csv_path=csv_path,
        chroma_path=chroma_path,
        batch_size=batch_size,
    )



def main(args: Optional[list] = None) -> int:
    parser = argparse.ArgumentParser(description="Import or update movie records in Chroma.")
    parser.add_argument("--dataset", choices=["hollywood", "bollywood"], default=DEFAULT_DATASET, help="Dataset to import.")
    parser.add_argument("--csv-path", default=None, help="Optional CSV path override.")
    parser.add_argument("--chroma-path", default=CHROMA_DB_PATH, help="Persistent Chroma DB path.")
    parser.add_argument("--batch-size", type=int, default=DEFAULT_BATCH_SIZE, help="Batch size for upserts.")
    parsed = parser.parse_args(args=args)

    csv_path = str(Path(parsed.csv_path)) if parsed.csv_path else None
    return import_movies(
        csv_path=csv_path,
        chroma_path=parsed.chroma_path,
        batch_size=parsed.batch_size,
        dataset=parsed.dataset,
    )


if __name__ == "__main__":
    main()
