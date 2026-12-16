import os
import torch
from torchvision import models
from utils import get_device, image_to_tensor, tensor_to_image

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VGG_PATH = os.path.join(PROJECT_DIR, 'models', 'vgg19', 'vgg19-dcbb9e9d.pth')

# Layer numbers inside vgg.features: early layers for style, a deep layer for content
STYLE_LAYERS = [0, 5, 10, 19, 28]
CONTENT_LAYER = 21

# VGG19 was trained on ImageNet images normalized with these numbers
IMAGENET_MEAN = torch.tensor([0.485, 0.456, 0.406]).view(1, 3, 1, 1)
IMAGENET_STD = torch.tensor([0.229, 0.224, 0.225]).view(1, 3, 1, 1)


def load_vgg(device):
    vgg = models.vgg19()
    state_dict = torch.load(VGG_PATH, map_location='cpu', weights_only=True)
    vgg.load_state_dict(state_dict)
    vgg = vgg.features.to(device).eval()

    # Freeze the network: we change the image, not the weights
    for param in vgg.parameters():
        param.requires_grad = False
    return vgg


def normalize(image_tensor):
    mean = IMAGENET_MEAN.to(image_tensor.device)
    std = IMAGENET_STD.to(image_tensor.device)
    return (image_tensor - mean) / std


# Pass the image through VGG layer by layer and keep the outputs we need
def get_features(image_tensor, vgg):
    style_features = []
    content_feature = None
    x = normalize(image_tensor)
    for i, layer in enumerate(vgg):
        x = layer(x)
        if i in STYLE_LAYERS:
            style_features.append(x)
        if i == CONTENT_LAYER:
            content_feature = x

        # conv5_1 (layer 28) is the last one we need, so stop early to save time
        if i == STYLE_LAYERS[-1]:
            break
    return style_features, content_feature


# Gram matrix: how strongly each pair of feature channels appears together
def gram_matrix(features):
    batch, channels, height, width = features.shape
    flat = features.view(channels, height * width)
    gram = flat @ flat.t()
    return gram / (channels * height * width)


def run_gatys(content_tensor, style_tensor, vgg, steps=300, style_weight=1e6, content_weight=1):
    with torch.no_grad():
        style_features, _ = get_features(style_tensor, vgg)
        style_targets = []
        for feature in style_features:
            style_targets.append(gram_matrix(feature))
        _, content_target = get_features(content_tensor, vgg)

    output = content_tensor.clone().requires_grad_(True)
    optimizer = torch.optim.Adam([output], lr=0.02)

    for step in range(steps + 1):
        optimizer.zero_grad()
        style_features, content_feature = get_features(output, vgg)
        content_loss = torch.mean((content_feature - content_target)**2)

        style_loss = 0
        for feature, target in zip(style_features, style_targets):
            style_loss = style_loss + torch.mean((gram_matrix(feature) - target) ** 2)

        total_loss = content_weight * content_loss + style_weight * style_loss
        total_loss.backward()
        optimizer.step()

        with torch.no_grad():
            output.clamp_(0, 1)

        if step % 50 == 0:
            print(f"step {step}: content {content_loss.item():.2f}  style {style_weight * style_loss.item():.2f}")

    return output.detach()

def stylize(content_img, style_img, alpha=1.0, steps=300):
    device = get_device()
    vgg = load_vgg(device)
    content_tensor = image_to_tensor(content_img, device)
    style_tensor = image_to_tensor(style_img, device)
    output = run_gatys(content_tensor, style_tensor, vgg, steps=steps, style_weight=1e6 * alpha)
    return tensor_to_image(output)