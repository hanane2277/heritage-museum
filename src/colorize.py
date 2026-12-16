# colorize.py - give colours to a black-and-white photo with DDColor (Kang et al., ICCV 2023)
import os
import cv2
import numpy as np
import onnxruntime
from PIL import Image

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(PROJECT_DIR, 'models', 'colorization', 'ddcolor_tiny_fp16.onnx')
SESSION = None


def load_net():
    global SESSION
    if SESSION is not None:
        return SESSION
    # 3 = only show errors (this model prints many harmless warnings)
    options = onnxruntime.SessionOptions()
    options.log_severity_level = 3
    SESSION = onnxruntime.InferenceSession(MODEL_PATH, options, providers=['CPUExecutionProvider'])
    return SESSION


def colorize(image, strength=1.0):
    session = load_net()
    # numbers from 0 to 1, because OpenCV's Lab needs float images in this range
    rgb = np.array(image.convert('RGB'), dtype=np.float32) / 255.0
    lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB)
    light = lab[:, :, 0]

    # the network wants a 512 x 512 gray photo with 3 channels (a and b are 0)
    small = cv2.resize(light, (512, 512))
    zeros = np.zeros_like(small)
    gray = cv2.cvtColor(np.dstack([small, zeros, zeros]), cv2.COLOR_LAB2RGB)
    # from (height, width, channels) to (1 photo, channels, height, width)
    net_input = np.expand_dims(gray.transpose(2, 0, 1), 0)
    input_name = session.get_inputs()[0].name
    ab = session.run(None, {input_name: net_input})[0][0]
    ab = ab.transpose(1, 2, 0)

    # back to the real size, and softer colours if strength is less than 1
    height, width = light.shape
    ab = cv2.resize(ab, (width, height)) * strength

    # keep our own L (all the shapes) and add only the guessed colours
    result = np.dstack([light, ab])
    result = cv2.cvtColor(result, cv2.COLOR_LAB2RGB)
    result = np.clip(result, 0, 1)
    return Image.fromarray((result * 255).astype(np.uint8))