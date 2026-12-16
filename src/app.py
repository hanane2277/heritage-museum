# Heritage Museum: the demo app (Gradio). Run with start.bat / start.sh / start.command.
import os

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(PROJECT_DIR)
# keep Gradio's temporary files inside the project and send no usage data
TEMP_DIR = os.path.join(PROJECT_DIR, '.gradio')
os.environ['GRADIO_TEMP_DIR'] = TEMP_DIR
os.environ['GRADIO_ANALYTICS_ENABLED'] = 'False'

import io
import time
import base64
import datetime
import numpy as np
import cv2
import gradio as gr
from PIL import Image, ImageDraw, ImageFont
import adain
import restore
import colorize
from utils import load_image
from evaluate import evaluate
from region_style import get_person_mask
from texts import LANGUAGES, RTL_LANGUAGES, CATEGORIES, STORIES, pick, tr

# file, title, artist, date, story, category
STYLES = [
    ['persian/miniature_07.jpg', 'Young Man in a Landscape', 'Isfahan school', 'c. 1600', 'miniature', 'persian'],
    ['persian/miniature_09.jpg', 'Portrait of Reza Abbasi', "Mu'in Musavvir", '1673', 'miniature', 'persian'],
    ['persian/miniature_05.jpg', 'Bahram Gur in the Green Pavilion', 'Persian miniature', 'c. 1560-70', 'miniature', 'persian'],
    ['persian/miniature_04.jpg', 'Khosrow Discovers Shirin', 'Persian miniature', '16th century', 'miniature', 'persian'],
    ['persian/miniature_01.jpg', 'Two Lovers', 'Reza Abbasi', '1630', 'miniature', 'persian'],
    ['persian/miniature_06.jpg', 'Young Man in a Karakul Hat', 'Isfahan school', 'c. 1610', 'miniature', 'persian'],
    ['persian/miniature_08.jpg', 'The Wrestler and His Pupil', "Mahmud Muzahhib, Saadi's Golestan", 'Bukhara, 1560-61', 'miniature', 'persian'],
    ['persian/tile_05.jpg', 'Dome of Sheikh Lotfollah', 'Tilework, Isfahan', 'Safavid era', 'tile', 'persian'],
    ['persian/tile_02.jpg', 'Golestan Palace Tiles', 'Tilework, Tehran', 'Qajar era', 'tile', 'persian'],
    ['persian/tile_04.jpg', 'Pair of Tiles', 'Persian tilework', 'late 16th century', 'tile', 'persian'],
    ['persian/tile_01.jpg', 'Cuerda Seca Tile Panel', 'Persian tilework', '17th-18th century', 'tile', 'persian'],
    ['persian/tile_03.jpg', 'Inlaid Tilework', 'Abbasi Hotel, Isfahan', 'Safavid era', 'tile', 'persian'],
    ['persian/carpet_03.jpg', 'The Ardabil Carpet', 'Ardabil (V&A, London)', '1539-40', 'carpet', 'persian'],
    ['persian/carpet_01.jpg', 'Floral and Cloudband Carpet', 'Persian carpet', '17th century', 'carpet', 'persian'],
    ['persian/carpet_04.jpg', 'Medallion Carpet Fragment', 'Northwest Persia', 'early 16th century', 'carpet', 'persian'],
    ['british/turner_temeraire.jpg', 'The Fighting Temeraire', 'J. M. W. Turner (National Gallery)', '1839', 'british', 'british'],
    ['british/turner_rain_steam.jpg', 'Rain, Steam and Speed', 'J. M. W. Turner (National Gallery)', '1844', 'british', 'british'],
    ['british/constable_hay_wain.jpg', 'The Hay Wain', 'John Constable (National Gallery)', '1821', 'british', 'british'],
    ['british/morris_strawberry_thief.jpg', 'Strawberry Thief', 'William Morris', '1883', 'british', 'british'],
    ['italian/botticelli_venus.jpg', 'The Birth of Venus', 'Sandro Botticelli', 'c. 1485', 'italian', 'italian'],
    ['italian/canaletto_grand_canal.jpg', 'The Grand Canal', 'Canaletto', 'c. 1722', 'italian', 'italian'],
    ['italian/ravenna_mosaic.jpg', 'Mosaic of Justinian', 'San Vitale, Ravenna', '547', 'italian', 'italian'],
    ['ancient/egypt_nebamun.jpg', 'Nebamun Hunting in the Marshes', 'Thebes (British Museum)', 'c. 1350 BC', 'ancient', 'ancient'],
    ['ancient/egypt_hunefer.jpg', 'Book of the Dead of Hunefer', 'Papyrus (British Museum)', 'c. 1275 BC', 'ancient', 'ancient'],
    ['ancient/greek_exekias.jpg', 'Achilles and Ajax Playing Dice', 'Exekias, Greek amphora', '540-530 BC', 'ancient', 'ancient'],
    ['western/starry_night.jpg', 'The Starry Night', 'Vincent van Gogh', '1889', 'impressionist', 'impressionist'],
    ['western/western_01.jpg', 'Impression, Sunrise', 'Claude Monet', '1872', 'impressionist', 'impressionist'],
    ['western/monet_water_lilies.jpg', 'Water Lilies', 'Claude Monet', '1906', 'impressionist', 'impressionist'],
    ['western/western_05.jpg', 'Self-Portrait', 'Vincent van Gogh', '1887', 'impressionist', 'impressionist'],
    ['western/western_03.jpg', 'The Great Wave', 'Katsushika Hokusai', 'c. 1831', 'impressionist', 'impressionist'],
    ['western/western_02.jpg', 'The Scream', 'Edvard Munch', '1893', 'modern', 'modern'],
    ['western/western_04.jpg', 'Composition VII', 'Wassily Kandinsky', '1913', 'modern', 'modern'],
]

