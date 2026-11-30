"""Measure box detection, not OCR transcription accuracy."""
import argparse
import json
from pathlib import Path


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data', required=True)
    p.add_argument('--weights', required=True)
    p.add_argument('--split', choices=['val','test'], default='test')
    p.add_argument('--imgsz', type=int, default=960)
    p.add_argument('--batch', type=int, default=4)
    p.add_argument('--output', default='outputs/detector_metrics.json')
    args = p.parse_args()
    assert Path(args.weights).is_file(), 'Checkpoint missing'
    from ultralytics import YOLO
    model = YOLO(args.weights)
    assert model.names == {0:'ingredient',1:'strength'}, 'Wrong model classes'
    m = model.val(data=str(Path(args.data).resolve()), split=args.split,
                  imgsz=args.imgsz, batch=args.batch, plots=True)
    report = {'split':args.split, 'scope':'box detection only',
        'precision':float(m.box.mp), 'recall':float(m.box.mr),
        'mAP50':float(m.box.map50), 'mAP50_95':float(m.box.map)}
    out = Path(args.output); out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2), encoding='utf-8')
    print(json.dumps(report, indent=2))


if __name__ == '__main__': main()
