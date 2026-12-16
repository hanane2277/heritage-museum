# restore.py - clean an old photo before we turn it into a painting
import cv2
import numpy as np
from PIL import Image
import adain


def restore(image):
    # old photos are often yellow or brown: keep only light and dark (gray)
    gray = np.array(image.convert('L'))
    # remove dust and grain, but keep the edges sharp
    clean = cv2.fastNlMeansDenoising(gray, None, h=7)
    # make faded parts clearer, piece by piece (CLAHE)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    better = clahe.apply(clean)

    # the style network wants 3 colour channels
    return Image.fromarray(better).convert('RGB')

# old photo -> restored -> painting
def bring_to_life(old_img, style_img, alpha=1.0):
    restored = restore(old_img)
    return adain.stylize(restored, style_img, alpha=alpha)


def remove_cracks(image):
    gray = np.array(image.convert('L'))
    # top-hat finds thin bright lines, thinner than a 9 x 9 circle
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
    tophat = cv2.morphologyEx(gray, cv2.MORPH_TOPHAT, kernel)
    mask = np.zeros_like(gray)
    mask[tophat > 25] = 255

    # keep only long pieces (cracks), not small dots like the light in the eyes
    count, labels, stats, centers = cv2.connectedComponentsWithStats(mask)
    cracks = np.zeros_like(mask)
    for i in range(1, count):
        width = stats[i, cv2.CC_STAT_WIDTH]
        height = stats[i, cv2.CC_STAT_HEIGHT]
        if max(width, height) >= 15:
            cracks[labels == i] = 255

    # make the cracks a bit wider, so their soft edges go too
    cracks = cv2.dilate(cracks, np.ones((3, 3), np.uint8))
    # we fill the colour photo, so a colour photo keeps its colours
    rgb = np.array(image.convert('RGB'))
    fixed = cv2.inpaint(rgb, cracks, 3, cv2.INPAINT_TELEA)
    return Image.fromarray(fixed)

def has_colour(image):
    # in Lab, a and b are the colour; a gray or brown (sepia) photo has almost the same a and b everywhere
    lab = cv2.cvtColor(np.array(image.convert('RGB')), cv2.COLOR_RGB2LAB).astype(np.float32)
    spread = lab[:, :, 1].std() + lab[:, :, 2].std()
    return spread > 10


def restore_colour(image):
    rgb = np.array(image.convert('RGB'))
    # remove grain but keep the colours
    clean = cv2.fastNlMeansDenoisingColored(rgb, None, 5, 5)

    # stretch each colour channel from its darkest to its brightest part:
    # this fixes faded colours and a yellow or pink cast
    stretched = np.zeros_like(clean)
    for c in range(3):
        channel = clean[:, :, c].astype(np.float32)
        low = np.percentile(channel, 1)
        high = np.percentile(channel, 99)
        channel = (channel - low) / max(high - low, 1) * 255
        stretched[:, :, c] = np.clip(channel, 0, 255).astype(np.uint8)

    # CLAHE only on the light (L), so the colours do not change
    lab = cv2.cvtColor(stretched, cv2.COLOR_RGB2LAB)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    lab[:, :, 0] = clahe.apply(lab[:, :, 0])
    better = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)

    # make the colours 30% stronger (S = saturation in HSV)
    hsv = cv2.cvtColor(better, cv2.COLOR_RGB2HSV).astype(np.float32)
    hsv[:, :, 1] = np.clip(hsv[:, :, 1] * 1.3, 0, 255)
    hsv = hsv.astype(np.uint8)
    return Image.fromarray(cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB))