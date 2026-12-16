# Heritage Museum — A Heritage Brought Back to Life

**iWISE 2026, Challenge 1 (Neural Style Transfer).**
A visitor gives a photo and gets it back painted like a Persian miniature, a tile of Isfahan, a Persian carpet,
a Turner, a Botticelli, an Egyptian tomb painting or a Van Gogh, while the people, buildings and objects of the
photo stay recognisable. Old photos (Qajar Iran, London, Istanbul, Cairo, Paris) are repaired, rebuilt,
coloured and brought back to life.

**To start: clone or download this repository (Code → Download ZIP, then extract it), then double-click `start.bat` (Windows) or `start.command` (macOS), or run `./start.sh` (Linux).**
The first start installs everything by itself; later starts open the app directly.
A 5-page overview with screenshots: [`docs/report/Heritage_Museum_Report.pdf`](docs/report/Heritage_Museum_Report.pdf).

![The Gallery: a photo of Big Ben painted in the style of the Sheikh Lotfollah Mosque tiles](docs/screenshots/gallery.jpg)

Everything runs locally on a laptop (NVIDIA RTX 4050, 6 GB). No photo is sent to the internet.

---

## What it does

| Part | Method | File |
|---|---|---|
| Classic style transfer (the reference) | Gatys et al. 2016, optimisation with VGG19, content loss + Gram style loss | `src/gatys.py` |
| Fast style transfer for any style | AdaIN (Huang & Belongie 2017), pretrained encoder/decoder | `src/adain.py` |
| Style strength and style mixing | `alpha` slider, mixing two styles in AdaIN feature space | `src/adain.py` |
| Region-aware style (people kept clearer) | YOLO26s-seg person masks, lighter style on people | `src/region_style.py` |
| Old photo restoration | gray + denoise + CLAHE; colour photos keep their own colours | `src/restore.py` |
| Crack repair | top-hat (finds thin bright cracks) + inpainting | `src/restore.py` |
| Colorization of black-and-white photos | DDColor-tiny (Kang et al., ICCV 2023), ONNX | `src/colorize.py` |
| Live webcam painting for Zoom/Meet | AdaIN per frame, flicker smoothing, face protection, OBS virtual camera | `src/webcam.py` |
| Evaluation (content, style, hallucination, speed) | SSIM, edge F1, LPIPS, YOLO objects kept/added, Gram style progress | `src/evaluate.py` |
| The app | Gradio: Gallery, Old Photos, Live Mirror; English, فارسی, Français | `src/app.py`, `src/texts.py` |

![Old Photos: Tower Bridge (1894) restored and colorized](docs/screenshots/old_photos.jpg)

### Innovations
1. **Heritage styles from many cultures:** 32 styles in 6 rooms: Persian (15: miniature, tile work, carpet), British, Italian, Egyptian & Greek, Japonism & Impressionism, Modern; each with a source and licence (`data/sources.csv`).
2. **Region-aware style transfer** with YOLO segmentation: people stay recognisable.
3. **"Bring heritage back to life" pipeline** for old photos: crack repair → restoration → colorization or painting.
4. **User control:** style strength, style mixing, colour strength.
5. **Live webcam mode** sent to Zoom/Meet as a virtual camera.
6. **Quantitative evaluation** on 50 photos (330 outputs), including a **hallucination check** (objects lost or added).
7. **Museum kiosk scenario:** curator's note with the scores, a before/after slider and a downloadable "instant photo".
8. **Multilingual UI:** English, Persian (right-to-left) and French; a new language is one block in `src/texts.py`.

---

## Results (330 outputs, 50 test photos × 3 styles)

| method | seconds / image | SSIM ↑ | edges ↑ | LPIPS ↓ | objects kept ↑ | objects added ↓ | style progress ↑ |
|---|---|---|---|---|---|---|---|
| AdaIN | **0.065** | 0.166 | 0.53 | 0.578 | 0.552 | 0.073 | 0.682 |
| AdaIN + region | 0.157 | 0.175 | 0.534 | 0.566 | **0.588** | 0.08 | 0.672 |
| Gatys (30 outputs) | 16.6 | **0.39** | 0.455 | 0.622 | 0.326 | 0.2 | (0.99)* |

\* Gatys minimises the same Gram loss, so its style progress is not a fair comparison.
On photos with people, region-aware styling raises objects kept from 0.527 to 0.609.
Full tables: `results/evaluation/summary.md`. All rows: `results/evaluation/all_results.csv`.

Old photos: colorization changes the light (L) channel by only 0.77 / 100 (no shapes are invented);
a crack drawn on purpose is reduced from error 118 to 38; DDColor replaced the older Zhang 2016 model,
which painted red patches on unsure areas.

---

## Quick start (Windows, macOS, Linux)

| | Windows | macOS (Apple Silicon) | Linux |
|---|---|---|---|
| Start (the first time it also installs) | double-click `start.bat` | double-click `start.command` | `./start.sh` |

