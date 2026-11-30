# MediSafe: YOLOv8 text-region detection and OCR

An experimental hackathon project that locates ingredient and strength text on medicine packaging, then reads it with pretrained English EasyOCR.

**Status: work in progress.** Some examples work; others miss ingredients, detect brand names or instructions as ingredients, or fail on small/blurred text. This repository documents the implementation and limitations rather than claiming a reliable medicine identifier.

## What was trained

| Component | Work performed |
| --- | --- |
| YOLOv8n | Fine-tuned from `yolov8n.pt` to detect two text-region classes: ingredient and strength. |
| EasyOCR | Pretrained English model used for inference; **no custom OCR training or fine-tuning was performed**. |
| Crop preprocessing | Padded crops, bounded resizing and original-coordinate mapping for OCR. |

Bounding-box labels are detector supervision. They are not character-level OCR training labels. The initial one-class drug-name experiment was superseded by the two-class experiment in this repository.

## Repository contents

- `notebooks/01_yolov8_training.ipynb`: Colab training, checkpoint saving, validation and download.
- `notebooks/02_pretrained_ocr_inference.ipynb`: Colab OCR inference, with optional YOLO crops. This is not an OCR-training notebook.
- `training/`: local dataset validation, training and held-out evaluation commands.
- `ocr/run_ocr.py`: full-image OCR and optional detector-crop OCR, retaining both outputs separately.
- `data/`: YOLO text labels, source filename mapping and fixed split metadata. Original medicine photos are not bundled.
- `reports/`: user-supplied training-curve screenshots, approximate validation results and known failures.
- `weights/`: place a local two-class checkpoint here; binary weights are not tracked.

The production-style FastAPI catalogue matching, frontend, audio and reminder services are outside this training/OCR package. The OCR script outputs evidence and does not reconcile a final medicine identity.

## Dataset

123 source images were inspected. 121 received primary-label boxes; two images with unreadable ingredient/strength text were excluded rather than treated as negative examples.

| Split | Images | Ingredient boxes | Strength boxes |
| --- | ---: | ---: | ---: |
| Train | 86 | 153 | 103 |
| Validation | 17 | 21 | 22 |
| Test | 18 | 24 | 22 |

Class 0 is `ingredient`; class 1 is `strength`. Each YOLO row contains `class x_center y_center width height` in normalized coordinates.

Related ingredient/family groups were kept within one split, including obvious shared-ingredient combination products. This reduces obvious leakage; it is not a formal exhaustive near-duplicate audit. Group definitions and image membership are recorded in `data/split_manifest.json`.

**Annotation limitation:** OCR-assisted proposals were visually reviewed and corrected, but some boundaries remain approximate. Labels focus on readable primary medication-label text. Small peripheral text is not exhaustively annotated; some multi-line names use separate line boxes. Missing or loose boxes can affect both learning and measured precision/recall. These are not a gold-standard clinical or transcription dataset.

Original internet/product images are not redistributed here because redistribution permissions have not been established. To reproduce the experiment, supply the original 121 matching images from your own authorized dataset; see `data/README.md`. The code and notebooks can be inspected without those photos. A fresh clone alone is not sufficient to reproduce training without the images and model-weight downloads.

## Setup

Python 3.11 was used locally. Run commands from the repository root.

```bash
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# Linux/macOS instead:
# source .venv/bin/activate
python -m pip install -r requirements.txt
```

For a GPU, use a PyTorch installation compatible with your hardware. The first YOLO/EasyOCR model load may download pretrained weights. Dependencies are third-party projects; see their upstream licenses and documentation in `THIRD_PARTY.md`.

## Train the detector

Colab users can upload `notebooks/01_yolov8_training.ipynb` and provide the separately prepared training dataset ZIP.

For local training, prepare `data.yaml` with absolute dataset path and run:

```bash
python -m training.validate_dataset --data /path/to/dataset/data.yaml
python -m training.train --data /path/to/dataset/data.yaml --epochs 80 --imgsz 960 --batch 4 --device 0
```

Use `--device cpu` for CPU training, which can be much slower. Reduce batch size if GPU memory is insufficient. Do not use the old one-class drug-name checkpoint for two-class inference.

Evaluate the saved checkpoint only after selecting settings using validation data:

```bash
python -m training.evaluate --data /path/to/dataset/data.yaml --weights /path/to/best.pt --split test
```

Do not repeatedly tune against the held-out test set. A model evaluated on a training image does not demonstrate performance on unseen packaging.

## Run OCR

Full-image OCR:

```bash
python -m ocr.run_ocr --image /path/to/photo.jpg
```

Independent full-image OCR plus padded YOLO crops:

```bash
python -m ocr.run_ocr --image /path/to/photo.jpg --weights weights/ingredient_strength_best.pt
```

The output JSON keeps each source, OCR text, scores and image coordinates. Crop count is capped at eight. Detector confidence and OCR score are not calibrated medicine-identification probabilities. Two passes using the same OCR model may repeat the same error.

## Results and limitations

The supplied validation-curve screenshots suggest mAP50 around **0.65** and mAP50-95 around **0.35**. These are approximate visual readings, not exact metrics recovered from CSV, and are not held-out test or end-to-end OCR accuracy. A normalized confusion-matrix cell of 1.00 does not mean the system is 100% accurate.

Reported failure cases include:

- brand/instruction text mistaken for ingredient regions;
- missed small ingredient names and incomplete name boxes;
- strengths detected while their corresponding ingredient is missed;
- noisy OCR on angled, reflective or blurred packaging;
- long CPU full-image OCR time on densely printed labels.

See `reports/KNOWN_FAILURES.md`. Neither improved end-to-end accuracy nor a general speed improvement has been established. A next evaluation should compare full-image OCR with detector-assisted OCR on the same unseen images, measuring ingredient transcription, exact strength transcription and latency separately from detector mAP.

## Checks

```bash
python -m unittest discover -s tests -v
```

The repository checks cover label-format validation and input guards; they do not certify model accuracy. Full retraining and GPU notebook execution are not part of those tests.

## Intended use

Research and hackathon demonstration. Outputs are unverified suggestions and should not be used to make autonomous medication, dose or treatment decisions.
