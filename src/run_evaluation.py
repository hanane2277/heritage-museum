# run_evaluation.py - run all test photos through our methods and measure every output
import os
import csv
import time
from utils import load_image
import adain
import gatys
from region_style import stylize_regions
from evaluate import evaluate

CONTENT_DIR = 'data/content'
OUT_DIR = 'results/evaluation'
# only our dataset groups (human.jpg and photo1.jpg are not part of it)
GROUPS = ['animal', 'building', 'object', 'person', 'street']
# two Persian styles and one Western style
STYLE_PATHS = [
    'data/styles/persian/miniature_07.jpg',
    'data/styles/persian/tile_05.jpg',
    'data/styles/western/starry_night.jpg',
]
# Gatys takes about 20 s per image, so we run it only on the first 2 photos of each group
GATYS_PER_GROUP = 2


def list_photos():
    photos = []
    for name in sorted(os.listdir(CONTENT_DIR)):
        group = name.split('_')[0]
        if group in GROUPS:
            photos.append(name)
    return photos


def run_method(method, content, style):
    if method == 'adain':
        return adain.stylize(content, style, alpha=1.0)
    if method == 'region':
        # same style for person and background, but the person is lighter
        return stylize_regions(content, style, style, person_alpha=0.5, background_alpha=1.0)
    if method == 'gatys':
        return gatys.stylize(content, style)

os.makedirs(OUT_DIR, exist_ok=True)
rows = []
for photo_name in list_photos():
    group = photo_name.split('_')[0]
    # 'person_03.jpg' -> '03.jpg' -> '03' -> 3
    number_text = photo_name.split('_')[1]
    number = int(number_text.split('.')[0])
    content = load_image(os.path.join(CONTENT_DIR, photo_name))

    for style_path in STYLE_PATHS:
        # 'data/styles/persian/tile_05.jpg' -> 'tile_05.jpg' -> 'tile_05'
        file_name = os.path.basename(style_path)
        style_name = file_name.split('.')[0]
        style = load_image(style_path)

        methods = ['adain', 'region']
        if number <= GATYS_PER_GROUP:
            methods.append('gatys')

        for method in methods:
            start = time.time()
            output = run_method(method, content, style)
            seconds = time.time() - start
            scores = evaluate(content, style, output)

            row = {'photo': photo_name, 'group': group, 'style': style_name,
                   'method': method, 'seconds': round(seconds, 3)}
            for key in scores:
                row[key] = round(scores[key], 4)
            rows.append(row)
            print(photo_name, style_name, method, 'ssim', row['ssim'], 'style', row['style_progress'])

# save every row in a table file (CSV), Excel can open it too
csv_path = os.path.join(OUT_DIR, 'all_results.csv')
with open(csv_path, 'w', newline='', encoding='utf8') as file:
    writer = csv.DictWriter(file, fieldnames=list(rows[0].keys()))
    writer.writeheader()
    for row in rows:
        writer.writerow(row)
print('saved', len(rows), 'rows in', csv_path)