That is all. The browser opens http://127.0.0.1:7860 when the app is ready.
Keep the window open while using the app; close it (or press Ctrl+C) to stop.

Get the code with `git clone`, or with *Code → Download ZIP* and then **extract the whole zip** (right-click → Extract All); the launcher does not work from inside the zip.
On Windows a security message may appear the first time because the file came from the internet:
choose *Run* (or *More info → Run anyway*).

**The first start** needs an internet connection and takes a while (about 2–4 GB):
- it finds **Python 3.12** (on Windows it offers to install it with winget, on macOS with Homebrew;
  on Linux: `sudo apt install python3.12 python3.12-venv`, or download from
  https://www.python.org/downloads/release/python-3128/),
- creates the `venv` inside this folder and installs the packages with the right PyTorch build
  (CUDA if an NVIDIA GPU is found, otherwise CPU; the normal build on macOS),
- downloads the pretrained weights into `models/` (about 1 GB, each file checked with SHA-256).

If you already have the weights, put the `models/` folder here first and
they are not downloaded again. **Later starts** only do a quick check and need no internet.

Other parts of the project use the same launcher with one word after it:

| What | Windows | macOS / Linux |
|---|---|---|
| The app (default) | `start.bat` | `./start.sh` |
| All tests | `start.bat test` | `./start.sh test` |
| Evaluation on the whole dataset + table | `start.bat eval` | `./start.sh eval` |
| Live webcam window (keys 1–9 change the style, q quits) | `start.bat webcam` | `./start.sh webcam` |

Test results: test_adain 4/4, test_evaluate 12/12, test_restore 8/8, test_colorize 5/5 PASS.

Notes:
- Without an NVIDIA GPU everything works but is slower (a few seconds per image instead of a fraction of a second).
- macOS: Apple Silicon (M1 or newer) only; Intel Macs are not supported by current PyTorch.
  If the double-click is blocked ("unidentified developer"), right-click `start.command` → Open.
- For the live webcam in Zoom/Meet, also install **OBS Studio** (it provides the virtual camera).

### Pretrained weights (downloaded by the launcher; not in git)

| File | Folder | Source |
|---|---|---|
| `vgg_normalised.pth`, `decoder.pth` | `models/adain/` | https://github.com/naoto0804/pytorch-AdaIN/releases/tag/v0.0.0 |
| `vgg19-dcbb9e9d.pth` | `models/vgg19/` | https://download.pytorch.org/models/vgg19-dcbb9e9d.pth |
| `yolo26s-seg.pt` | `models/yolo/` | https://github.com/ultralytics/assets/releases/download/v8.4.0/yolo26s-seg.pt |
| `ddcolor_tiny_fp16.onnx` | `models/colorization/` | https://huggingface.co/edgetools/ddcolor |
| `alexnet-owt-7be5be79.pth` (for LPIPS) | `models/torch/hub/checkpoints/` | https://download.pytorch.org/models/alexnet-owt-7be5be79.pth |

---

## Project structure

```
start.bat, start.sh, start.command   one-click launchers (install on the first start, then run)
scripts/    install.py (venv, packages, weights), run.py (app, test, eval, webcam)
src/        all the code (see the table above); texts.py holds every UI text and language;
            small experiment scripts: first_test.py, mix_test.py, region_test.py
assets/     fonts/ (Vazirmatn, Playfair Display, both SIL Open Font Licence)
data/       content/ (60 test photos, 10 of them from Britain),
            styles/ (persian/, british/, italian/, ancient/, western/),
            old_photos/ (Sevruguin and Qajar Iran, London, Istanbul, Cairo, Norwich, Paris)
            sources.csv: title, author, date, licence and link for every image
models/     pretrained weights (not in git)
results/    evaluation/summary.md (result tables), evaluation/all_results.csv (every output)
docs/       report/Heritage_Museum_Report.pdf (5-page overview with screenshots)
```

Notes: `data/styles/persian/illumination_01-03` are not Persian (Mamluk, Ottoman) and are not used by the app,
the webcam or the evaluation. `data/styles/persian/miniature_02` is a photo, also not used.

---

## Team

- **Hanane Mirzaie:** team lead; style transfer core (Gatys, AdaIN, style strength and mixing), evaluation, integration.
- **Fatemeh Jari:** dataset: test photos, heritage styles and historical photos, with sources and licences.
- **Amirali Ghorbani:** alternative models (VGG19 vs other backbones, StyTr2); restoration and colorization models.
- **Taha Hossein Mashayekhi:** application and UX: framework comparison, museum interface, languages, one-click launchers.

## Licences

Style and test images come from Wikimedia Commons and museum open-access collections (public domain,
CC0, CC BY or CC BY-SA; author, licence and link for each file in `data/sources.csv`).
Fonts: Vazirmatn and Playfair Display, SIL Open Font Licence (`assets/fonts/`). Pretrained models keep their own licences
(AdaIN: MIT, DDColor: Apache-2.0, YOLO: AGPL-3.0).
