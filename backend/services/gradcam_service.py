import torch
import numpy as np
import cv2
from services.classification import preprocess_image, get_models, _device


class GradCAM:
    def __init__(self, model, target_layer):
        self.model = model
        self.target_layer = target_layer
        self.gradients = None
        self.activations = None

        target_layer.register_forward_hook(self._forward_hook)
        target_layer.register_full_backward_hook(self._backward_hook)

    def _forward_hook(self, module, input, output):
        self.activations = output.detach()

    def _backward_hook(self, module, grad_input, grad_output):
        self.gradients = grad_output[0].detach()

    def generate(self, input_tensor, class_idx=None):
        self.model.zero_grad()
        output = self.model(input_tensor)

        if class_idx is None:
            class_idx = output.argmax(dim=1).item()

        target = output[0, class_idx]
        target.backward()

        gradients = self.gradients[0]
        activations = self.activations[0]

        weights = gradients.mean(dim=(1, 2), keepdim=True)
        cam = (weights * activations).sum(dim=0)
        cam = torch.relu(cam)
        cam = cam.cpu().numpy()

        cam = cam - cam.min()
        if cam.max() > 0:
            cam = cam / cam.max()

        return cam


def _get_target_layer_densenet(model):
    # timm densenet121: features -> denseblock4 -> denselayer16 -> conv2
    return model.features.denseblock4.denselayer16.conv2


def _get_target_layer_convnext(model):
    # timm convnext_base: stages[3].blocks[-1].conv_dw (depthwise conv in last block)
    return model.stages[3].blocks[-1].conv_dw


def generate_gradcam(enhanced_image, densenet_path, convnext_path):
    densenet, convnext = get_models(densenet_path, convnext_path)
    input_tensor = preprocess_image(enhanced_image)

    densenet.eval()
    convnext.eval()

    dense_cam_gen = GradCAM(densenet, _get_target_layer_densenet(densenet))
    dense_cam = dense_cam_gen.generate(input_tensor.clone().requires_grad_(True))

    conv_cam_gen = GradCAM(convnext, _get_target_layer_convnext(convnext))
    conv_cam = conv_cam_gen.generate(input_tensor.clone().requires_grad_(True))

    h, w = enhanced_image.shape[:2]

    def cam_to_heatmap(cam, height, width):
        cam_resized = cv2.resize(cam, (width, height))
        heatmap = cv2.applyColorMap(np.uint8(255 * cam_resized), cv2.COLORMAP_JET)

        if len(enhanced_image.shape) == 2:
            base = cv2.cvtColor(enhanced_image, cv2.COLOR_GRAY2BGR)
        else:
            base = enhanced_image.copy()

        overlay = cv2.addWeighted(base.astype(np.float32), 0.5, heatmap.astype(np.float32), 0.5, 0)
        return overlay.astype(np.uint8)

    dense_heatmap = cam_to_heatmap(dense_cam, h, w)
    conv_heatmap = cam_to_heatmap(conv_cam, h, w)

    return dense_heatmap, conv_heatmap
