# adain.py - fast style transfer with AdaIN (Huang & Belongie, 2017)
import os
import torch
from torch import nn
from utils import get_device, image_to_tensor, tensor_to_image

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENCODER_PATH = os.path.join(PROJECT_DIR, "models", "adain", "vgg_normalised.pth")
DECODER_PATH = os.path.join(PROJECT_DIR, "models", "adain", "decoder.pth")


# pad + conv + relu, this block repeats many times in the network
def conv_block(in_channels, out_channels, use_relu=True):
    layers = []
    layers.append(nn.ReflectionPad2d(1))
    layers.append(nn.Conv2d(in_channels, out_channels, 3))
    if use_relu:
        layers.append(nn.ReLU())
    return layers


# the encoder: VGG19 built from our blocks (same order as the saved weights)
def build_vgg():
    layers = []
    layers.append(nn.Conv2d(3, 3, 1))

    # block 1
    layers += conv_block(3, 64)
    layers += conv_block(64, 64)
    layers.append(nn.MaxPool2d(2, 2, ceil_mode=True))

    # block 2
    layers += conv_block(64, 128)
    layers += conv_block(128, 128)
    layers.append(nn.MaxPool2d(2, 2, ceil_mode=True))

    # block 3
    layers += conv_block(128, 256)
    layers += conv_block(256, 256)
    layers += conv_block(256, 256)
    layers += conv_block(256, 256)
    layers.append(nn.MaxPool2d(2, 2, ceil_mode=True))

    # block 4
    layers += conv_block(256, 512)
    layers += conv_block(512, 512)
    layers += conv_block(512, 512)
    layers += conv_block(512, 512)
    layers.append(nn.MaxPool2d(2, 2, ceil_mode=True))

    # block 5 (we don't use it, but the saved weights have it)
    layers += conv_block(512, 512)
    layers += conv_block(512, 512)
    layers += conv_block(512, 512)
    layers += conv_block(512, 512)

    return nn.Sequential(*layers)


# the decoder: like the encoder backwards, it turns features back into an image
def build_decoder():
    layers = []

    layers += conv_block(512, 256)
    layers.append(nn.Upsample(scale_factor=2, mode="nearest"))

    layers += conv_block(256, 256)
    layers += conv_block(256, 256)
    layers += conv_block(256, 256)
    layers += conv_block(256, 128)
    layers.append(nn.Upsample(scale_factor=2, mode="nearest"))

    layers += conv_block(128, 128)
    layers += conv_block(128, 64)
    layers.append(nn.Upsample(scale_factor=2, mode="nearest"))

    layers += conv_block(64, 64)
    # last block gives the 3 colors, so no relu here
    layers += conv_block(64, 3, use_relu=False)

    return nn.Sequential(*layers)


def load_models(device):
    vgg = build_vgg()
    vgg_weights = torch.load(ENCODER_PATH, map_location="cpu", weights_only=True)
    vgg.load_state_dict(vgg_weights)
    # we only need the first 31 layers (up to relu4_1)
    encoder = vgg[:31]

    decoder = build_decoder()
    decoder_weights = torch.load(DECODER_PATH, map_location="cpu", weights_only=True)
    decoder.load_state_dict(decoder_weights)

    encoder = encoder.to(device)
    decoder = decoder.to(device)
    encoder.eval()
    decoder.eval()
    return encoder, decoder


# mean and std of each channel (this is where the "style" lives)
def mean_std(features):
    batch, channels, height, width = features.shape
    flat = features.view(batch, channels, height * width)
    mean = flat.mean(dim=2).view(batch, channels, 1, 1)
    # small number so we never divide by zero
    std = flat.std(dim=2).view(batch, channels, 1, 1) + 1e-5
    return mean, std


def adain(content_features, style_features):
    content_mean, content_std = mean_std(content_features)
    style_mean, style_std = mean_std(style_features)
    # remove the photo's own style, then add the painting's style
    normalized = (content_features - content_mean) / content_std
    return normalized * style_std + style_mean


# load the networks only once (loading every time is too slow for the webcam)
ENCODER = None
DECODER = None


def stylize(content_img, style_img, alpha=1.0):
    global ENCODER, DECODER
    device = get_device()
    if ENCODER is None:
        ENCODER, DECODER = load_models(device)

    content_tensor = image_to_tensor(content_img, device)
    style_tensor = image_to_tensor(style_img, device)

    with torch.no_grad():
        content_features = ENCODER(content_tensor)
        style_features = ENCODER(style_tensor)
        stylized_features = adain(content_features, style_features)
        # alpha = 0 -> original photo, alpha = 1 -> full style
        mixed = alpha * stylized_features + (1 - alpha) * content_features
        output = DECODER(mixed)

    # the decoder can add a few extra pixels, cut back to the photo size
    height = content_tensor.shape[2]
    width = content_tensor.shape[3]
    output = output[:, :, :height, :width]
    return tensor_to_image(output)


# mix two styles: weight is how much of style 1, the rest comes from style 2
def stylize_mix(content_img, style_img1, style_img2, weight=0.5, alpha=1.0):
    global ENCODER, DECODER
    device = get_device()
    if ENCODER is None:
        ENCODER, DECODER = load_models(device)

    content_tensor = image_to_tensor(content_img, device)
    style_tensor1 = image_to_tensor(style_img1, device)
    style_tensor2 = image_to_tensor(style_img2, device)

    with torch.no_grad():
        content_features = ENCODER(content_tensor)
        stylized1 = adain(content_features, ENCODER(style_tensor1))
        stylized2 = adain(content_features, ENCODER(style_tensor2))
        # weight = 1 -> only style 1, weight = 0 -> only style 2
        mixed_style = weight * stylized1 + (1 - weight) * stylized2
        mixed = alpha * mixed_style + (1 - alpha) * content_features
        output = DECODER(mixed)

    height = content_tensor.shape[2]
    width = content_tensor.shape[3]
    output = output[:, :, :height, :width]
    return tensor_to_image(output)