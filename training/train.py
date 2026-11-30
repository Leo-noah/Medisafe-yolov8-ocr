"""Fine-tune a pretrained YOLOv8 detector on ingredient/strength text regions."""
import argparse
from pathlib import Path
from training.validate_dataset import validate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', required=True)
    parser.add_argument('--epochs', type=int, default=80)
    parser.add_argument('--imgsz', type=int, default=960)
    parser.add_argument('--batch', type=int, default=4)
    parser.add_argument('--device', default=None, help='e.g. 0 for GPU, cpu for CPU')
    parser.add_argument('--project', default='runs/train')
    args = parser.parse_args()
    print(validate(args.data))
    from ultralytics import YOLO
    model = YOLO('yolov8n.pt')
    model.train(data=str(Path(args.data).resolve()), epochs=args.epochs,
        imgsz=args.imgsz, batch=args.batch, device=args.device, workers=2,
        seed=42, patience=20, project=args.project, name='ingredient_strength',
        save=True, plots=True, cache=False, degrees=5, translate=.05,
        scale=.25, fliplr=0., flipud=0., mosaic=.5, close_mosaic=10)
    print('Best checkpoint:', Path(model.trainer.save_dir) / 'weights' / 'best.pt')


if __name__ == '__main__': main()
