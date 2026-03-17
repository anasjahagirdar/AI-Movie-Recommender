import argparse
import logging
import socket

from config import CHROMA_DB_PATH, DEFAULT_BATCH_SIZE, DEFAULT_DATASET, FLASK_HOST, FLASK_PORT
from recommender.collection_manager import collection_name_for_dataset, dataset_csv_path, get_client, normalize_dataset, clear_collection_cache
from recommender.service import import_dataset


logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
logger = logging.getLogger(__name__)


def is_port_open(host: str, port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(0.5)
        return sock.connect_ex((host, port)) == 0


def rebuild_index(dataset: str, csv_path: str, chroma_path: str, batch_size: int) -> int:
    if is_port_open(FLASK_HOST, FLASK_PORT):
        logger.warning(
            "Flask app appears reachable on %s:%s. Rebuild can proceed, but stop the server first if you want to avoid stale reads.",
            FLASK_HOST,
            FLASK_PORT,
        )

    normalized = normalize_dataset(dataset)
    collection_name = collection_name_for_dataset(normalized)
    client = get_client(chroma_path)
    try:
        client.delete_collection(collection_name)
        logger.info("Deleted existing collection '%s'.", collection_name)
    except Exception:
        logger.info("Collection '%s' did not exist yet. Creating from scratch.", collection_name)
    clear_collection_cache()
    return import_dataset(dataset=normalized, csv_path=csv_path, chroma_path=chroma_path, batch_size=batch_size)



def main() -> int:
    parser = argparse.ArgumentParser(description="Delete and rebuild a movie Chroma index.")
    parser.add_argument("--dataset", choices=["hollywood", "bollywood"], default=DEFAULT_DATASET, help="Dataset to rebuild.")
    parser.add_argument("--csv-path", default=None, help="Optional CSV path override.")
    parser.add_argument("--chroma-path", default=CHROMA_DB_PATH, help="Persistent Chroma DB path.")
    parser.add_argument("--batch-size", type=int, default=DEFAULT_BATCH_SIZE, help="Batch size for upserts.")
    args = parser.parse_args()

    dataset = normalize_dataset(args.dataset)
    csv_path = args.csv_path or str(dataset_csv_path(dataset))
    return rebuild_index(dataset=dataset, csv_path=csv_path, chroma_path=args.chroma_path, batch_size=args.batch_size)


if __name__ == "__main__":
    main()
