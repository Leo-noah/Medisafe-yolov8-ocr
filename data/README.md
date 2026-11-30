# Dataset preparation

Original images, the dataset ZIP and checkpoint binaries are not included. Labels alone cannot train a detector.

Use `split_manifest.json` to map source filenames to `medicine-NNN.png` and the fixed train/val/test directories. Convert original images to PNG without resizing and preserve the dimensions used during annotation. Copy labels from this folder into the corresponding dataset directories. Exif orientation must match the visually annotated image.

Expected layout:

```text
my-dataset/
  data.yaml
  images/train/medicine-001.png
  images/val/...
  images/test/...
  labels/train/medicine-001.txt
  labels/val/...
  labels/test/...
```

The example path is illustrative: each actual image belongs only to the split in the manifest. Start with `data.example.yaml` and set `path` to your dataset root. Do not move the same packaging image or its crop into another split.

Images 116 (Ascoril) and 119 (Konidin syrup) were excluded because their visible ingredient/strength text was not reliably readable. They have no label file in this package. Do not add them as verified negative examples.

Keep image reuse permissions/provenance with your private dataset. Box labels cover readable primary text and are incomplete for tiny peripheral text. Review and improve annotation quality before treating metrics as a precise benchmark.
