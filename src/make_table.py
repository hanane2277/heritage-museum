# make_table.py - average numbers from all_results.csv, as tables for the slides
import csv

CSV_PATH = 'results/evaluation/all_results.csv'
TABLE_PATH = 'results/evaluation/summary.md'
NUMBERS = ['seconds', 'ssim', 'edges', 'lpips', 'objects_kept', 'objects_added', 'style_progress']
METHODS = ['adain', 'region', 'gatys']


def read_rows():
    rows = []
    with open(CSV_PATH, encoding='utf8') as file:
        for row in csv.DictReader(file):
            rows.append(row)
    return rows


# only the rows of one method, and only for some photos
def pick(rows, method, photos):
    selected = []
    for row in rows:
        if row['method'] == method and row['photo'] in photos:
            selected.append(row)
    return selected


# one line of the table: the average of each number
def average_line(name, rows):
    line = '| ' + name + ' | ' + str(len(rows)) + ' |'
    for key in NUMBERS:
        total = 0
        for row in rows:
            total = total + float(row[key])
        average = total / len(rows)
        line = line + ' ' + str(round(average, 3)) + ' |'
    return line


def make_table(title, rows, photos):
    lines = ['', '### ' + title, '']
    header = '| method | outputs |'
    border = '|---|---|'
    for key in NUMBERS:
        header = header + ' ' + key + ' |'
        border = border + '---|'
    lines.append(header)
    lines.append(border)
    for method in METHODS:
        selected = pick(rows, method, photos)
        if len(selected) > 0:
            lines.append(average_line(method, selected))
    return lines


rows = read_rows()

# three lists of photos: all of them, the ones Gatys also did, and the ones with people
all_photos = []
gatys_photos = []
people_photos = []
for row in rows:
    all_photos.append(row['photo'])
    if row['method'] == 'gatys':
        gatys_photos.append(row['photo'])
    if row['group'] == 'person' or row['group'] == 'street':
        people_photos.append(row['photo'])

lines = ['# Evaluation results (' + str(len(rows)) + ' outputs)']
lines = lines + make_table('1. All 50 photos', rows, all_photos)
lines = lines + make_table('2. Only the 10 photos that Gatys also did (fair comparison)', rows, gatys_photos)
lines = lines + make_table('3. Only photos with people (person + street): does region help?', rows, people_photos)

for line in lines:
    print(line)
with open(TABLE_PATH, 'w', encoding='utf8') as file:
    for line in lines:
        file.write(line + '\n')