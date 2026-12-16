# webcam.py - the webcam as a live painting
import time
import cv2
import numpy as np
import adain
import pyvirtualcam
from PIL import Image
from utils import load_image


# nine styles we can switch with the keys 1 to 9
STYLE_PATHS = [
    'data/styles/persian/miniature_07.jpg',
    'data/styles/persian/tile_05.jpg',
    'data/styles/persian/carpet_03.jpg',
    'data/styles/western/starry_night.jpg',
    'data/styles/western/western_01.jpg',
    'data/styles/western/western_02.jpg',
    'data/styles/western/western_03.jpg',
    'data/styles/western/western_04.jpg',
    'data/styles/western/western_05.jpg',
]
STYLE_NAMES = ['miniature', 'tile', 'carpet', 'Starry Night', 'Monet',
               'Munch', 'Hokusai', 'Kandinsky', 'Van Gogh portrait']
ALPHA = 0.8
# smaller frames = faster: 480x360 gives about 15 frames per second on our GPU
WORK_WIDTH = 480
WORK_HEIGHT = 360
# how much of the last frame we keep: less flicker, but too much leaves a shadow when we move
SMOOTH = 0.5
# how much of the real face we mix back in, so the eyes and mouth stay clear
FACE_KEEP = 0.5

# OpenCV's own face finder (it comes with opencv, nothing to download)
face_finder = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

# 1 on the faces, 0 everywhere else, with soft edges
def face_mask(small):
    gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
    faces = face_finder.detectMultiScale(gray, scaleFactor=1.2, minNeighbors=5, minSize=(40, 40))
    mask = np.zeros((WORK_HEIGHT, WORK_WIDTH), np.float32)
    for (x, y, w, h) in faces:
        center = (x + w // 2, y + h // 2)
        size = (w // 2, int(h * 0.65))
        cv2.ellipse(mask, center, size, 0, 0, 360, 1.0, -1)
    mask = cv2.GaussianBlur(mask, (31, 31), 0)
    return mask


def paint_frame(frame, style_img):
    small = cv2.resize(frame, (WORK_WIDTH, WORK_HEIGHT))
    # OpenCV gives the colours as BGR, our network wants RGB

    rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
    photo = Image.fromarray(rgb)
    painting = adain.stylize(photo, style_img, alpha=ALPHA)
    painting = np.array(painting).astype(np.float32)

    # put some of the real face back
    mask = face_mask(small) * FACE_KEEP
    # the same mask for red, green and blue
    mask = np.dstack([mask, mask, mask])
    painting = mask * rgb + (1 - mask) * painting
    return painting


styles = []
for path in STYLE_PATHS:
    styles.append(load_image(path))
style_number = 0
camera = cv2.VideoCapture(0)
# send our picture to Zoom/Meet as a camera (OBS Virtual Camera)
virtual_camera = pyvirtualcam.Camera(width=WORK_WIDTH, height=WORK_HEIGHT, fps=20)
print('virtual camera:', virtual_camera.device)
previous = None
while True:
    ok, frame = camera.read()
    if not ok:
        print('could not read from the webcam')
        break

    start = time.time()
    painting = paint_frame(frame, styles[style_number])
    seconds = time.time() - start
    fps = 1 / seconds

    # mix with the last frame to reduce flicker
    painting = painting.astype(np.float32)
    if previous is not None:
        painting = SMOOTH * previous + (1 - SMOOTH) * painting
    previous = painting
    painting = painting.astype(np.uint8)
    virtual_camera.send(painting)

    show = cv2.cvtColor(painting, cv2.COLOR_RGB2BGR)
    text = 'FPS: ' + str(round(fps, 1))
    cv2.putText(show, text, (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    name = 'Style: ' + STYLE_NAMES[style_number]
    cv2.putText(show, name, (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    cv2.imshow('Heritage webcam (q = quit)', show)
    key = cv2.waitKey(1)
    if key == ord('q'):
        break

    # keys 1 to 9 choose the style: key '1' is style 0, key '2' is style 1, ...
    if key >= ord('1') and key <= ord('9'):
        style_number = key - ord('1')

camera.release()
virtual_camera.close()
cv2.destroyAllWindows()