from flask import Blueprint, request, jsonify
import bcrypt
from bson import ObjectId
from utils.jwt_utils import generate_token, token_required
from models.user_model import create_user_doc

auth_bp = Blueprint("auth", __name__)


def get_db():
    from app import db
    return db


@auth_bp.route("/signup", methods=["POST"])
def signup():
    data = request.get_json()
    if not data:
        return jsonify({"error": "Request body is required"}), 400

    name = data.get("name", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not name or not email or not password:
        return jsonify({"error": "Name, email, and password are required"}), 400

    if len(password) < 6:
        return jsonify({"error": "Password must be at least 6 characters"}), 400

    db = get_db()
    if db.users.find_one({"email": email}):
        return jsonify({"error": "Email already registered"}), 409

    hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())
    user_doc = create_user_doc(name, email, hashed)
    result = db.users.insert_one(user_doc)
    token = generate_token(str(result.inserted_id), email)

    return jsonify({
        "message": "Account created successfully",
        "token": token,
        "user": {"name": name, "email": email},
    }), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    if not data:
        return jsonify({"error": "Request body is required"}), 400

    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not email or not password:
        return jsonify({"error": "Email and password are required"}), 400

    db = get_db()
    user = db.users.find_one({"email": email})
    if not user:
        return jsonify({"error": "Invalid email or password"}), 401

    if not bcrypt.checkpw(password.encode("utf-8"), user["password"]):
        return jsonify({"error": "Invalid email or password"}), 401

    token = generate_token(str(user["_id"]), email)

    return jsonify({
        "message": "Login successful",
        "token": token,
        "user": {"name": user["name"], "email": user["email"]},
    }), 200


@auth_bp.route("/me", methods=["GET"])
@token_required
def get_me():
    db = get_db()
    user = db.users.find_one({"_id": ObjectId(request.user_id)})
    if not user:
        return jsonify({"error": "User not found"}), 404

    predictions = list(db.predictions.find(
        {"user_id": request.user_id},
        {"_id": 0, "filename": 1, "created_at": 1}
    ).sort("created_at", -1).limit(10))

    for p in predictions:
        p["created_at"] = p["created_at"].isoformat()

    return jsonify({
        "name": user["name"],
        "email": user["email"],
        "predictions_count": user.get("predictions_count", 0),
        "recent_predictions": predictions,
    }), 200
