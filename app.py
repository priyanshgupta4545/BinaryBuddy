import os
import uuid
from typing import Any, Dict

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request, session

from products_service import binary_search_products, fetch_dummyjson_products
from tutor_engine import (
    CONCEPT_CARD,
    PRACTICE_PROBLEM,
    create_initial_state,
    process_learner_turn,
    trigger_show_solution,
)

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "dev-secret-change-in-production")

RUN_STORE: Dict[str, Dict[str, Any]] = {}


def _get_or_create_state() -> Dict[str, Any]:
    run_id = session.get("run_id")
    if not run_id or run_id not in RUN_STORE:
        run_id = str(uuid.uuid4())
        session["run_id"] = run_id
        RUN_STORE[run_id] = create_initial_state()
    return RUN_STORE[run_id]


@app.route("/")
def index():
    return render_template(
        "index.html",
        concept=CONCEPT_CARD,
        problem=PRACTICE_PROBLEM,
    )


@app.route("/health")
def health():
    return jsonify({"status": "ok"}), 200


@app.route("/api/state", methods=["GET"])
def get_state():
    state = _get_or_create_state()
    return jsonify(state), 200


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    message = data.get("message", "")
    if not isinstance(message, str):
        message = str(message)

    state = _get_or_create_state()
    updated_state = process_learner_turn(state, message)
    return jsonify(updated_state), 200


@app.route("/api/show-solution", methods=["POST"])
def show_solution():
    state = _get_or_create_state()
    updated_state = trigger_show_solution(state)
    return jsonify(updated_state), 200


@app.route("/api/reset", methods=["POST"])
def reset_run():
    run_id = session.get("run_id") or str(uuid.uuid4())
    session["run_id"] = run_id
    RUN_STORE[run_id] = create_initial_state()
    return jsonify(RUN_STORE[run_id]), 200


@app.route("/api/products", methods=["GET"])
def get_products():
    try:
        limit = int(request.args.get("limit", 20))
    except ValueError:
        limit = 20
    limit = max(1, min(limit, 50))

    try:
        products = fetch_dummyjson_products(limit=limit)
        return jsonify({"products": products, "count": len(products)}), 200
    except RuntimeError as exc:
        return jsonify({"error": str(exc)}), 502


@app.route("/api/products/search", methods=["POST"])
def search_products():
    data = request.get_json(silent=True) or {}
    query = str(data.get("query", ""))
    search_by = str(data.get("search_by", "id")).lower()
    products = data.get("products")

    if not isinstance(products, list) or len(products) == 0:
        try:
            products = fetch_dummyjson_products(limit=20)
        except RuntimeError as exc:
            return jsonify({"error": str(exc)}), 502

    try:
        result = binary_search_products(products, query=query, search_by=search_by)
        return jsonify(result), 200
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


if __name__ == "__main__":
    port = int(os.getenv("PORT", 5001))
    debug = os.getenv("FLASK_DEBUG", "false").lower() == "true"
    app.run(host="0.0.0.0", port=port, debug=debug)
