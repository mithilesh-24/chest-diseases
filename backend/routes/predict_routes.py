import os
import json
import time
from flask import Blueprint, request, jsonify, current_app, Response

predict_bp = Blueprint("predict", __name__)

STAGE_DURATIONS = {
    "segmentation": 5,
    "enhancement": 2,
    "classification": 3,
    "gradcam": 4,
}
TOTAL_DURATION = sum(STAGE_DURATIONS.values())

STAGE_ORDER = ["segmentation", "enhancement", "classification", "gradcam"]
STAGE_PROGRESS = {}
cumulative = 0
for s in STAGE_ORDER:
    cumulative += STAGE_DURATIONS[s]
    STAGE_PROGRESS[s] = round((cumulative / TOTAL_DURATION) * 100)


def get_db():
    from app import db
    return db


def _sse_event(data, event=None):
    lines = ""
    if event:
        lines += f"event: {event}\n"
    lines += f"data: {json.dumps(data)}\n\n"
    return lines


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
    original_filename = file.filename

    model_dir = current_app.config["MODEL_FOLDER"]
    transunet_path = os.path.join(model_dir, "transunet_best.h5")
    densenet_path = os.path.join(model_dir, "densenet121_classifier.pth")
    convnext_path = os.path.join(model_dir, "convnext_classifier.pth")

    def generate():
        try:
            gray_image = load_image_gray(filepath)

            # Stage 1: Segmentation
            eta_remaining = TOTAL_DURATION
            yield _sse_event({
                "stage": "segmentation",
                "progress": 0,
                "eta": eta_remaining,
            }, event="progress")

            t0 = time.time()
            mask, segmented = segment_image(gray_image, transunet_path)
            seg_actual = time.time() - t0
            eta_remaining = max(0, round(eta_remaining - seg_actual))

            yield _sse_event({
                "stage": "enhancement",
                "progress": STAGE_PROGRESS["segmentation"],
                "eta": eta_remaining,
            }, event="progress")

            # Stage 2: Enhancement
            t0 = time.time()
            enhanced = apply_clahe(segmented)
            enh_actual = time.time() - t0
            eta_remaining = max(0, round(eta_remaining - enh_actual))

            yield _sse_event({
                "stage": "classification",
                "progress": STAGE_PROGRESS["enhancement"],
                "eta": eta_remaining,
            }, event="progress")

            # Stage 3: Classification
            t0 = time.time()
            predictions = classify(enhanced, densenet_path, convnext_path, Config.DISEASE_CLASSES)
            cls_actual = time.time() - t0
            eta_remaining = max(0, round(eta_remaining - cls_actual))

            for model_name in ("DenseNet", "ConvNeXt", "Hybrid"):
                n = len(predictions[model_name])
                if n != Config.NUM_CLASSES:
                    yield _sse_event({
                        "error": f"{model_name} returned {n} predictions, expected {Config.NUM_CLASSES}"
                    }, event="error")
                    return

            yield _sse_event({
                "stage": "gradcam",
                "progress": STAGE_PROGRESS["classification"],
                "eta": eta_remaining,
            }, event="progress")

            # Stage 4: Grad-CAM
            t0 = time.time()
            dense_heatmap, conv_heatmap = generate_gradcam(enhanced, densenet_path, convnext_path)
            gradcam_actual = time.time() - t0

            yield _sse_event({
                "stage": "completed",
                "progress": 100,
                "eta": 0,
            }, event="progress")

            segmented_b64 = image_to_base64(segmented)
            enhanced_b64 = image_to_base64(enhanced)
            dense_gradcam_b64 = image_to_base64(dense_heatmap)
            conv_gradcam_b64 = image_to_base64(conv_heatmap)

            prediction_doc = create_prediction_doc(
                user_id=user_id,
                ip_address=client_ip,
                filename=original_filename,
                predictions=predictions,
                gradcam_generated=True,
            )
            db.predictions.insert_one(prediction_doc)

            if user_id:
                db.users.update_one(
                    {"_id": __import__("bson").ObjectId(user_id)},
                    {"$inc": {"predictions_count": 1}},
                )

            yield _sse_event({
                "segmented_image": segmented_b64,
                "enhanced_image": enhanced_b64,
                "predictions": predictions,
                "gradcam": {
                    "DenseNet": dense_gradcam_b64,
                    "ConvNeXt": conv_gradcam_b64,
                },
            }, event="result")

        except Exception as e:
            yield _sse_event({"error": f"Prediction failed: {str(e)}"}, event="error")

        finally:
            if os.path.exists(filepath):
                os.remove(filepath)

    return Response(generate(), mimetype="text/event-stream", headers={
        "Cache-Control": "no-cache",
        "X-Accel-Buffering": "no",
    })
