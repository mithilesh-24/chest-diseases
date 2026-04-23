import os
import base64
import uuid
import numpy as np
from PIL import Image
import cv2
from werkzeug.utils import secure_filename

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg"}


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def save_upload(file, upload_folder):
    filename = secure_filename(file.filename)
    unique_name = f"{uuid.uuid4().hex}_{filename}"
    filepath = os.path.join(upload_folder, unique_name)
    file.save(filepath)
    return filepath


def image_to_base64(image_array):
    """Convert numpy array (BGR or grayscale) to base64 PNG string."""
    if len(image_array.shape) == 2:
        img = Image.fromarray(image_array.astype(np.uint8), mode="L")
    else:
        rgb = cv2.cvtColor(image_array.astype(np.uint8), cv2.COLOR_BGR2RGB)
        img = Image.fromarray(rgb)

    import io
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return base64.b64encode(buffer.getvalue()).decode("utf-8")


def load_image_gray(filepath):
    img = cv2.imread(filepath, cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise ValueError(f"Could not read image: {filepath}")
    return img


def load_image_rgb(filepath):
    img = cv2.imread(filepath)
    if img is None:
        raise ValueError(f"Could not read image: {filepath}")
    return cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
