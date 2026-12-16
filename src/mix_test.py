import adain
from utils import load_image, save_image


content = load_image('data/content/person_08.jpg')
style1 = load_image('data/styles/persian/miniature_01.jpg')
style2 = load_image('data/styles/western/starry_night.jpg')


# try mixing two styles with different weights
# weight 1 = only miniature, weight 0 = only Van Gogh
for weight in [1.0, 0.75, 0.5, 0.25, 0.0]:
    output = adain.stylize_mix(content, style1, style2, weight=weight)
    save_image(output, 'results/mix_test/mix_' + str(weight) + '.png')
    print('saved weight', weight)