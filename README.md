# CT-Hemo-Mask2YOLO — Brain Hemorrhage CT Cohort Splitter & Mask-to-YOLO Annotation Pipeline

[![License: MIT](https://img.shields.io/badge/License-MIT-teal.svg)](LICENSE)
[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)

**CT-Hemo-Mask2YOLO** is a Python CLI and OOP workflow for curating Intracranial Hemorrhage (ICH) brain CT datasets (Intraventricular, Intraparenchymal, Subarachnoid, Epidural, Subdural, and No-Hemorrhage cohorts) and automatically converting binary lesion segmentation masks into normalized **YOLO** detection labels (`class x_center y_center width height`).

> **Free to Use:** Released under the [MIT License](LICENSE) — free to use, modify, and distribute.

---

## Installation

```bash
pip install -e .
```

## Usage

**1. Split paired CT images & masks by hemorrhage subtype CSV:**
```bash
cthemoyolo split \
  --image-src /path/to/data/image \
  --label-src /path/to/data/label \
  --csv /path/to/meta_data/Subdural_single_hemo_df.csv \
  --image-dst /path/to/cohorts/Subdural/image \
  --label-dst /path/to/cohorts/Subdural/label
```

**2. Convert binary segmentation masks to YOLO `.txt` bounding-box annotations:**
```bash
cthemoyolo mask2yolo \
  --mask-dir /path/to/cohorts/Subdural/label \
  --output-dir /path/to/cohorts/Subdural/yolo_labels \
  --class-id 4
```

**3. Inspect dataset image dimensions:**
```bash
cthemoyolo inspect --dir /path/to/data/label
```

## Associated Publication

This workflow was used in the following peer-reviewed study:

- **A Deep Learning-Based Automatic Segmentation and 3D Visualization Technique for Intracranial Hemorrhage Detection Using Computed Tomography Images**, *Diagnostics* 13(15), 2537 (2023) — [MDPI Article](https://www.mdpi.com/2075-4418/13/15/2537)

## License

MIT License — free to use, modify, and redistribute. See [LICENSE](LICENSE).
