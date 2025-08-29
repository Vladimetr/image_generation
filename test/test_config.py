import sys
import unittest

sys.path.append("/app")
from imgen.utils import load_config_from_yaml


CONFIG_YAML = "/app/config.yaml"


class TestConfig(unittest.TestCase):
    config: dict = None

    def _check_def_min_max(self, param: dict, min=None, max=None):
        try:
            self.assertTrue(param["min"] <= param["def"] <= config["max"])
            if min is not None:
                self.assertTrue(param["min"] >= min)
            if max is not None:
                self.assertTrue(param["max"] <= max)
        except KeyError:
            self.assertTrue("min" in param and "max" in param and "def" in param)

    def test_prompt_size(self) -> dict:
        config = self.__class__.config
        try:
            self.assertTrue(0 < config["min_prompt"] < config["max_prompt"])
        except KeyError:
            self.assertTrue("min_prompt" in config and "min_prompt" in config)

    def test_img_height(self) -> dict:
        param = self.__class__.config["img_height"]
        self._check_def_min_max(param, min=0)

    def test_img_width(self) -> dict:
        param = self.__class__.config["img_width"]
        self._check_def_min_max(param, min=0)

    def test_model(self) -> dict:
        models = self.__class__.config["models"]
        model_name = models["use"]
        model_cfg = models[model_name]
        infer_params = model_cfg["infer_params"]
        for param in infer_params.values():
            self._check_def_min_max(param)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(prog="Test config")
    parser.add_argument(
        "--config", "-cfg", type=str, default=CONFIG_YAML, help="/path/to/config.yaml"
    )
    parser.add_argument("unittest_args", nargs="*")
    args = parser.parse_args()
    sys.argv[1:] = args.unittest_args

    # define whether test is multilingual
    config: dict = load_config_from_yaml(args.config)

    TestConfig.config = config

    unittest.main()
