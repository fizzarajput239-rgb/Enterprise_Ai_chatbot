"""Enterprise AI Customer Support Chatbot - Flask backend (Groq LLM)."""
import os

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request

load_dotenv()

app = Flask(__name__)

SYSTEM_PROMPT = (
    "You are an enterprise customer support assistant. Help users politely and "
    "provide accurate information. Keep answers clear, concise and professional. "
    "If you do not know something or need account-specific details you cannot "
    "access, say so honestly and offer to escalate the issue to a human support "
    "agent. Never invent order numbers, policies, prices or personal data. "
    "Reply in plain text only: no markdown, no tables and no asterisks."
)

# Models are tried in order; if one is unavailable (404/decommissioned) the next is used.
FALLBACK_MODELS = ["openai/gpt-oss-20b", "llama-3.1-8b-instant", "llama-3.3-70b-versatile", "openai/gpt-oss-120b"]


def candidate_models():
    first = os.getenv("GROQ_MODEL", "").strip()
    models = ([first] if first else []) + FALLBACK_MODELS
    return list(dict.fromkeys(models))
MAX_MESSAGE_LEN = 2000
MAX_HISTORY = 20


def get_client():
    """Return a Groq client, or None if the API key is missing."""
    key = os.getenv("GROQ_API_KEY", "").strip()
    if not key or key == "your_groq_api_key_here":
        return None
    from groq import Groq
    return Groq(api_key=key)


def clean_history(raw):
    """Keep only valid user/assistant messages (last MAX_HISTORY)."""
    cleaned = []
    if isinstance(raw, list):
        for m in raw[-MAX_HISTORY:]:
            if (
                isinstance(m, dict)
                and m.get("role") in ("user", "assistant")
                and isinstance(m.get("content"), str)
                and m["content"].strip()
            ):
                cleaned.append({"role": m["role"], "content": m["content"][: MAX_MESSAGE_LEN * 2]})
    return cleaned


def error(message, status):
    return jsonify({"error": message}), status


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/health")
def health():
    return jsonify({"status": "ok"})


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return error("Invalid request. Please send JSON.", 400)

    message = data.get("message")
    message = message.strip() if isinstance(message, str) else ""
    if not message:
        return error("Message cannot be empty.", 400)
    if len(message) > MAX_MESSAGE_LEN:
        return error(f"Message is too long (max {MAX_MESSAGE_LEN} characters).", 400)

    client = get_client()
    if client is None:
        return error("Server is missing GROQ_API_KEY. Add it to your .env file.", 500)

    messages = (
        [{"role": "system", "content": SYSTEM_PROMPT}]
        + clean_history(data.get("history"))
        + [{"role": "user", "content": message}]
    )

    try:
        import groq

        completion = None
        try:
            for model in candidate_models():
                try:
                    completion = client.chat.completions.create(
                        model=model, messages=messages, temperature=0.5, max_tokens=1500
                    )
                    break
                except groq.NotFoundError:
                    app.logger.warning("Model %s unavailable, trying next", model)
                    continue
        except groq.AuthenticationError:
            return error("Invalid Groq API key. Please check your configuration.", 401)
        except groq.RateLimitError:
            return error("Too many requests right now. Please try again shortly.", 429)
        except groq.APIConnectionError:
            return error("Could not reach the AI service. Check your connection.", 503)
        except groq.APIStatusError as exc:
            return error(f"AI service error ({exc.status_code}). Please try again.", 502)

        if completion is None:
            return error("No Groq model is available for this API key. Set GROQ_MODEL in .env.", 502)

        reply = (completion.choices[0].message.content or "").strip()
        if not reply:
            return error("The AI returned an empty response. Please try again.", 502)
        return jsonify({"reply": reply})
    except Exception:  # noqa: BLE001 - last-resort guard, never leak internals
        app.logger.exception("Unexpected error in /api/chat")
        return error("Something went wrong. Please try again.", 500)


if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG", "0") == "1", port=int(os.getenv("PORT", 5000)))