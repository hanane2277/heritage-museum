# look at the person mask that YOLO makes
import numpy as np
from PIL import Image
from region_style import get_person_mask
from utils import load_image, save_image
import adain
from region_style import stylize_regions


for name in ['person_08.jpg', 'street_08.jpg']:
    image = load_image('data/content/' + name)
    mask = get_person_mask(image)
    percent = mask.mean()*100
    print(name, 'person area:', round(percent, 1), '%')

    # 0 and 1 are too dark to see, so we turn 1 into 255 (white)
    mask_image = Image.fromarray((mask * 255).astype(np.uint8))
    save_image(mask_image, "results/region_test/mask_" + name)   


# compare: full style on everything vs. lighter style on the person
content = load_image("data/content/person_08.jpg")
miniature = load_image("data/styles/persian/miniature_01.jpg")
van_gogh = load_image("data/styles/western/starry_night.jpg")

before = adain.stylize(content, van_gogh)
after = stylize_regions(content, miniature, van_gogh, person_alpha=0.5, background_alpha=1.0)
save_image(before, "results/region_test/before_full_style.png")
save_image(after, "results/region_test/after_region_style.png")
print("saved before and after")