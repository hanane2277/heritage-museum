# evaluate.py - numbers that tell us how good a stylized image is
import os


PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# keep the AlexNet weights inside our project folder
os.environ['TORCH_HOME'] = os.path.join(PROJECT_DIR, 'models', 'torch')
# keep YOLO's settings inside our project, and never let it download anything
os.environ['YOLO_CONFIG_DIR'] = os.path.join(PROJECT_DIR, 'models', 'yolo', 'config')
os.environ['YOLO_OFFLINE'] = '1'


import numpy as np
from skimage.metrics import structural_similarity
import cv2
import torch
import lpips
from ultralytics import YOLO
from utils import image_to_tensor, get_device
from gatys import load_vgg, get_features, gram_matrix


YOLO_PATH = os.path.join(PROJECT_DIR, 'models', 'yolo', 'yolo26s-seg.pt')
LPIPS_MODEL = None
YOLO_MODEL = None
VGG_MODEL = None


# gray picture as a numpy table, with the same size as the output
def to_gray_array(image, size):
    image = image.convert('L')
    image = image.resize(size)
    return np.array(image)


# SSIM: 1 = same structure, close to 0 = the structure is lost
def ssim_score(content_img, output_img):
    size = output_img.size
    content_gray = to_gray_array(content_img, size)
    output_gray = to_gray_array(output_img, size)
    score = structural_similarity(content_gray, output_gray, data_range=255)
    return float(score)


# the outlines (edges) of a picture: True where there is a line
def get_edges(image, size):
    gray = to_gray_array(image, size)
    edges = cv2.Canny(gray, 100, 200)
    # make the lines a bit thicker, so a 1 pixel shift still counts as the same line
    thick = cv2.dilate(edges, np.ones((3, 3), np.uint8))
    return edges > 0, thick > 0


# edge score: are the photo's lines kept, and are the output's lines real (not invented)?
def edge_score(content_img, output_img):
    size = output_img.size
    content_edges, content_thick = get_edges(content_img, size)
    output_edges, output_thick = get_edges(output_img, size)

    # max(..., 1) so we never divide by zero when there are no lines
    kept = np.sum(content_edges & output_thick) / max(np.sum(content_edges), 1)
    real = np.sum(output_edges & content_thick) / max(np.sum(output_edges), 1)

    if kept + real == 0:
        return 0.0
    return float(2 * kept * real / (kept + real))



# LPIPS: how different two pictures look to a person. 0 = same, bigger = more different
def lpips_score(content_img, output_img):
    global LPIPS_MODEL
    device = get_device()
    if LPIPS_MODEL is None:
        LPIPS_MODEL = lpips.LPIPS(net='alex', verbose=False).to(device)

    content_img = content_img.resize(output_img.size)
    content_tensor = image_to_tensor(content_img, device)
    output_tensor = image_to_tensor(output_img, device)

    # normalize=True: our tensors are 0..1, LPIPS wants -1..1, so it changes them for us
    with torch.no_grad():
        distance = LPIPS_MODEL(content_tensor, output_tensor, normalize=True)
    return float(distance)


# count the objects YOLO sees, for example {'person': 2, 'car': 1}
def count_objects(image):
    global YOLO_MODEL
    if YOLO_MODEL is None:
        YOLO_MODEL = YOLO(YOLO_PATH)
    results = YOLO_MODEL(image, conf=0.5, verbose=False)
    counts = {}
    for class_id in results[0].boxes.cls:
        name = results[0].names[int(class_id)]
        if name in counts:
            counts[name] = counts[name] + 1
        else:
            counts[name] = 1
    return counts


# hallucination check: kept = part of the objects still found, added = new objects that were not in the photo
def object_check(content_img, output_img):
    content_counts = count_objects(content_img)
    output_counts = count_objects(output_img)

    lost = 0
    for name in content_counts:
        found = output_counts.get(name, 0)
        if found < content_counts[name]:
            lost = lost + content_counts[name] - found

    added = 0
    for name in output_counts:
        before = content_counts.get(name, 0)
        if output_counts[name] > before:
            added = added + output_counts[name] - before

    total = sum(content_counts.values())
    if total == 0:
        kept = 1.0
    else:
        kept = (total - lost) / total
    return kept, added


# style loss: how far the output's textures and colours are from the painting. smaller = more like the painting
def style_loss(style_img, output_img):
    global VGG_MODEL
    device = get_device()
    if VGG_MODEL is None:
        VGG_MODEL = load_vgg(device)

    style_tensor = image_to_tensor(style_img, device)
    output_tensor = image_to_tensor(output_img, device)

    with torch.no_grad():
        style_features, _ = get_features(style_tensor, VGG_MODEL)
        output_features, _ = get_features(output_tensor, VGG_MODEL)
        loss = 0
        for style_feature, output_feature in zip(style_features, output_features):
            difference = gram_matrix(output_feature) - gram_matrix(style_feature)
            loss = loss + torch.mean(difference ** 2)

    # same scale as in gatys.py (style_weight = 1e6), so the numbers are easy to read
    return float(loss) * 1e6


# all the numbers together in one dictionary: the interface we share with the team
def evaluate(content_img, style_img, output_img):
    kept, added = object_check(content_img, output_img)

    output_style_loss = style_loss(style_img, output_img)
    photo_style_loss = style_loss(style_img, content_img)
    # how much of the way from the photo to the painting we went: 0 = none, 1 = all the way
    if photo_style_loss == 0:
        style_progress = 1.0
    else:
        style_progress = 1 - output_style_loss / photo_style_loss

    results = {
        'ssim': ssim_score(content_img, output_img),
        'edges': edge_score(content_img, output_img),
        'lpips': lpips_score(content_img, output_img),
        'objects_kept': kept,
        'objects_added': added,
        'style_loss': output_style_loss,
        'style_progress': style_progress,
    }
    return results