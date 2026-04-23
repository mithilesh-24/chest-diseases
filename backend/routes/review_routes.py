from flask import Blueprint, request, jsonify
from datetime import datetime

review_bp = Blueprint("review", __name__)


def get_db():
    from app import db
    return db


@review_bp.route("/review", methods=["POST"])
def submit_review():
    from utils.jwt_utils import get_optional_user

    data = request.get_json()
    if not data:
        return jsonify({"error": "Request body is required"}), 400

    rating = data.get("rating")
    feedback = data.get("feedback", "").strip()
    prediction_accurate = data.get("prediction_accurate")

    if rating is None or not (1 <= int(rating) <= 5):
        return jsonify({"error": "Rating must be between 1 and 5"}), 400

    user_id = get_optional_user()

    db = get_db()
    review_doc = {
        "user_id": user_id,
        "rating": int(rating),
        "feedback": feedback,
        "prediction_accurate": prediction_accurate,
        "ip_address": request.remote_addr,
        "created_at": datetime.utcnow(),
    }
    db.reviews.insert_one(review_doc)

    return jsonify({"message": "Thank you for your feedback!"}), 201
