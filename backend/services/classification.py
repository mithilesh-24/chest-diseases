import torch
import timm
import torchvision.transforms as transforms
import numpy as np
from PIL import Image
from config import Config

NUM_CLASSES = Config.NUM_CLASSES

_densenet_model = None
_convnext_model = None
_device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

_transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
])


def _validate_output_shape(model, model_name):
    dummy = torch.randn(1, 3, 224, 224).to(_device)
    with torch.no_grad():
        out = model(dummy)
    if out.shape != (1, NUM_CLASSES):
        raise RuntimeError(
            f"{model_name} output shape {out.shape} does not match "
            f"expected (1, {NUM_CLASSES}). Check num_classes and weight file."
        )


def _load_state_dict(model, state, model_name):
    if isinstance(state, dict) and "model_state_dict" in state:
        state = state["model_state_dict"]
    try:
        model.load_state_dict(state, strict=True)
    except RuntimeError as e:
        raise RuntimeError(
            f"State dict mismatch for {model_name}. The weight file was likely "
            f"trained with a different num_classes. Expected {NUM_CLASSES} output "
            f"classes. Original error: {e}"
        ) from e
    return model


def _load_densenet(model_path):
    global _densenet_model
    if _densenet_model is not None:
        return _densenet_model

    model = timm.create_model(
        "densenet121", pretrained=False, num_classes=NUM_CLASSES
    )
    state = torch.load(model_path, map_location=_device, weights_only=False)
    _load_state_dict(model, state, "DenseNet121")
    model.to(_device)
    model.eval()
    _validate_output_shape(model, "DenseNet121")
    _densenet_model = model
    return _densenet_model


def _load_convnext(model_path):
    global _convnext_model
    if _convnext_model is not None:
        return _convnext_model

    model = timm.create_model(
        "convnext_base", pretrained=False, num_classes=NUM_CLASSES
    )
    state = torch.load(model_path, map_location=_device, weights_only=False)
    _load_state_dict(model, state, "ConvNeXt Base")
    model.to(_device)
    model.eval()
    _validate_output_shape(model, "ConvNeXt Base")
    _convnext_model = model
    return _convnext_model


def preprocess_image(image_array):
    if len(image_array.shape) == 2:
        image_array = np.stack([image_array] * 3, axis=-1)
    pil_img = Image.fromarray(image_array.astype(np.uint8))
    tensor = _transform(pil_img).unsqueeze(0).to(_device)
    return tensor


def classify(enhanced_image, densenet_path, convnext_path, disease_classes):
    densenet = _load_densenet(densenet_path)
    convnext = _load_convnext(convnext_path)

    tensor = preprocess_image(enhanced_image)

    with torch.no_grad():
        dense_logits = densenet(tensor)
        conv_logits = convnext(tensor)

    assert dense_logits.shape == (1, NUM_CLASSES), (
        f"DenseNet output {dense_logits.shape} != (1, {NUM_CLASSES})"
    )
    assert conv_logits.shape == (1, NUM_CLASSES), (
        f"ConvNeXt output {conv_logits.shape} != (1, {NUM_CLASSES})"
    )

    dense_probs = torch.sigmoid(dense_logits).cpu().numpy()[0]
    conv_probs = torch.sigmoid(conv_logits).cpu().numpy()[0]
    hybrid_probs = (dense_probs + conv_probs) / 2.0

    def format_predictions(probs):
        return {cls: round(float(probs[i]) * 100, 2) for i, cls in enumerate(disease_classes)}

    return {
        "DenseNet": format_predictions(dense_probs),
        "ConvNeXt": format_predictions(conv_probs),
        "Hybrid": format_predictions(hybrid_probs),
    }


def get_models(densenet_path, convnext_path):
    return _load_densenet(densenet_path), _load_convnext(convnext_path)
