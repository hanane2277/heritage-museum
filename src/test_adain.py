import numpy as np
import adain 
from utils import load_image

content = load_image('data/content/street_08.jpg')
style = load_image('data/styles/western/starry_night.jpg')


output = adain.stylize(content, style, alpha=0.5)
if output.size == content.size:
    print('test 1 same size: Pass')
else:
    print('test 1 same size: Fail', content.size, output.size)


odd_photo = content.resize((500, 341))
output = adain.stylize(odd_photo, style)
if output.size == (500, 341):
    print('test 2 odd size: Pass')
else:
    print('test 2 odd size: Fail', output.size)


output1 = np.array(adain.stylize(content, style))
output2 = np.array(adain.stylize(content, style))
if np.array_equal(output1, output2):
    print('test 3 same result: Pass')
else:
    print('test 3 same result: Fail')


gray_photo = content.convert("L")
try:
    output = adain.stylize(gray_photo, style)
    print('test 4 black and white photo: Pass')
except Exception as error:
    print('test 4 black and white photo: Fail', error)
    