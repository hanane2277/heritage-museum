# Evaluation results (330 outputs)

### 1. All 50 photos

| method | outputs | seconds | ssim | edges | lpips | objects_kept | objects_added | style_progress |
|---|---|---|---|---|---|---|---|---|
| adain | 150 | 0.065 | 0.166 | 0.53 | 0.578 | 0.552 | 0.073 | 0.682 |
| region | 150 | 0.157 | 0.175 | 0.534 | 0.566 | 0.588 | 0.08 | 0.672 |
| gatys | 30 | 16.62 | 0.39 | 0.455 | 0.622 | 0.326 | 0.2 | 0.99 |

### 2. Only the 10 photos that Gatys also did (fair comparison)

| method | outputs | seconds | ssim | edges | lpips | objects_kept | objects_added | style_progress |
|---|---|---|---|---|---|---|---|---|
| adain | 30 | 0.093 | 0.156 | 0.473 | 0.587 | 0.317 | 0.167 | 0.692 |
| region | 30 | 0.158 | 0.163 | 0.476 | 0.579 | 0.367 | 0.167 | 0.689 |
| gatys | 30 | 16.62 | 0.39 | 0.455 | 0.622 | 0.326 | 0.2 | 0.99 |

### 3. Only photos with people (person + street): does region help?

| method | outputs | seconds | ssim | edges | lpips | objects_kept | objects_added | style_progress |
|---|---|---|---|---|---|---|---|---|
| adain | 66 | 0.056 | 0.174 | 0.526 | 0.553 | 0.527 | 0.015 | 0.694 |
| region | 66 | 0.156 | 0.193 | 0.534 | 0.527 | 0.609 | 0.03 | 0.672 |
| gatys | 12 | 15.648 | 0.369 | 0.423 | 0.639 | 0.308 | 0.083 | 0.989 |
