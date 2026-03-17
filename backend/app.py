import logging

from flask import Flask, jsonify, render_template, request

from chatbot.routes import chatbot_blueprint
from config import CHROMA_DB_PATH, FLASK_DEBUG, FLASK_HOST, FLASK_PORT, FRONTEND_DIR
from recommender.service import explain_movie, health_payload, search_movies, similar_movies


logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
logger = logging.getLogger(__name__)

app = Flask(
    __name__,
    template_folder=str(FRONTEND_DIR / "templates"),
    static_folder=str(FRONTEND_DIR / "static"),
    static_url_path="/static",
)
app.register_blueprint(chatbot_blueprint)


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/health")
def health():
    payload = health_payload()
    payload["db_path"] = CHROMA_DB_PATH
    return jsonify(payload)


@app.post("/api/search")
def api_search():
    try:
        payload = request.get_json(silent=True) or {}
        return jsonify(search_movies(payload))
    except Exception as exc:
        logger.exception("Error in /api/search: %s", exc)
        return jsonify({"error": "An unexpected error occurred while searching movies."}), 500


@app.post("/api/similar")
def api_similar():
    try:
        payload = request.get_json(silent=True) or {}
        return jsonify(similar_movies(payload))
    except LookupError as exc:
        return jsonify({"error": str(exc)}), 404
    except Exception as exc:
        logger.exception("Error in /api/similar: %s", exc)
        return jsonify({"error": "An unexpected error occurred while finding similar movies."}), 500


@app.post("/api/explain")
def api_explain():
    try:
        payload = request.get_json(silent=True) or {}
        return jsonify(explain_movie(payload))
    except LookupError as exc:
        return jsonify({"error": str(exc)}), 404
    except Exception as exc:
        logger.exception("Error in /api/explain: %s", exc)
        return jsonify({"error": "An unexpected error occurred while explaining the recommendation."}), 500



def main():
    payload = health_payload()
    logger.info("Starting movie recommendation app. collections=%s port=%s", payload["collections"], FLASK_PORT)
    app.run(host=FLASK_HOST, port=FLASK_PORT, debug=FLASK_DEBUG)


if __name__ == "__main__":
    main()
