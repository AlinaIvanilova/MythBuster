# Спочатку завантажуємо змінні середовища
from dotenv import load_dotenv
load_dotenv()

# Потім імпортуємо все інше
import os
import traceback
from flask import Flask, render_template, request, jsonify, session
from rag import search_similar_chunks
from llm import generate_answer

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "fallback-secret")

MAX_QUERY_LENGTH = 1000

@app.route("/")
def index():
    if "history" not in session:
        session["history"] = []
    return render_template("index.html", history=session["history"])

@app.route("/ask", methods=["POST"])
def ask():
    user_query = request.form.get("query", "").strip()
    if not user_query:
        return jsonify({"error": "Введіть запитання."}), 400
    if len(user_query) > MAX_QUERY_LENGTH:
        return jsonify({"error": "Запит занадто довгий. Скоротіть, будь ласка."}), 400

    try:
        chunks = search_similar_chunks(user_query, top_k=3)
        print(f"[LOG] Знайдено чанків: {len(chunks)}")
        answer = generate_answer(user_query, chunks)
    except Exception as e:
        print("=" * 50)
        print("ПОМИЛКА при обробці запиту:")
        traceback.print_exc()
        print("=" * 50)
        return jsonify({"error": "Щось пішло не так. Спробуйте за хвилину."}), 500

    history = session.get("history", [])
    history.append({"role": "user", "text": user_query})
    history.append({"role": "bot", "text": answer})
    session["history"] = history
    session.modified = True

    return jsonify({"answer": answer, "history": history})

@app.route("/clear")
def clear():
    session.pop("history", None)
    return jsonify({"status": "cleared"})

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)