# Developer Explanation

## How recommendation works

1. The importer converts each movie row into a single semantic document containing title, description, genre, cast, and keywords.
2. `embedding_utils.py` turns that text into vectors using OpenAI `text-embedding-3-small` when `OPENAI_API_KEY` exists, or `all-MiniLM-L6-v2` otherwise.
3. Those vectors are stored in Chroma under `movie_collection`.
4. Search embeds the incoming query, runs nearest-neighbor lookup in Chroma, then applies genre, rating, and year filters server-side.
5. Results are returned with a heuristic `match_score`, metadata, and a short recommendation explanation.

## How to extend it

- Add more metadata fields into the embedded document, for example writers, languages, mood tags, runtime, or awards.
- Expand the explanation heuristic in `backend/utils.py`, or swap `/api/explain` to call a stronger model later.
- Add more rows to `backend/movies.csv`, then run `python backend/rebuild_index.py`.
- If you want stronger cast/person matching, include actor aliases or extra keyword columns before reindexing.

## Switching embedding models

- Change the environment configuration in `backend/config.py` or set `OPENAI_API_KEY`.
- Rebuild the collection after any model change:

```bash
python backend/rebuild_index.py
```

You must rebuild because embedding dimensions can differ across models, and Chroma collections expect a fixed dimension.

## Troubleshooting

- `Collection Dimensionality Mismatch`: delete and rebuild the index after switching embedding models.
- `OpenAI call failed`: verify `OPENAI_API_KEY`, then let the code fall back to sentence-transformers if available.
- `SentenceTransformer model download failed`: the first local run may need network access to download `all-MiniLM-L6-v2`.
- `Chroma errors on query/get`: make sure the collection exists and `python backend/import_movies.py` or `python backend/rebuild_index.py` has completed successfully.

## Local commands

```bash
python -m venv venv
pip install -r requirements.txt
python backend/import_movies.py
python backend/app.py
pytest
```

## Example queries

- `space survival movie`
- `quiet romance with letters`
- `cyberpunk revenge`
- `mystery signal under the ocean`

## UI note

The interface intentionally borrows the cinematic browsing pattern of major streaming apps: hero background, horizontal content rows, hover previews, and detail modals. It avoids trademarked names, logos, and copyrighted branded imagery. Replace the placeholder background files with your own licensed images for a stronger result.
