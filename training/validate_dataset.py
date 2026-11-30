"""Validate a directory-based YOLO detection dataset before training."""
import argparse
from pathlib import Path
import yaml


def validate(config_path):
    config_path = Path(config_path).resolve()
    config = yaml.safe_load(config_path.read_text(encoding='utf-8'))
    assert config['names'] == {0: 'ingredient', 1: 'strength'}, 'Wrong classes'
    root = Path(config.get('path', '.'))
    if not root.is_absolute(): root = config_path.parent / root
    report = {}
    for split in ('train', 'val', 'test'):
        image_dir = root / config[split]
        images = sorted(p for p in image_dir.iterdir() if p.suffix.lower() in ('.png','.jpg','.jpeg','.webp'))
        assert images, f'No images in {split}'
        counts = [0, 0]
        for image in images:
            label = image.parent.parent.parent / 'labels' / image.parent.name / (image.stem + '.txt')
            lines = label.read_text().splitlines()
            assert lines, f'Unexpected empty label: {label}'
            for line in lines:
                fields = line.split()
                assert len(fields) == 5, f'Wrong format: {label}'
                cls, x, y, w, h = map(float, fields)
                assert cls in (0, 1), f'Wrong class: {label}'
                assert w > 0 and h > 0
                assert -1e-6 <= x-w/2 < x+w/2 <= 1+1e-6
                assert -1e-6 <= y-h/2 < y+h/2 <= 1+1e-6
                counts[int(cls)] += 1
        assert all(counts), f'Class missing from {split}'
        report[split] = {'images': len(images), 'boxes': counts}
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', required=True)
    print(validate(parser.parse_args().data))
