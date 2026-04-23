import os
from flask import Blueprint, request, jsonify, current_app

predict_bp = Blueprint("predict", __name__)


def get_db():
    from app import db
    return db


@predict_bp.route("/predict", methods=["POST"])
def predict():
    from utils.jwt_utils import get_optional_user
    from utils.image_utils import allowed_file, save_upload, image_to_base64, load_image_gray
    from services.segmentation import segment_image
    from services.enhancement import apply_clahe
    from services.classification import classify
    from services.gradcam_service import generate_gradcam
    from models.prediction_model import create_prediction_doc
    from config import Config

    user_id = get_optional_user()
    client_ip = request.remote_addr

    db = get_db()
    if not user_id:
        guest_count = db.predictions.count_documents({"ip_address": client_ip, "user_id": None})
        if guest_count >= 1:
            return jsonify({
                "error": "Guest users can only make 1 prediction. Please sign up for unlimited access."
            }), 403

    if "image" not in request.files:
        return jsonify({"error": "No image file provided"}), 400

    file = request.files["image"]
    if file.filename == "":
        return jsonify({"error": "No file selected"}), 400

    if not allowed_file(file.filename):
        return jsonify({"error": "Invalid file type. Allowed: png, jpg, jpeg"}), 400

    filepath = save_upload(file, current_app.config["UPLOAD_FOLDER"])

    try:
        gray_image = load_image_gray(filepath)

        model_dir = current_app.config["MODEL_FOLDER"]
        transunet_path = os.path.join(model_dir, "transunet_best.h5")
        densenet_path = os.path.join(model_dir, "densenet121_classifier.pth")
        convnext_path = os.path.join(model_dir, "convnext_classifier.pth")

        mask, segmented = segment_image(gray_image, transunet_path)
        enhanced = apply_clahe(segmented)
        predictions = classify(enhanced, densenet_path, convnext_path, Config.DISEASE_CLASSES)

        for model_name in ("DenseNet", "ConvNeXt", "Hybrid"):
            n = len(predictions[model_name])
            if n != Config.NUM_CLASSES:
                return jsonify({
                    "error": f"{model_name} returned {n} predictions, expected {Config.NUM_CLASSES}"
                }), 500

        dense_heatmap, conv_heatmap = generate_gradcam(enhanced, densenet_path, convnext_path)

        segmented_b64 = image_to_base64(segmented)
        enhanced_b64 = image_to_base64(enhanced)
        dense_gradcam_b64 = image_to_base64(dense_heatmap)
        conv_gradcam_b64 = image_to_base64(conv_heatmap)

        prediction_doc = create_prediction_doc(
            user_id=user_id,
            ip_address=client_ip,
            filename=file.filename,
            predictions=predictions,
            gradcam_generated=True,
        )
        db.predictions.insert_one(prediction_doc)

        if user_id:
            db.users.update_one(
                {"_id": __import__("bson").ObjectId(user_id)},
                {"$inc": {"predictions_count": 1}},
            )

        return jsonify({
            "segmented_image": segmented_b64,
            "enhanced_image": enhanced_b64,
            "predictions": predictions,
            "gradcam": {
                "DenseNet": dense_gradcam_b64,
                "ConvNeXt": conv_gradcam_b64,
            },
        }), 200

    except Exception as e:
        return jsonify({"error": f"Prediction failed: {str(e)}"}), 500

    finally:
        if os.path.exists(filepath):
            os.remove(filepath)
