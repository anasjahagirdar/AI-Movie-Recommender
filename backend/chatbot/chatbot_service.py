import logging
from typing import Dict, List

from config import GEMINI_API_KEY, GEMINI_MODEL
from chatbot.prompt_template import build_chat_prompt
from chatbot.retriever import MovieRetriever


logger = logging.getLogger(__name__)


class GokuChatbotService:
    def __init__(self) -> None:
        self.retriever = MovieRetriever()
        self._gemini_model = None

    def _gemini_enabled(self) -> bool:
        return bool(GEMINI_API_KEY and GEMINI_API_KEY != "PASTE_YOUR_GEMINI_API_KEY_HERE")

    def _load_gemini_model(self):
        if not self._gemini_enabled():
            return None
        if self._gemini_model is None:
            import google.generativeai as genai

            genai.configure(api_key=GEMINI_API_KEY)
            self._gemini_model = genai.GenerativeModel(GEMINI_MODEL)
        return self._gemini_model

    def _context_blocks(self, retrieved_movies: List[Dict[str, object]]) -> List[str]:
        blocks = []
        for movie in retrieved_movies:
            metadata = movie.get("metadata", {})
            blocks.append(
                "\n".join(
                    [
                        f"Title: {metadata.get('title', '')}",
                        f"Year: {metadata.get('year', '')}",
                        f"Genres: {', '.join(metadata.get('genre', []))}",
                        f"Director: {metadata.get('director', '')}",
                        f"Cast: {', '.join(metadata.get('cast', []))}",
                        f"Description: {metadata.get('description', '')}",
                        f"Keywords: {', '.join(metadata.get('keywords', []))}",
                    ]
                )
            )
        return blocks

    def _fallback_reply(self, message: str, retrieved_movies: List[Dict[str, object]]) -> str:
        if not retrieved_movies:
            return "I do not know from the current movie dataset. Please try another movie, genre, or theme."

        titles = [movie["metadata"].get("title", "") for movie in retrieved_movies if movie.get("metadata")]
        first = retrieved_movies[0]["metadata"]
        question = message.lower()

        if "director" in question:
            return f"A good place to start is {first.get('title', 'that movie')}, directed by {first.get('director', 'an unknown director')}. I can also suggest {', '.join(titles[1:4])}."
        if "top" in question or "best" in question:
            return f"From the current dataset, strong matches include {', '.join(titles[:4])}."
        if "like" in question or "similar" in question or "suggest" in question:
            return f"If that sounds good, I would suggest {', '.join(titles[:4])}."
        return f"Here is what I found from the movie dataset: {first.get('title', 'Unknown title')} ({first.get('year', '')}) is a {', '.join(first.get('genre', []))} film. Similar options include {', '.join(titles[1:4])}."

    def chat(self, message: str, dataset: str = "hollywood") -> Dict[str, object]:
        retrieved_movies = self.retriever.retrieve(message, dataset=dataset)
        context_blocks = self._context_blocks(retrieved_movies)
        titles = [movie["metadata"].get("title", "") for movie in retrieved_movies if movie.get("metadata")]

        if self._gemini_enabled():
            try:
                model = self._load_gemini_model()
                prompt = build_chat_prompt(message, context_blocks)
                response = model.generate_content(prompt)
                reply = getattr(response, "text", "").strip() or self._fallback_reply(message, retrieved_movies)
            except Exception as exc:
                logger.error("Gemini chat failed, using fallback: %s", exc)
                reply = self._fallback_reply(message, retrieved_movies)
        else:
            reply = self._fallback_reply(message, retrieved_movies)

        return {
            "reply": reply,
            "movies": retrieved_movies,
            "titles": titles,
        }
