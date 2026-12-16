# tests for evaluate.py, each test prints PASS or FAIL
import adain
from utils import load_image
from evaluate import ssim_score, edge_score, lpips_score, object_check, style_loss, evaluate

content = load_image("data/content/building_01.jpg")
style = load_image("data/styles/western/starry_night.jpg")

# test 1: a picture compared with itself must give exactly 1
score = ssim_score(content, content)
if round(score, 3) == 1.0:
    print("test 1 same picture gives 1: PASS")
else:
    print("test 1 same picture gives 1: FAIL", score)

# test 2: a lighter style must keep more structure than a full style
light = adain.stylize(content, style, alpha=0.3)
strong = adain.stylize(content, style, alpha=1.0)
light_score = ssim_score(content, light)
strong_score = ssim_score(content, strong)
print("ssim light:", round(light_score, 3), " ssim strong:", round(strong_score, 3))
if light_score > strong_score:
    print("test 2 lighter style keeps more: PASS")
else:
    print("test 2 lighter style keeps more: FAIL")


# test 3: edges of a picture compared with itself must give 1
score = edge_score(content, content)
if round(score, 3) == 1.0:
    print("test 3 same picture edges give 1: PASS")
else:
    print("test 3 same picture edges give 1: FAIL", score)

# test 4: a lighter style must keep the lines better than a full style
light_edges = edge_score(content, light)
strong_edges = edge_score(content, strong)
print("edges light:", round(light_edges, 3), " edges strong:", round(strong_edges, 3))
if light_edges > strong_edges:
    print("test 4 lighter style keeps lines: PASS")
else:
    print("test 4 lighter style keeps lines: FAIL")


# test 5: LPIPS of a picture with itself must be 0
distance = lpips_score(content, content)
if round(distance, 3) == 0.0:
    print("test 5 same picture lpips is 0: PASS")
else:
    print("test 5 same picture lpips is 0: FAIL", distance)

# test 6: a lighter style must be closer (smaller lpips) than a full style
light_lpips = lpips_score(content, light)
strong_lpips = lpips_score(content, strong)
print("lpips light:", round(light_lpips, 3), " lpips strong:", round(strong_lpips, 3))
if light_lpips < strong_lpips:
    print("test 6 lighter style is closer: PASS")
else:
    print("test 6 lighter style is closer: FAIL")


# test 7: a picture compared with itself keeps everything and adds nothing
kept, added = object_check(content, content)
if kept == 1.0 and added == 0:
    print("test 7 same picture objects: PASS")
else:
    print("test 7 same picture objects: FAIL", kept, added)

# test 8: on a photo with people, a lighter style must keep at least as many objects
people = load_image("data/content/person_11.jpg")
people_light = adain.stylize(people, style, alpha=0.3)
people_strong = adain.stylize(people, style, alpha=1.0)
kept_light, added_light = object_check(people, people_light)
kept_strong, added_strong = object_check(people, people_strong)
print("objects light:", round(kept_light, 2), added_light, " objects strong:", round(kept_strong, 2), added_strong)
if kept_light >= kept_strong:
    print("test 8 lighter style keeps objects: PASS")
else:
    print("test 8 lighter style keeps objects: FAIL")


# test 9: the painting compared with itself must give 0
loss = style_loss(style, style)
if round(loss, 3) == 0.0:
    print("test 9 same painting style loss is 0: PASS")
else:
    print("test 9 same painting style loss is 0: FAIL", loss)

# test 10: more style = closer to the painting: full < light < no style at all
no_style_loss = style_loss(style, content)
light_style_loss = style_loss(style, light)
strong_style_loss = style_loss(style, strong)
print("style loss photo:", round(no_style_loss), " light:", round(light_style_loss), " strong:", round(strong_style_loss))
if strong_style_loss < light_style_loss and light_style_loss < no_style_loss:
    print("test 10 more style is closer to the painting: PASS")
else:
    print("test 10 more style is closer to the painting: FAIL")


# test 11: evaluate() gives all the numbers, the same as the single functions
results = evaluate(content, style, light)
for name in results:
    print("  ", name, round(results[name], 3))
names = ['ssim', 'edges', 'lpips', 'objects_kept', 'objects_added', 'style_loss', 'style_progress']
missing = []
for name in names:
    if name not in results:
        missing.append(name)
if len(missing) == 0 and results['ssim'] == light_score:
    print("test 11 evaluate gives all numbers: PASS")
else:
    print("test 11 evaluate gives all numbers: FAIL", missing)

# test 12: style progress is between 0 and 1, and bigger for the full style
strong_results = evaluate(content, style, strong)
light_progress = results['style_progress']
strong_progress = strong_results['style_progress']
print("style progress light:", round(light_progress, 3), " strong:", round(strong_progress, 3))
if 0 <= light_progress <= 1 and 0 <= strong_progress <= 1 and strong_progress > light_progress:
    print("test 12 style progress makes sense: PASS")
else:
    print("test 12 style progress makes sense: FAIL")