STYLES_DIR = os.path.join(PROJECT_DIR, 'data', 'styles')
CONTENT_DIR = os.path.join(PROJECT_DIR, 'data', 'content')
OLD_DIR = os.path.join(PROJECT_DIR, 'data', 'old_photos')
FONT_DIR = os.path.join(PROJECT_DIR, 'assets', 'fonts')

SAMPLES = ['london_02.jpg', 'uk_trafalgar_square.jpg', 'london_01.jpg', 'uk_radcliffe_camera.jpg', 'uk_kings_college.jpg',
           'uk_eilean_donan.jpg', 'uk_durdle_door.jpg', 'uk_buckingham_palace.jpg', 'uk_london_bus.jpg', 'london_03.jpg',
           'building_03.jpg', 'building_09.jpg', 'street_04.jpg', 'animal_04.jpg', 'person_07.jpg']
OLD_SAMPLES = ['old_london_tower_bridge.jpg', 'old_istanbul_blue_mosque.jpg', 'old_10.jpg', 'old_cairo_street.jpg',
               'old_norwich_street.jpg', 'old_05.jpg', 'old_paris_street_paver.jpg', 'old_06.jpg']

# our own font first, then common system fonts, then Pillow's built-in font
FONT_CHOICES = [os.path.join(FONT_DIR, 'PlayfairDisplay-Italic-Variable.ttf'),
                r'C:\Windows\Fonts\georgiai.ttf',
                '/System/Library/Fonts/Supplemental/Georgia Italic.ttf',
                '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf']


def get_font(size):
    for path in FONT_CHOICES:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                pass
    return ImageFont.load_default(size)


def make_favicon():
    path = os.path.join(TEMP_DIR, 'favicon.png')
    if not os.path.exists(path):
        os.makedirs(TEMP_DIR, exist_ok=True)
        image = Image.open(os.path.join(STYLES_DIR, 'persian', 'tile_05.jpg')).convert('RGB')
        side = min(image.size) // 2
        left = (image.size[0] - side) // 2
        top = (image.size[1] - side) // 2
        image.crop((left, top, left + side, top + side)).resize((64, 64)).save(path)
    return path


def font_face(name, file, weight='normal', style='normal'):
    path = os.path.join(FONT_DIR, file)
    if not os.path.exists(path):
        return ''
    with open(path, 'rb') as f:
        data = base64.b64encode(f.read()).decode()
    return ('@font-face { font-family: "' + name + '"; src: url(data:font/ttf;base64,' + data + ') format("truetype");'
            ' font-weight: ' + weight + '; font-style: ' + style + '; font-display: swap; }\n')


def style_path(number):
    return os.path.join(STYLES_DIR, STYLES[number][0])


def thumb(path, size=320):
    folder = os.path.join(TEMP_DIR, 'thumbs')
    os.makedirs(folder, exist_ok=True)
    name = os.path.relpath(path, PROJECT_DIR).replace(os.sep, '_')
    small = os.path.join(folder, name)
    if not os.path.exists(small):
        image = Image.open(path).convert('RGB')
        image.thumbnail((size, size))
        image.save(small, quality=85)
    return small


def styles_in(category):
    numbers = []
    for i in range(len(STYLES)):
        if STYLES[i][5] == category:
            numbers.append(i)
    return numbers


def to_base64(image, size, quality=85):
    image = image.copy()
    image.thumbnail(size)
    buffer = io.BytesIO()
    image.convert('RGB').save(buffer, format='JPEG', quality=quality)
    return 'data:image/jpeg;base64,' + base64.b64encode(buffer.getvalue()).decode()


def shrink(image, max_size=720):
    width, height = image.size
    scale = max_size / max(width, height)
    if scale < 1:
        image = image.resize((int(width * scale), int(height * scale)))
    return image


def prepare(image, lang):
    # transparent parts become white (not black)
    if image.mode in ('RGBA', 'LA', 'P'):
        image = image.convert('RGBA')
        white = Image.new('RGBA', image.size, (255, 255, 255, 255))
        image = Image.alpha_composite(white, image)
    image = shrink(image.convert('RGB'))
    width, height = image.size
    # the networks need at least ~128 px on the short side
    if min(width, height) < 128:
        scale = 128 / min(width, height)
        width = round(width * scale)
        height = round(height * scale)
        if max(width, height) > 2000:
            raise gr.Error(tr('bad_shape', lang))
        image = image.resize((width, height), Image.LANCZOS)
    return image


# ---------- small HTML pieces ----------

MARQUEE = []
for number in [0, 15, 19, 7, 22, 25, 12, 16, 29, 4, 20, 18, 23, 26, 2, 30]:
    MARQUEE.append(to_base64(Image.open(style_path(number)), (400, 170), 80))


def hero(lang):
    pictures = ''
    for picture in MARQUEE + MARQUEE:
        pictures += '<img src="' + picture + '">'
    direction = 'rtl' if lang in RTL_LANGUAGES else 'ltr'
    html = '<div class="hero ' + direction + '"><div class="hero-text">'
    html += '<div class="kicker">' + tr('kicker', lang) + '</div>'
    html += '<h1>' + tr('title', lang) + '</h1>'
    html += '<p>' + tr('subtitle', lang) + '</p></div>'
    html += '<div class="marquee"><div class="track">' + pictures + '</div></div></div>'
    return html


def step(number, key, lang):
    return '<div class="step"><span>' + str(number) + '</span>' + tr(key, lang) + '</div>'


