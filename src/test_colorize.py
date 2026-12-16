# tests for colorize.py, each test prints PASS or FAIL
import numpy as np
import cv2
from utils import load_image
from restore import restore
from colorize import load_net, colorize


old = restore(load_image('data/old_photos/old_10.jpg', max_size=512))
color = colorize(old)

# test 1: the coloured photo has the same size and 3 colour channels
if color.size == old.size and color.mode == 'RGB':
    print('test 1 same size: PASS')
else:
    print('test 1 same size: FAIL', color.size, color.mode)

# test 2: no shapes change: the light (L) is almost the same as before
light_before = cv2.cvtColor(np.array(old), cv2.COLOR_RGB2LAB)[:, :, 0].astype(int)
light_after = cv2.cvtColor(np.array(color), cv2.COLOR_RGB2LAB)[:, :, 0].astype(int)
change = np.mean(np.abs(light_before - light_after))
print('light change:', round(change, 2))
if change < 3:
    print('test 2 shapes kept: PASS')
else:
    print('test 2 shapes kept: FAIL')

# test 3: the photo really has colours now (red and blue are different)
pixels = np.array(color).astype(int)
colour_difference = np.mean(np.abs(pixels[:, :, 0] - pixels[:, :, 2]))
print('colour difference:', round(colour_difference, 1))
if colour_difference > 5:
    print('test 3 has colours: PASS')
else:
    print('test 3 has colours: FAIL')

# test 4: with strength 0 there is no colour, the photo stays gray
gray = np.array(colorize(old, strength=0)).astype(int)
gray_difference = np.max(np.abs(gray[:, :, 0] - gray[:, :, 2]))
if gray_difference <= 2:
    print('test 4 strength 0 is gray: PASS')
else:
    print('test 4 strength 0 is gray: FAIL', gray_difference)

# test 5: the big model is loaded only once
if load_net() is load_net():
    print('test 5 model loaded once: PASS')
else:
    print('test 5 model loaded once: FAIL')