# tests for restore.py, each test prints PASS or FAIL
import numpy as np
import cv2
from PIL import Image
from utils import load_image
from restore import restore, bring_to_life, remove_cracks, has_colour, restore_colour


old = load_image('data/old_photos/old_08.jpg')
style = load_image('data/styles/persian/miniature_07.jpg')
restored = restore(old)

# test 1: the restored photo has the same size and 3 colour channels
if restored.size == old.size and restored.mode == 'RGB':
    print('test 1 PASS')
else:
    print('test 1 FAIL', restored.size, restored.mode)


# test 2: the yellow colour isz gone: red, green and blue are the same everywhere
pixels = np.array(restored)
red = pixels[:, :, 0]
green = pixels[:, :, 1]
blue = pixels[:, :, 2]
if np.all(red == green) and np.all(green == blue):
    print("test 2 photo is gray: PASS")
else:
    print("test 2 photo is gray: FAIL")

# test 3: we fade a photo on purpose, restore must bring the contrast back
gray = np.array(old.convert('L'))
faded = (gray * 0.3 + 90).astype(np.uint8)
faded_img = Image.fromarray(faded).convert('RGB')
fixed = np.array(restore(faded_img).convert('L'))
print("contrast faded:", round(faded.std(), 1), " after restore:", round(fixed.std(), 1))
if fixed.std() > faded.std() * 1.5:
    print("test 3 contrast comes back: PASS")
else:
    print("test 3 contrast comes back: FAIL")

# test 4: bring_to_life gives a painting with colours, with the same size
painting = bring_to_life(old, style, alpha=1.0)
pixels = np.array(painting).astype(int)
colour_difference = np.mean(np.abs(pixels[:, :, 0] - pixels[:, :, 2]))
print("colour difference:", round(colour_difference, 1))
if painting.size == old.size and colour_difference > 10:
    print("test 4 painting has colours: PASS")
else:
    print("test 4 painting has colours: FAIL")

# test 5: we draw a white crack on purpose, remove_cracks must take it away
gray = np.array(old.convert('L'))
cracked = gray.copy()
cv2.line(cracked, (40, 60), (300, 120), 255, 2)
line_mask = np.zeros_like(gray)
cv2.line(line_mask, (40, 60), (300, 120), 255, 2)
fixed = np.array(remove_cracks(Image.fromarray(cracked)).convert('L'))
on_line = line_mask > 0
error_before = np.mean(np.abs(cracked[on_line].astype(int) - gray[on_line]))
error_after = np.mean(np.abs(fixed[on_line].astype(int) - gray[on_line]))
print('crack error before:', round(error_before, 1), ' after:', round(error_after, 1))
if error_after < error_before * 0.5:
    print('test 5 crack removed: PASS')
else:
    print('test 5 crack removed: FAIL')

# test 6: a small bright dot (like the light in an eye) must stay
flat = np.full((200, 200), 80, dtype=np.uint8)
flat[100:104, 100:104] = 250
kept = np.array(remove_cracks(Image.fromarray(flat)).convert('L'))
if kept[101, 101] > 200 and kept.shape == flat.shape:
    print('test 6 small dot kept: PASS')
else:
    print('test 6 small dot kept: FAIL', kept[101, 101])


# test 7: has_colour knows a colour photo from an old gray one
colour_photo = load_image('data/content/building_01.jpg', max_size=512)
if has_colour(colour_photo) and not has_colour(old):
    print('test 7 colour or gray: PASS')
else:
    print('test 7 colour or gray: FAIL')

# test 8: we fade a colour photo on purpose, restore_colour must bring the colours back
pixels = np.array(colour_photo).astype(np.float32)
faded = np.clip(pixels * 0.55 + np.array([110, 95, 60]), 0, 255).astype(np.uint8)
faded_photo = Image.fromarray(faded)
back = np.array(restore_colour(faded_photo))
error_faded = np.mean(np.abs(faded.astype(int) - pixels))
error_back = np.mean(np.abs(back.astype(int) - pixels))
print('difference with the real photo, faded:', round(error_faded, 1), ' restored:', round(error_back, 1))
if error_back < error_faded and has_colour(Image.fromarray(back)):
    print('test 8 colours come back: PASS')
else:
    print('test 8 colours come back: FAIL')