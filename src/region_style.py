import os
 
PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# keep YOLO's settings inside our project, and never let it download anything
os.environ["YOLO_CONFIG_DIR"] = os.path.join(PROJECT_DIR, "models", "yolo", "config")
os.environ["YOLO_OFFLINE"] = '1'


import numpy as np
import cv2
from ultralytics import YOLO
from PIL import Image
import adain


YOLO_PATH = os.path.join(PROJECT_DIR, 'models', 'yolo', 'yolo26s-seg.pt')
YOLO_MODEL = None


# mask = 1 where there is a person, 0 everywhere else
def get_person_mask(image):
    global YOLO_MODEL
    if YOLO_MODEL is None:
        YOLO_MODEL = YOLO(YOLO_PATH)

    # class 0 in YOLO is "person"
    results = YOLO_MODEL(image, classes=[0], verbose=False)
    result = results[0]


    width, height = image.size
    mask = np.zeros((height, width), dtype=np.float32)
    if result.masks is None:
        return mask


    # each person comes as a polygon (outline), we fill it with 1
    for polygon in result.masks.xy:
        points = polygon.astype(np.int32)
        cv2.fillPoly(mask, [points], 1.0)
    return mask


# the person gets one style (lighter), the background gets another style
def stylize_regions(content_img, person_style, background_style, person_alpha=0.5, background_alpha=1.0):
    person_output = adain.stylize(content_img, person_style, alpha=person_alpha)
    background_output = adain.stylize(content_img, background_style, alpha=background_alpha)

    mask = get_person_mask(content_img)
    # blur the edge of the mask so there is no sharp line around the person
    mask = cv2.GaussianBlur(mask, (21, 21), 0)
    # the image has 3 colors, so the mask needs 3 copies too
    mask = np.stack([mask, mask, mask], axis=2)

    person_array = np.array(person_output, dtype=np.float32)
    background_array = np.array(background_output, dtype=np.float32)
    result = mask * person_array + (1 - mask) * background_array
    return Image.fromarray(result.astype(np.uint8))