"""
app.py
---------------------------------------------------------
SmartBank FAQ Chatbot

Flask Backend

Author:
Atimad BEL CAID
"""

from flask import Flask, render_template, request, jsonify
import traceback

from chatbot import BankFAQChatbot

from config import (
    HOST,
    PORT,
    DEBUG,
    FAQ_FILE,
    APP_NAME,
    VERSION
)

# =====================================================
# Flask Application
# =====================================================

app = Flask(__name__)

# =====================================================
# Load Chatbot
# =====================================================

chatbot = BankFAQChatbot(
    faq_file=FAQ_FILE
)

# =====================================================
# Home
# =====================================================

@app.route("/")
def home():
    """
    Display chatbot interface.
    """
    return render_template("index.html")


# =====================================================
# Chat API
# =====================================================

@app.route("/ask", methods=["POST"])
def ask():
    """
    Receive a question and return chatbot response.
    """

    try:

        data = request.get_json(silent=True)

        if data is None:
            return jsonify({
                "answer": "Invalid JSON request.",
                "source": "system",
                "similarity": 0.0,
                "category": "",
                "matched_question": "",
                "related_questions": []
            }), 400

        question = data.get("question", "")

        if not isinstance(question, str):
            return jsonify({
                "answer": "Question must be a string.",
                "source": "system",
                "similarity": 0.0,
                "category": "",
                "matched_question": "",
                "related_questions": []
            }), 400

        question = question.strip()

        if question == "":
            return jsonify({
                "answer": "Please enter a question.",
                "source": "system",
                "similarity": 0.0,
                "category": "",
                "matched_question": "",
                "related_questions": []
            })

        result = chatbot.get_response(question)

        return jsonify(result)

    except Exception:

        print("\n" + "=" * 70)
        print("ERROR IN /ask")
        print("=" * 70)
        traceback.print_exc()
        print("=" * 70)

        return jsonify({
            "answer": "An internal server error occurred.",
            "source": "system",
            "similarity": 0.0,
            "category": "",
            "matched_question": "",
            "related_questions": []
        }), 500


# =====================================================
# Reload FAQ
# =====================================================

@app.route("/reload", methods=["POST"])
def reload_faq():
    """
    Reload FAQ and embeddings.
    """

    try:

        chatbot.reload()

        return jsonify({
            "status": "success",
            "message": "FAQ reloaded successfully."
        })

    except Exception:

        traceback.print_exc()

        return jsonify({
            "status": "error",
            "message": "Unable to reload FAQ."
        }), 500


# =====================================================
# Health Check
# =====================================================

@app.route("/health")
def health():
    """
    Health endpoint.
    """

    dimension = 0

    if chatbot.embedding_engine.embeddings is not None:
        dimension = chatbot.embedding_engine.embeddings.shape[1]

    return jsonify({
        "application": APP_NAME,
        "version": VERSION,
        "status": "running",
        "faq_count": len(chatbot),
        "embedding_model": chatbot.embedding_engine.model_name,
        "embedding_dimension": dimension
    })


# =====================================================
# Statistics
# =====================================================

@app.route("/stats")
def stats():
    """
    Chatbot statistics.
    """

    return jsonify({
        "faq_count": len(chatbot),
        "history_size": len(chatbot.history),
        "threshold": chatbot.similarity_threshold,
        "embedding_model": chatbot.embedding_engine.model_name
    })


# =====================================================
# Error Handlers
# =====================================================

@app.errorhandler(404)
def not_found(error):

    return jsonify({
        "error": "Page not found."
    }), 404


@app.errorhandler(500)
def internal_error(error):

    return jsonify({
        "error": "Internal server error."
    }), 500


# =====================================================
# Run Flask
# =====================================================

if __name__ == "__main__":

    print("=" * 70)
    print(APP_NAME)
    print(f"Version : {VERSION}")
    print(f"FAQ loaded : {len(chatbot)}")
    print(f"Server : http://{HOST}:{PORT}")
    print("=" * 70)

    app.run(
        host=HOST,
        port=PORT,
        debug=DEBUG
    )