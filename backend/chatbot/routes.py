from flask import Blueprint, jsonify, request

from chatbot.chatbot_service import GokuChatbotService


chatbot_blueprint = Blueprint("chatbot", __name__)
chatbot_service = GokuChatbotService()


@chatbot_blueprint.post("/api/chat")
def chat():
    payload = request.get_json(silent=True) or {}
    message = (payload.get("message") or "").strip()
    dataset = payload.get("industry", "hollywood")
    if not message:
        return jsonify({"error": "Message is required."}), 400
    return jsonify(chatbot_service.chat(message, dataset=dataset))
