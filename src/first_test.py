import time
import adain
import gatys
from utils import load_image, save_image

content = load_image('data/content/street_08.jpg')
style = load_image('data/styles/western/starry_night.jpg')

for alpha in [1.0, 0.5, 0.0]:
    start = time.time()
    output = adain.stylize(content, style, alpha=alpha)
    seconds = time.time() - start
    print("AdaIN alpha", alpha, "took", round(seconds, 2), "seconds")
    save_image(output, "results/first_test/adain_alpha_" + str(alpha) + ".png")

start = time.time()
output = gatys.stylize(content, style)
seconds = time.time() -  start
print("Gatys took", round(seconds, 2), "seconds")
save_image(output, "results/first_test/gatys.png")