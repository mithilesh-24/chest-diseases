import numpy as np
import cv2
import os

_model = None


def load_transunet(model_path):
    global _model
    if _model is not None:
        return _model

    os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"
    import tensorflow as tf
    _model = tf.keras.models.load_model(model_path, compile=False)
    return _model


def segment_image(gray_image, model_path):
    """Run TransUNet segmentation on a grayscale chest X-ray.

    Returns the binary mask and the segmented (ROI-extracted) image.
    """
    model = load_transunet(model_path)

    input_shape = model.input_shape[1:3]
    h, w = input_shape

    original_h, original_w = gray_image.shape[:2]
    resized = cv2.resize(gray_image, (w, h))

    inp = resized.astype(np.float32) / 255.0
    if len(inp.shape) == 2:
        inp = np.expand_dims(inp, axis=-1)
    if inp.shape[-1] == 1 and model.input_shape[-1] == 3:
        inp = np.concatenate([inp, inp, inp], axis=-1)
    inp = np.expand_dims(inp, axis=0)

    pred = model.predict(inp, verbose=0)

    if pred.shape[-1] == 1:
        mask = (pred[0, :, :, 0] > 0.5).astype(np.uint8)
    else:
        mask = np.argmax(pred[0], axis=-1).astype(np.uint8)
        mask = (mask > 0).astype(np.uint8)

    mask_resized = cv2.resize(mask, (original_w, original_h), interpolation=cv2.INTER_NEAREST)

    segmented = gray_image.copy()
    segmented[mask_resized == 0] = 0

    return mask_resized * 255, segmented
