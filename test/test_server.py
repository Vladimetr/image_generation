import sys
import os.path as osp
import unittest
from random import randint, uniform
import requests
from PIL import Image

sys.path.append("/app")
from imgen.utils import load_config_from_yaml
from imgen import SAVE_DIR


URL = "http://localhost:8888"
CONFIG_YAML = "/app/config.yaml"
INPUT_ERROR = 422  # from pydantic
INFER_PARAM_ERROR = 401


class ResponseError(Exception):
    pass


class TestServer(unittest.TestCase):
    config: dict = None
    url: str = URL

    @classmethod
    def setUpClass(cls):
        # get random infer params
        model = config["models"]["use"]
        model_cfg = config["models"][model]
        cls.infer_params = model_cfg["infer_params"]

    def _get_rand_infer_params(self) -> dict:
        infer_params = dict()
        for k, values in self.__class__.infer_params.items():
            min, max = values["min"], values["max"]
            if isinstance(min, int) and isinstance(max, int):
                v = randint(min, max)
            else:
                v = uniform(min, max)
            infer_params[k] = v
        return infer_params

    def _imgen_request(
        self,
        prompt: str,
        id: str = None,
        img_width: int = 1024,
        img_height: int = 1024,
        **infer_params,
    ):
        data = {
            "prompt": prompt,
            "id": id or "",
            "img_width": img_width,
            "img_height": img_height,
            **infer_params,
        }
        url = self.__class__.url + f"/generate_image"
        response = requests.post(
            url=url,
            json=data,
            headers={"Content-Type": "application/json"},
        )
        if not response.ok:
            raise ResponseError(response.status_code, response.text)
        return response.json()  # str

    def _assert_input_error(
        self,
        prompt: str,
        id: str = None,
        img_width: int = 1024,
        img_height: int = 1024,
        error_code: int = None,
        **infer_params,
    ):
        try:
            self._imgen_request(
                prompt,
                id=id,
                img_width=img_width,
                img_height=img_height,
                **infer_params,
            )
        except ResponseError as err:
            if error_code:
                msg = str(err)  # "(status_code, message)"
                self.assertTrue(msg[1:].startswith(str(error_code)))
        else:
            self.assertEqual(f"Response should be an error", True)

    def test_correct(self):
        prompt = "Blue lamgorghini sian in Dubai"

        img_width = randint(config["img_width"]["min"], config["img_width"]["max"])
        img_height = randint(config["img_height"]["min"], config["img_height"]["max"])
        # size must be divisible by 16
        img_height = (img_height // 16) * 16
        img_width = (img_width // 16) * 16

        infer_params = self._get_rand_infer_params()

        img_id = "test_correct"
        self._imgen_request(
            prompt,
            id=img_id,
            img_height=img_height,
            img_width=img_width,
            **infer_params,
        )
        img_path = osp.join(SAVE_DIR, img_id + ".png")
        try:
            image = Image.open(img_path)
        except Exception as err:
            self.assertEqual(f"Image not saved: {err}", True)
        self.assertEqual(image.size[0], img_width)
        self.assertEqual(image.size[1], img_height)

    def test_small_img_width(self):
        """pydantic error"""
        prompt = "Blue lamgorghini sian in Dubai"
        img_width = config["img_width"]["min"] - 1
        img_id = "test_small_img_width"
        self._assert_input_error(
            prompt, img_id, img_width=img_width, error_code=INPUT_ERROR
        )

    def test_small_img_height(self):
        """pydantic error"""
        prompt = "Blue lamgorghini sian in Dubai"
        img_height = config["img_height"]["min"] - 1
        img_id = "test_small_img_height"
        self._assert_input_error(
            prompt, img_id, img_height=img_height, error_code=INPUT_ERROR
        )

    def test_large_img_height(self):
        """pydantic error"""
        prompt = "Blue lamgorghini sian in Dubai"
        img_height = config["img_height"]["max"] + 1
        img_id = "test_large_img_height"
        self._assert_input_error(
            prompt, img_id, img_height=img_height, error_code=INPUT_ERROR
        )

    def test_large_img_width(self):
        """pydantic error"""
        prompt = "Blue lamgorghini sian in Dubai"
        img_width = config["img_width"]["max"] + 1
        img_id = "test_large_img_width"
        self._assert_input_error(
            prompt, img_id, img_width=img_width, error_code=INPUT_ERROR
        )

    def test_small_prompt(self):
        """pydantic error"""
        prompt = "A" * (config["min_prompt"] - 1)
        img_id = "test_small_prompt"
        self._assert_input_error(prompt, img_id, error_code=INPUT_ERROR)

    def test_large_prompt(self):
        """pydantic error"""
        prompt = "A" * (config["max_prompt"] + 1)
        img_id = "test_large_prompt"
        self._assert_input_error(prompt, img_id, error_code=INPUT_ERROR)

    def test_invalid_infer_params(self):
        """internal exception"""
        prompt = "Blue lamgorghini sian in Dubai"
        for param, values in self.__class__.infer_params.items():
            min, max = values["min"], values["max"]
            infer_params = {param: min - 1}
            self._assert_input_error(
                prompt, **infer_params, error_code=INFER_PARAM_ERROR
            )
            infer_params = {param: max + 1}
            self._assert_input_error(
                prompt, **infer_params, error_code=INFER_PARAM_ERROR
            )


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(prog="Test server")
    parser.add_argument(
        "--config", "-cfg", type=str, default=CONFIG_YAML, help="/path/to/config.yaml"
    )
    parser.add_argument("--url", "-u", type=str, default=URL, help="http://host:port")
    parser.add_argument("unittest_args", nargs="*")
    args = parser.parse_args()
    sys.argv[1:] = args.unittest_args

    # define whether test is multilingual
    config: dict = load_config_from_yaml(args.config)

    TestServer.config = config
    TestServer.url = args.url

    unittest.main()
