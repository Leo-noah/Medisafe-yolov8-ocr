import tempfile
import unittest
from pathlib import Path
import yaml
from training.validate_dataset import validate


class DatasetTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        for split in ('train','val','test'):
            images=self.root/'images'/split;images.mkdir(parents=True)
            labels=self.root/'labels'/split;labels.mkdir(parents=True)
            # The validator checks pairing/label syntax, not image decoding.
            (images/'sample.png').write_bytes(b'placeholder')
            (labels/'sample.txt').write_text('0 0.3 0.3 0.2 0.2\n1 0.7 0.7 0.2 0.2\n')
        self.config=self.root/'data.yaml'
        self.config.write_text(yaml.safe_dump({'path':str(self.root),
            'train':'images/train','val':'images/val','test':'images/test',
            'names':{0:'ingredient',1:'strength'}}))

    def test_valid_labels(self):
        report=validate(self.config)
        self.assertEqual(report['train'],{'images':1,'boxes':[1,1]})

    def test_missing_label_rejected(self):
        (self.root/'labels/test/sample.txt').unlink()
        with self.assertRaises(FileNotFoundError):validate(self.config)

    def test_out_of_bounds_rejected(self):
        (self.root/'labels/train/sample.txt').write_text('0 0.9 0.5 0.5 0.2\n')
        with self.assertRaises(AssertionError):validate(self.config)

    def test_class_mismatch_rejected(self):
        config=yaml.safe_load(self.config.read_text());config['names']={0:'drug-name'}
        self.config.write_text(yaml.safe_dump(config))
        with self.assertRaises(AssertionError):validate(self.config)


if __name__=='__main__':unittest.main()