def museum_label(number, lang):
    path, title, artist, date, story, category = STYLES[number]
    picture = to_base64(Image.open(style_path(number)), (240, 240))
    html = '<div class="label-card"><img src="' + picture + '"><div>'
    html += '<div class="label-kicker">' + tr('chosen', lang) + ' · ' + pick(CATEGORIES[category], lang) + '</div>'
    html += '<div class="label-title">' + title + '</div>'
    html += '<div class="label-artist">' + artist + ', ' + date + '</div>'
    html += '<div class="label-story">' + pick(STORIES[story], lang) + '</div></div></div>'
    return html


def room_card(lang, kicker, title, story):
    return ('<div class="room"><div class="label-kicker">' + tr(kicker, lang) + '</div><div class="label-title">'
            + tr(title, lang) + '</div><div class="label-story">' + tr(story, lang) + '</div></div>')


def compare(before, after, left_key, right_key):
    # two pictures on top of each other; the range input moves the line between them
    after_data = to_base64(after, (1000, 1000), 90)
    before_data = to_base64(before, (1000, 1000), 90)
    views = {}
    for name, lang in LANGUAGES:
        html = '<div class="compare-box" dir="ltr"><div class="compare">'
        html += '<img src="' + after_data + '"><img class="before" src="' + before_data + '">'
        html += '<div class="line"></div><span class="tag left">' + tr(left_key, lang) + '</span>'
        html += '<span class="tag right">' + tr(right_key, lang) + '</span>'
        html += '<input type="range" min="0" max="100" value="50" step="0.5" aria-label="compare" '
        html += 'oninput="this.parentNode.style.setProperty(\'--pos\', this.value + \'%\')"></div></div>'
        views[lang] = html
    return views


def placeholder(key, lang):
    return '<div class="placeholder"><div class="frame">🖼</div><p>' + tr(key, lang) + '</p></div>'


def bar(label, value):
    percent = int(max(0, min(1, value)) * 100)
    html = '<div class="c-row"><span>' + label + '</span><b>' + str(percent) + '%</b></div>'
    html += '<div class="c-bar"><div style="width:' + str(percent) + '%"></div></div>'
    return html


def curator_note(scores, seconds, lang):
    html = '<div class="curator"><div class="c-title">' + tr('curator', lang) + '</div>'
    html += bar(tr('outlines', lang), scores['edges'])
    html += bar(tr('objects', lang), scores['objects_kept'])
    html += bar(tr('looks', lang), 1 - scores['lpips'])
    html += bar(tr('reached', lang), scores['style_progress'])
    if scores['objects_added'] == 0:
        html += '<div class="c-badge">' + tr('nothing_invented', lang) + '</div>'
    else:
        html += '<div class="c-badge bad">' + str(int(scores['objects_added'])) + ' ' + tr('invented', lang) + '</div>'
    html += '<div class="c-time">' + tr('painted_in', lang).replace('{s}', str(round(seconds, 2))) + '</div></div>'
    return html


def light_change(before, after):
    # the light (L) channel must not change when only colour is added
    l1 = cv2.cvtColor(np.array(before.convert('RGB')), cv2.COLOR_RGB2LAB)[:, :, 0].astype(np.float32)
    l2 = cv2.cvtColor(np.array(after.convert('RGB')), cv2.COLOR_RGB2LAB)[:, :, 0].astype(np.float32)
    return float(np.mean(np.abs(l1 - l2))) / 255 * 100


def restore_note(photo, result, what, seconds, cleaned, repair, lang, style_title=''):
    before = float(np.array(photo.convert('L'), dtype=np.float32).std())
    after = float(np.array(result.convert('L'), dtype=np.float32).std())
    html = '<div class="curator"><div class="c-title">' + tr('restorer', lang) + '</div>'
    html += bar(tr('contrast_before', lang), before / 80)
    html += bar(tr('contrast_after', lang), after / 80)
    if repair:
        html += '<div class="c-badge">' + tr('cracks_done', lang) + '</div> '
    if what == 'colour':
        change = light_change(cleaned, result)
        html += bar(tr('shapes_kept', lang), 1 - change / 10)
        html += '<div class="c-badge">' + tr('only_colour', lang) + ' (' + str(round(change, 2)) + ' / 100)</div>'
        html += '<div class="c-badge bad">' + tr('guess', lang) + '</div>'
    elif what == 'own':
        html += '<div class="c-badge">' + tr('own_colours', lang) + '</div>'
    elif what == 'paint':
        html += '<div class="c-badge">' + tr('cleaned_painted', lang) + ' ' + style_title + '</div>'
    else:
        html += '<div class="c-badge">' + tr('only_cleaned', lang) + '</div>'
    html += '<div class="c-time">' + tr('done_in', lang).replace('{s}', str(round(seconds, 2))) + '</div></div>'
    return html


# ---------- the work ----------

def fit_caption(draw, text, width):
    # smaller font for long names; cut the end only if it still does not fit
    for size in [30, 27, 24, 21, 18]:
        font = get_font(size)
        if draw.textlength(text, font=font) <= width:
            return text, font
    while len(text) > 3 and draw.textlength(text + '...', font=font) > width:
        text = text[:-1]
    return text + '...', font


