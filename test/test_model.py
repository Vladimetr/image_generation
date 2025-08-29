import sys
import os.path as osp
import unittest
from random import randint
from PIL import Image

sys.path.append("/app")
from imgen.model import init_model
from imgen.utils import load_config_from_yaml


CONFIG_YAML = "/app/config.yaml"
OUTPUT_DIR = "/output"


class TestModel(unittest.TestCase):
    config: dict = None

    @classmethod
    def setUpClass(cls):
        model = config["models"]["use"]
        model_cfg = config["models"][model]
        model = init_model(model, model_cfg)
        cls.model = model

    def test_correct(self):
        prompt = "Blue lamgorghini sian in Dubai"
        img_width = randint(config["img_width"]["min"], config["img_width"]["max"])
        img_height = randint(config["img_height"]["min"], config["img_height"]["max"])
        # size must be divisible by 16
        img_height = (img_height // 16) * 16
        img_width = (img_width // 16) * 16

        img_id = "test_correct"
        img_path = osp.join(OUTPUT_DIR, img_id + ".png")
        self.__class__.model.infer(
            prompt, img_path=img_path, img_height=img_height, img_width=img_width
        )
        try:
            image = Image.open(img_path)
        except Exception as err:
            self.assertEqual(f"Image not saved: {err}", True)
        self.assertEqual(image.size[0], img_width)
        self.assertEqual(image.size[1], img_height)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(prog="Test model")
    parser.add_argument(
        "--config", "-cfg", type=str, default=CONFIG_YAML, help="/path/to/config.yaml"
    )
    parser.add_argument("unittest_args", nargs="*")
    args = parser.parse_args()
    sys.argv[1:] = args.unittest_args

    # define whether test is multilingual
    config: dict = load_config_from_yaml(args.config)

    TestModel.config = config

    unittest.main()
