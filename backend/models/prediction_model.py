from datetime import datetime


def create_prediction_doc(user_id, ip_address, filename, predictions, gradcam_generated):
    return {
        "user_id": user_id,
        "ip_address": ip_address,
        "filename": filename,
        "predictions": predictions,
        "gradcam_generated": gradcam_generated,
        "created_at": datetime.utcnow(),
    }