def make_polaroid(painting, caption):
    # the whole painting is kept (no crop), so nothing is lost
    picture = painting.copy()
    picture.thumbnail((600, 720))
    width, height = picture.size
    card = Image.new('RGB', (680, height + 200), (250, 246, 238))
    card.paste(picture, ((680 - width) // 2, 40))
    draw = ImageDraw.Draw(card)
    text, font = fit_caption(draw, caption, 590)
    draw.text((45, height + 65), text, font=font, fill=(40, 34, 50))
    today = datetime.date.today().strftime('%d %B %Y')
    draw.text((45, height + 125), 'Heritage Museum  -  ' + today, font=get_font(20), fill=(130, 110, 95))
    return card


def save_for_download(image):
    os.makedirs(TEMP_DIR, exist_ok=True)
    path = os.path.join(TEMP_DIR, 'heritage_souvenir.png')
    image.save(path)
    return path


def paint(photo, style_img, alpha, protect):
    full = adain.stylize(photo, style_img, alpha=alpha)
    if not protect:
        return full
    light = adain.stylize(photo, style_img, alpha=alpha * 0.5)
    mask = cv2.GaussianBlur(get_person_mask(photo), (21, 21), 0)
    mask = np.dstack([mask, mask, mask])
    result = mask * np.array(light, dtype=np.float32) + (1 - mask) * np.array(full, dtype=np.float32)
    return Image.fromarray(result.astype(np.uint8))


def run_gallery(photo, number, alpha, protect, lang, chosen):
    # a sample clicked a moment ago may not be in the photo box yet
    if photo is None and chosen:
        photo = Image.open(chosen)
    if photo is None:
        raise gr.Error(tr('need_photo', lang))
    photo = prepare(photo, lang)
    style_img = load_image(style_path(number))
    start = time.time()
    painting = paint(photo, style_img, alpha, protect)
    seconds = time.time() - start
    scores = evaluate(photo, style_img, painting)
    polaroid = make_polaroid(painting, 'after ' + STYLES[number][1])
    views = compare(photo, painting, 'photo', 'painting')
    notes = {}
    for name, code in LANGUAGES:
        notes[code] = curator_note(scores, seconds, code)
    souvenir = gr.update(value=polaroid, visible=True)
    done = {'view': views, 'note': notes}
    return views[lang], notes[lang], souvenir, gr.update(value=save_for_download(polaroid), visible=True), done


def run_old(photo, mode, number, alpha, colour_strength, repair, lang, chosen):
    if photo is None and chosen:
        photo = Image.open(chosen)
    if photo is None:
        raise gr.Error(tr('need_photo', lang))
    photo = prepare(photo, lang)
    start = time.time()
    source = photo
    if repair:
        # cracks first: denoising and CLAHE would spread them
        source = restore.remove_cracks(photo)
    coloured = restore.has_colour(photo)
    if coloured:
        result = restore.restore_colour(source)
    else:
        result = restore.restore(source)
    cleaned = result
    what = ''
    caption = 'restored'
    if mode == 'colorize' and coloured:
        what = 'own'
        caption = 'restored, with its own colours'
    if mode == 'colorize' and not coloured:
        result = colorize.colorize(result, strength=colour_strength)
        what = 'colour'
        caption = 'restored and colorized'
    if mode == 'paint':
        result = adain.stylize(result, load_image(style_path(number)), alpha=alpha)
        what = 'paint'
        caption = 'brought to life, after ' + STYLES[number][1]
    seconds = time.time() - start
    polaroid = make_polaroid(result, caption)
    notes = {}
    for name, code in LANGUAGES:
        notes[code] = restore_note(photo, result, what, seconds, cleaned, repair, code, STYLES[number][1])
    views = compare(photo, result, 'before', 'after')
    souvenir = gr.update(value=polaroid, visible=True)
    done = {'view': views, 'note': notes}
    return views[lang], notes[lang], souvenir, gr.update(value=save_for_download(polaroid), visible=True), done


LIVE_STYLES = {}


def run_live(frame, number):
    if frame is None:
        return None
    if number not in LIVE_STYLES:
        LIVE_STYLES[number] = load_image(style_path(number))
    frame = Image.fromarray(frame).convert('RGB')
    frame.thumbnail((480, 480))
    return adain.stylize(frame, LIVE_STYLES[number], alpha=0.8)


# ---------- events ----------

def wall_for(category):
    pictures = []
    for number in styles_in(category):
        pictures.append((thumb(style_path(number)), STYLES[number][1]))
    return pictures


def pick_category(category, lang):
    numbers = styles_in(category)
    return gr.update(value=wall_for(category), selected_index=0), numbers[0], museum_label(numbers[0], lang)


def pick_style(category, lang, evt: gr.SelectData):
    number = styles_in(category)[evt.index]
    return number, museum_label(number, lang)


def pick_sample(evt: gr.SelectData):
    path = os.path.join(CONTENT_DIR, SAMPLES[evt.index])
    return shrink(Image.open(path).convert('RGB')), path


def pick_old_sample(evt: gr.SelectData):
    path = os.path.join(OLD_DIR, OLD_SAMPLES[evt.index])
    return shrink(Image.open(path).convert('RGB')), path


def show_options(mode):
    painting = mode == 'paint'
    return gr.update(visible=painting), gr.update(visible=painting), gr.update(visible=mode == 'colorize')


def category_choices(lang):
    choices = []
    for key in CATEGORIES:
        choices.append((pick(CATEGORIES[key], lang), key))
    return choices


def mode_choices(lang):
    return [(tr('mode_restore', lang), 'restore'), (tr('mode_colorize', lang), 'colorize'), (tr('mode_paint', lang), 'paint')]


def style_choices(lang):
    choices = []
    for i in range(len(STYLES)):
        choices.append((STYLES[i][1] + '  ·  ' + pick(CATEGORIES[STYLES[i][5]], lang), i))
    return choices


def result_in(done, part, key, lang):
    # before any result: the placeholder (and no note)
    if not done:
        if part == 'view':
            return placeholder(key, lang)
        return ''
    return done[part][lang]


def change_language(lang, number, done, old_done):
    return [
        lang,
        hero(lang),
        gr.update(label=tr('tab_gallery', lang)),
        gr.update(label=tr('tab_old', lang)),
        gr.update(label=tr('tab_live', lang)),
        step(1, 'step_style', lang),
        gr.update(choices=category_choices(lang)),
        museum_label(number, lang),
        step(2, 'step_photo', lang),
        gr.update(label=tr('photo_label', lang)),
        '<div class="hint">' + tr('samples', lang) + '</div>',
        gr.update(label=tr('strength', lang)),
        gr.update(label=tr('protect', lang)),
        gr.update(value=tr('paint', lang)),
        step(3, 'step_result', lang),
        result_in(done, 'view', 'wait_paint', lang),
        result_in(done, 'note', '', lang),
        gr.update(label=tr('souvenir', lang)),
        gr.update(value=tr('download', lang)),
        room_card(lang, 'old_kicker', 'old_title', 'old_story'),
        step(1, 'step_old', lang),
        gr.update(label=tr('photo_label', lang)),
        '<div class="hint">' + tr('old_samples', lang) + '</div>',
        step(2, 'step_what', lang),
        gr.update(label=tr('repair', lang)),
        gr.update(choices=mode_choices(lang)),
        gr.update(label=tr('colour_strength', lang)),
        gr.update(label=tr('paint_like', lang), choices=style_choices(lang)),
        gr.update(label=tr('strength', lang)),
        gr.update(value=tr('bring', lang)),
        step(3, 'step_before_after', lang),
        result_in(old_done, 'view', 'wait_old', lang),
        result_in(old_done, 'note', '', lang),
        gr.update(label=tr('souvenir', lang)),
        gr.update(value=tr('download', lang)),
        room_card(lang, 'live_kicker', 'live_title', 'live_story'),
        gr.update(label=tr('style', lang), choices=style_choices(lang)),
        gr.update(label=tr('webcam', lang)),
        gr.update(label=tr('live_painting', lang)),
    ]


# ---------- look ----------

theme = gr.themes.Soft(primary_hue='amber', neutral_hue='stone',
                       font=['Vazirmatn', 'Segoe UI', 'Helvetica Neue', 'Arial', 'sans-serif'],
                       font_mono=['Consolas', 'Menlo', 'monospace'])
theme = theme.set(
    body_background_fill='transparent',
    body_text_color='#2a2233',
    body_text_color_subdued='#6b5e55',
    block_background_fill='rgba(255, 252, 246, 0.78)',
    block_border_color='rgba(160, 120, 70, 0.25)',
    block_border_width='1px',
    block_radius='18px',
    block_shadow='0 10px 30px rgba(80, 50, 20, 0.10)',
    block_label_background_fill='rgba(255, 248, 235, 0.9)',
    block_label_text_color='#7a4b1e',
    block_title_text_color='#7a4b1e',
    input_background_fill='rgba(255, 255, 255, 0.85)',
    background_fill_primary='rgba(255, 252, 246, 0.78)',
    background_fill_secondary='rgba(250, 242, 228, 0.85)',
    border_color_primary='rgba(160, 120, 70, 0.25)',
    button_primary_background_fill='linear-gradient(120deg, #c2410c, #d97706 45%, #1d4e89)',
    button_primary_background_fill_hover='linear-gradient(120deg, #b13a0a, #c96a05 45%, #163f72)',
    button_primary_text_color='#ffffff',
    button_secondary_background_fill='rgba(255, 248, 235, 0.95)',
    button_secondary_text_color='#7a4b1e',
    color_accent='#d97706',
    slider_color='#d97706',
    checkbox_background_color_selected='#d97706',
)

GIRIH = ("url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='80' height='80' viewBox='0 0 80 80'%3E"
         "%3Cg fill='none' stroke='%23a0682a' stroke-opacity='0.09' stroke-width='1.2'%3E"
         "%3Cpath d='M40 4 L52 28 L76 40 L52 52 L40 76 L28 52 L4 40 L28 28 Z'/%3E"
         "%3Ccircle cx='40' cy='40' r='10'/%3E%3Cpath d='M0 0 L12 12 M80 0 L68 12 M0 80 L12 68 M80 80 L68 68'/%3E%3C/g%3E%3C/svg%3E\")")

CSS = (font_face('Vazirmatn', 'Vazirmatn-Regular.ttf') + font_face('Vazirmatn', 'Vazirmatn-Bold.ttf', 'bold')
       + font_face('Playfair', 'PlayfairDisplay-Variable.ttf', '400 900')
       + font_face('Playfair', 'PlayfairDisplay-Italic-Variable.ttf', '400 900', 'italic') + '''
body, gradio-app { background: #f6eedf !important; }
body::before { content: ''; position: fixed; inset: -25%; z-index: 0; pointer-events: none;
  background:
    radial-gradient(circle at 18% 22%, rgba(29, 78, 137, 0.20), transparent 32%),
    radial-gradient(circle at 82% 12%, rgba(217, 119, 6, 0.24), transparent 30%),
    radial-gradient(circle at 75% 78%, rgba(194, 65, 12, 0.16), transparent 34%),
    radial-gradient(circle at 12% 85%, rgba(13, 148, 136, 0.18), transparent 32%);
  animation: drift 30s ease-in-out infinite alternate; }
body::after { content: ''; position: fixed; inset: 0; z-index: 0; pointer-events: none; background-image: ''' + GIRIH + '''; }
@keyframes drift { 0% { transform: translate(0, 0) rotate(0deg); } 50% { transform: translate(4%, -3%) rotate(6deg); }
                   100% { transform: translate(-3%, 4%) rotate(-4deg); } }
.gradio-container { max-width: 1320px !important; margin: 0 auto !important; position: relative; z-index: 1; background: transparent !important; }
.hero { position: relative; border-radius: 24px; overflow: hidden; padding: 30px 34px 0; color: #fff;
        background: linear-gradient(120deg, #1d2f5f 0%, #3b2a5e 45%, #8a3b1d 100%); box-shadow: 0 22px 50px rgba(60, 30, 10, 0.25); }
.hero-text { position: relative; z-index: 2; max-width: 760px; }
.hero .kicker { letter-spacing: 3px; text-transform: uppercase; font-size: 12px; color: #fcd59a; }
.hero h1 { font-family: Playfair, Vazirmatn, Georgia, 'Times New Roman', serif; font-weight: 700; font-size: 52px; line-height: 1.05;
           margin: 6px 0 8px; color: #fff4dc !important; }
.hero p { font-size: 16px; line-height: 1.6; color: #f3e6d4 !important; margin: 0 0 20px; }
.marquee { overflow: hidden; margin: 0 -34px; padding: 14px 0 18px; background: rgba(0, 0, 0, 0.18); }
.track { display: flex; gap: 14px; width: max-content; animation: slide 70s linear infinite; }
.track img { height: 120px; border-radius: 10px; border: 3px solid rgba(255, 236, 200, 0.85); box-shadow: 0 8px 18px rgba(0, 0, 0, 0.35); }
.marquee:hover .track { animation-play-state: paused; }
.hero, .marquee { contain: inline-size; }
@media (max-width: 640px) {
  .hero { padding: 20px 18px 0; }
  .hero h1 { font-size: 34px; }
  .hero p { font-size: 14px; }
  .marquee { margin: 0 -18px; }
  .track img { height: 80px; }
}
@keyframes slide { from { transform: translateX(0); } to { transform: translateX(-50%); } }
.gradio-container:has(.hero.rtl) { direction: rtl; }
.gradio-container:has(.hero.rtl) .track { animation-name: slide-rtl; }
.gradio-container:has(.hero.rtl) .hero-text { margin-left: auto; text-align: right; direction: rtl; }
.gradio-container:has(.hero.rtl) .room, .gradio-container:has(.hero.rtl) .label-card, .gradio-container:has(.hero.rtl) .curator, .gradio-container:has(.hero.rtl) .hint, .gradio-container:has(.hero.rtl) .c-time { text-align: right; }
.compare-box { display: flex; justify-content: center; padding: 10px; border-radius: 18px; background: rgba(255, 252, 246, 0.8);
                border: 1px solid rgba(160, 120, 70, 0.25); box-shadow: 0 10px 30px rgba(80, 50, 20, 0.10); }
.compare { --pos: 50%; position: relative; display: inline-block; line-height: 0; border-radius: 12px; overflow: hidden; }
.compare img { display: block; max-width: 100%; max-height: 470px; user-select: none; pointer-events: none; }
.compare img.before { position: absolute; top: 0; left: 0; width: 100%; height: 100%; clip-path: inset(0 calc(100% - var(--pos)) 0 0); }
.compare .line { position: absolute; top: 0; bottom: 0; left: var(--pos); width: 3px; margin-left: -1.5px; background: #fff;
                 box-shadow: 0 0 8px rgba(0, 0, 0, 0.5); pointer-events: none; }
.compare .line::after { content: '‹ ›'; position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%);
                        width: 38px; height: 38px; border-radius: 50%; background: #d97706; color: #fff; font: bold 18px/36px sans-serif;
                        text-align: center; box-shadow: 0 4px 12px rgba(0, 0, 0, 0.35); }
.compare .tag { position: absolute; top: 10px; padding: 3px 10px; border-radius: 999px; font: 12px/1.6 Vazirmatn, sans-serif;
                background: rgba(20, 15, 30, 0.6); color: #fff; pointer-events: none; }
.compare .tag.left { left: 10px; }
.compare .tag.right { right: 10px; }
.compare input[type=range] { position: absolute; inset: 0; width: 100%; height: 100%; margin: 0; opacity: 0; cursor: ew-resize; }
#wall .caption-label { display: none; }
.placeholder { min-height: 380px; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 14px;
               border-radius: 18px; border: 2px dashed rgba(180, 120, 50, 0.45); background: rgba(255, 250, 240, 0.6); text-align: center; padding: 20px; }
.placeholder .frame { width: 110px; height: 110px; display: flex; align-items: center; justify-content: center; font-size: 48px;
                      border: 8px solid #c9973f; border-radius: 6px; background: #fffaf0; box-shadow: 0 10px 24px rgba(80, 50, 20, 0.2); }
.placeholder p { margin: 0; color: #7a4b1e; font-size: 15px; max-width: 300px; line-height: 1.6; }
@keyframes slide-rtl { from { transform: translateX(0); } to { transform: translateX(50%); } }
#lang { width: 220px; max-width: 220px; margin: 10px 0 0 0 !important; }
div.form:has(> #lang) { background: transparent !important; border: none !important; box-shadow: none !important;
                        width: 100% !important; align-items: flex-end !important; padding: 0 !important; }
.step { font-family: Playfair, Vazirmatn, Georgia, serif; font-size: 21px; font-weight: 700; color: #7a3410; margin: 4px 0 6px; display: flex; align-items: center; }
.step span { display: inline-flex; align-items: center; justify-content: center; width: 30px; height: 30px; border-radius: 50%;
             background: linear-gradient(135deg, #d97706, #c2410c); color: #fff; font-family: Vazirmatn, sans-serif;
             font-size: 15px; margin-inline-end: 10px; box-shadow: 0 4px 10px rgba(194, 65, 12, 0.35); }
.hint { font-size: 13px; color: #7a6555; margin: 2px 4px; }
#cats .wrap { gap: 6px; }
#cats label { border-radius: 999px !important; padding: 6px 14px !important; border: 1px solid rgba(160, 120, 70, 0.35) !important;
              background: rgba(255, 250, 240, 0.9) !important; transition: all 0.2s; }
#cats label.selected { background: linear-gradient(120deg, #c2410c, #d97706) !important; color: #fff !important; border-color: transparent !important; }
#wall .grid-container, #samples .grid-container, #old_samples .grid-container {
  grid-template-columns: repeat(auto-fill, minmax(86px, 1fr)) !important; grid-auto-rows: 86px !important; }
#samples .grid-container, #old_samples .grid-container { grid-template-columns: repeat(auto-fill, minmax(70px, 1fr)) !important; grid-auto-rows: 70px !important; }
#wall button, #samples button, #old_samples button { border-radius: 12px !important; transition: transform 0.2s, box-shadow 0.2s; }
#wall button:hover, #samples button:hover, #old_samples button:hover { transform: translateY(-3px) scale(1.02); box-shadow: 0 10px 22px rgba(80, 40, 10, 0.25); }
#wall button.selected { outline: 3px solid #d97706 !important; }
.label-card { display: flex; gap: 14px; align-items: center; padding: 12px; border-radius: 16px;
              background: linear-gradient(135deg, rgba(255, 248, 235, 0.95), rgba(252, 236, 210, 0.9)); border: 1px solid rgba(160, 120, 70, 0.3); }
.label-card img { width: 92px; height: 92px; object-fit: cover; border-radius: 8px; border: 3px solid #c9973f; flex-shrink: 0; }
.label-kicker { font-size: 11px; letter-spacing: 2px; text-transform: uppercase; color: #b45309; }
.label-title { font-family: Playfair, Vazirmatn, Georgia, serif; font-style: italic; font-size: 21px; color: #3b1f0e; }
.label-artist { color: #7a6555; font-size: 13px; }
.label-story { color: #4a3a30; font-size: 13px; margin-top: 4px; line-height: 1.55; }
.room { padding: 16px 20px; border-radius: 18px; background: linear-gradient(120deg, rgba(29, 78, 137, 0.10), rgba(217, 119, 6, 0.12));
        border: 1px solid rgba(160, 120, 70, 0.25); }
.curator { padding: 14px 18px; border-radius: 16px; background: rgba(255, 251, 244, 0.95); border: 1px solid rgba(160, 120, 70, 0.3); }
.c-title { font-family: Playfair, Vazirmatn, Georgia, serif; font-style: italic; font-size: 20px; color: #7a3410 !important; }
.c-row { display: flex; justify-content: space-between; font-size: 13px; margin-top: 8px; color: #4a3a30 !important; }
.c-row b { color: #b45309 !important; }
.c-bar { height: 7px; border-radius: 4px; background: rgba(160, 120, 70, 0.18); overflow: hidden; margin-top: 4px; }
.c-bar div { height: 100%; background: linear-gradient(90deg, #0d9488, #d97706, #c2410c); }
.c-badge { display: inline-block; margin-top: 10px; padding: 3px 12px; border-radius: 999px; font-size: 12px; background: #d9f2ee; color: #0f5f57 !important; }
.c-badge.bad { background: #fde4d6; color: #9a3412 !important; }
.c-time { font-size: 12px; color: #7a6555 !important; margin-top: 8px; }
.empty-note { color: #7a6555; font-style: italic; padding: 16px; text-align: center; border: 1px dashed rgba(160, 120, 70, 0.45); border-radius: 14px; }
button.primary { font-size: 17px !important; box-shadow: 0 10px 24px rgba(194, 65, 12, 0.3) !important; }
.tab-wrapper button, button[role=tab] { font-size: 16px !important; font-weight: 600 !important; }
.gradio-container:has(.hero.rtl) .gradio-container, .rtl { font-family: Vazirmatn, Tahoma, sans-serif; }
footer { display: none !important; }
''')

# the design is light only: a browser in dark mode would get white text on light cards
FORCE_LIGHT = '''<script>
const url = new URL(window.location.href);
if (url.searchParams.get('__theme') !== 'light') {
  url.searchParams.set('__theme', 'light');
  window.location.replace(url.href);
}
</script>'''



# ---------- layout ----------

with gr.Blocks(title='Heritage Museum') as demo:
    lang = gr.State('en')
    done = gr.State(None)
    chosen = gr.State(None)
    old_chosen = gr.State(None)
    old_done = gr.State(None)
    hero_html = gr.HTML(hero('en'))
    language = gr.Dropdown(LANGUAGES, value='en', label='🌐 Language', elem_id='lang', min_width=160)

    with gr.Tab(tr('tab_gallery', 'en')) as tab_gallery:
        number = gr.State(0)
        with gr.Row(equal_height=False):
            with gr.Column(scale=4, min_width=300):
                step_style = gr.HTML(step(1, 'step_style', 'en'))
                category = gr.Radio(category_choices('en'), value='persian', show_label=False, elem_id='cats', container=False)
                wall = gr.Gallery(value=wall_for('persian'), columns=4, height=290, allow_preview=False, show_label=False, buttons=[], interactive=False,
                                  object_fit='cover', elem_id='wall', selected_index=0)
                label = gr.HTML(museum_label(0, 'en'))
            with gr.Column(scale=3, min_width=280):
                step_photo = gr.HTML(step(2, 'step_photo', 'en'))
                photo = gr.Image(type='pil', label=tr('photo_label', 'en'), height=250)
                samples_hint = gr.HTML('<div class="hint">' + tr('samples', 'en') + '</div>')
                samples = gr.Gallery(value=[thumb(os.path.join(CONTENT_DIR, name)) for name in SAMPLES], columns=5, height=230,
                                     allow_preview=False, show_label=False, buttons=[], interactive=False, object_fit='cover', elem_id='samples')
                alpha = gr.Slider(0.2, 1, value=0.9, step=0.05, label=tr('strength', 'en'))
                protect = gr.Checkbox(value=True, label=tr('protect', 'en'))
                go = gr.Button(tr('paint', 'en'), variant='primary', size='lg')
            with gr.Column(scale=5, min_width=340):
                step_result = gr.HTML(step(3, 'step_result', 'en'))
                result = gr.HTML(placeholder('wait_paint', 'en'))
                with gr.Row(equal_height=False):
                    with gr.Column(scale=3, min_width=200):
                        note = gr.HTML('')
                    with gr.Column(scale=2, min_width=150):
                        polaroid = gr.Image(label=tr('souvenir', 'en'), height=230, buttons=[], interactive=False, visible=False)
                        download = gr.DownloadButton(tr('download', 'en'), size='sm', visible=False)

    with gr.Tab(tr('tab_old', 'en')) as tab_old:
        old_room = gr.HTML(room_card('en', 'old_kicker', 'old_title', 'old_story'))
        with gr.Row(equal_height=False):
            with gr.Column(scale=4, min_width=300):
                step_old = gr.HTML(step(1, 'step_old', 'en'))
                old_photo = gr.Image(type='pil', label=tr('photo_label', 'en'), height=280)
                old_hint = gr.HTML('<div class="hint">' + tr('old_samples', 'en') + '</div>')
                old_samples = gr.Gallery(value=[thumb(os.path.join(OLD_DIR, name)) for name in OLD_SAMPLES], columns=4, height=170,
                                         allow_preview=False, show_label=False, buttons=[], interactive=False, object_fit='cover', elem_id='old_samples')
                step_what = gr.HTML(step(2, 'step_what', 'en'))
                old_repair = gr.Checkbox(value=False, label=tr('repair', 'en'))
                mode = gr.Radio(mode_choices('en'), value='colorize', show_label=False)
                old_colour = gr.Slider(0, 1, value=1.0, step=0.05, label=tr('colour_strength', 'en'))
                old_style = gr.Dropdown(choices=style_choices('en'), value=0, label=tr('paint_like', 'en'), visible=False)
                old_alpha = gr.Slider(0.2, 1, value=0.8, step=0.05, label=tr('strength', 'en'), visible=False)
                old_go = gr.Button(tr('bring', 'en'), variant='primary', size='lg')
            with gr.Column(scale=6, min_width=340):
                step_ba = gr.HTML(step(3, 'step_before_after', 'en'))
                old_result = gr.HTML(placeholder('wait_old', 'en'))
                with gr.Row(equal_height=False):
                    with gr.Column(scale=3, min_width=200):
                        old_note = gr.HTML('')
                    with gr.Column(scale=2, min_width=150):
                        old_polaroid = gr.Image(label=tr('souvenir', 'en'), height=230, buttons=[], interactive=False, visible=False)
                        old_download = gr.DownloadButton(tr('download', 'en'), size='sm', visible=False)

    with gr.Tab(tr('tab_live', 'en')) as tab_live:
        live_room = gr.HTML(room_card('en', 'live_kicker', 'live_title', 'live_story'))
        live_style = gr.Dropdown(choices=style_choices('en'), value=0, label=tr('style', 'en'))
        with gr.Row():
            cam = gr.Image(sources=['webcam'], streaming=True, label=tr('webcam', 'en'), height=400)
            live_out = gr.Image(label=tr('live_painting', 'en'), height=400)

    category.change(pick_category, inputs=[category, lang], outputs=[wall, number, label])
    wall.select(pick_style, inputs=[category, lang], outputs=[number, label])
    samples.select(pick_sample, outputs=[photo, chosen], queue=False)
    photo.upload(lambda: None, outputs=chosen)
    photo.clear(lambda: None, outputs=chosen)
    go.click(run_gallery, inputs=[photo, number, alpha, protect, lang, chosen], outputs=[result, note, polaroid, download, done])
    old_samples.select(pick_old_sample, outputs=[old_photo, old_chosen], queue=False)
    old_photo.upload(lambda: None, outputs=old_chosen)
    old_photo.clear(lambda: None, outputs=old_chosen)
    mode.change(show_options, inputs=mode, outputs=[old_style, old_alpha, old_colour])
    old_go.click(run_old, inputs=[old_photo, mode, old_style, old_alpha, old_colour, old_repair, lang, old_chosen],
                 outputs=[old_result, old_note, old_polaroid, old_download, old_done])
    cam.stream(run_live, inputs=[cam, live_style], outputs=live_out, stream_every=0.1, time_limit=3600)
    language.change(change_language, inputs=[language, number, done, old_done], outputs=[
        lang, hero_html, tab_gallery, tab_old, tab_live,
        step_style, category, label, step_photo, photo, samples_hint, alpha, protect, go,
        step_result, result, note, polaroid, download,
        old_room, step_old, old_photo, old_hint, step_what, old_repair, mode, old_colour, old_style, old_alpha, old_go,
        step_ba, old_result, old_note, old_polaroid, old_download,
        live_room, live_style, cam, live_out])

if __name__ == '__main__':
    demo.launch(server_name='127.0.0.1', server_port=7860, theme=theme, css=CSS, head=FORCE_LIGHT, favicon_path=make_favicon(), footer_links=[])
