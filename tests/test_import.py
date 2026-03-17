import os
import shutil
import sys
import uuid
from pathlib import Path

import chromadb


PROJECT_ROOT = Path(__file__).resolve().parents[1]
BACKEND_DIR = PROJECT_ROOT / "backend"
sys.path.insert(0, str(BACKEND_DIR))

os.environ["MOCK_EMBEDDINGS"] = "1"

from embedding_utils import get_backend_name, get_embedding, get_embedding_single  # noqa: E402
from import_movies import import_movies  # noqa: E402


def test_embedding_helper_returns_vectors():
    vectors = get_embedding(["space survival", "quiet romance"])
    assert len(vectors) == 2
    assert len(vectors[0]) > 0
    assert len(get_embedding_single("single movie query")) == len(vectors[0])
    assert get_backend_name() == "mock"


def test_import_movies_populates_temp_collection():
    temp_root = PROJECT_ROOT / ".test_runtime" / f"case_{uuid.uuid4().hex}"
    temp_root.mkdir(parents=True, exist_ok=True)

    try:
        sample_csv = temp_root / "sample_movies.csv"
        sample_csv.write_text(
            "\n".join(
                [
                    "id,title,description,genre,year,director,cast,rating,poster_url,keywords",
                    "m1,Orbit Fall,A tense space rescue,Sci-Fi|Drama,2024,Leena Hart,Maya Chen|Adrian Cole,8.2,https://via.placeholder.com/300x450?text=Orbit+Fall,space|rescue",
                    "m2,Heartline,A moving love story,Romance|Drama,2021,Marin Wells,Clara Boone|Evan Shaw,7.9,https://via.placeholder.com/300x450?text=Heartline,romance|letters",
                ]
            ),
            encoding="utf-8",
        )
        chroma_path = temp_root / "chroma"

        count = import_movies(csv_path=str(sample_csv), chroma_path=str(chroma_path), collection_name="test_movies", batch_size=2)

        client = chromadb.PersistentClient(path=str(chroma_path))
        collection = client.get_collection("test_movies")

        assert count >= 2
        assert collection.count() >= 2
    finally:
        shutil.rmtree(temp_root, ignore_errors=True)
