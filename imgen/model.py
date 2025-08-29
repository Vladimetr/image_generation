import os.path as osp
import os
from abc import ABCMeta, abstractmethod
import torch
from .utils import load_config_from_yaml
from . import SAVE_DIR, CONFIG_YAML

WIDTH, HEIGHT = 1024, 1024
# should be divisible by 16


class InferParamError(Exception):
    pass


class BaseModel(metaclass=ABCMeta):
    def __init__(
        self,
        model: str,
        infer_params: dict = {},
        device: str = "cuda:0",
        *args,
        **kwargs,
    ):
        self.infer_params = infer_params

    def save_model(self, save_path: str):
        pass

    def load_model(self, model: str):
        # load another model
        pass

    def get_infer_params(self) -> dict:
        return self.infer_params

    def validate_infer_params(self, params: dict):
        for k, v in params.items():
            try:
                min = self.infer_params[k].get("min")
                max = self.infer_params[k].get("max")
            except KeyError:
                raise InferParamError(f"Invalid infer param `{k}`")
            # check min/max if they are given
            if (max is not None and v > max) or (min is not None and v < min):
                msg = f"Value of param '{k}' is out of range [{min}, {max}]"
                raise InferParamError(msg)

        # apply default if param is skipped
        for k, values in self.infer_params.items():
            if k not in params:
                params[k] = values["def"]  # apply default

    @abstractmethod
    def infer(
        self,
        prompt: str,
        img_path: str,
        img_height: int = HEIGHT,
        img_width: int = WIDTH,
        **infer_params,
    ):
        pass


class DummyModel(BaseModel):
    def infer(self, prompt: str, img_path: str):
        print("Image saved", img_path)


class Flux(BaseModel):
    def __init__(self, model: str, infer_params: dict, device: str = "cuda:0"):
        from diffusers import FluxPipeline

        hf_token = os.getenv("HF_TOKEN")
        device = "cuda" if device.startswith("cuda") else "cpu"
        self.pipeline = FluxPipeline.from_pretrained(
            model, torch_dtype=torch.bfloat16, token=hf_token, device_map=device
        )
        self.infer_params = infer_params

    def save_model(self, save_path: str):
        self.pipeline.save_pretrained(save_path)

    def infer(
        self,
        prompt: str,
        img_path: str,
        img_height: int = HEIGHT,
        img_width: int = WIDTH,
        **infer_params,
    ):
        if not img_path.endswith(".png"):
            raise ValueError("Image path must be `*.png`")
        self.validate_infer_params(infer_params)
        image = self.pipeline(
            prompt, height=img_height, width=img_width, **infer_params
        ).images[0]
        image.save(img_path)


def init_model(model_name: str, params: dict, device: str = "cuda:0") -> BaseModel:
    try:
        cls_ = globals()[model_name]
    except KeyError:
        raise ValueError(f"Invalid model '{model_name}'. There's no such class")
    # init
    model = cls_(device=device, **params)
    return model


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Image generation")
    parser.add_argument("--prompt", "-p", type=str, required=True, help="Use qoutes")
    parser.add_argument("--name", "-n", type=str, default="debug", help="Image name")
    parser.add_argument("--height", type=int, default=HEIGHT)
    parser.add_argument("--width", "-w", type=int, default=WIDTH)
    parser.add_argument("--config", "-c", type=str, default=CONFIG_YAML)
    args = parser.parse_args()

    config = load_config_from_yaml(args.config)
    model_name = config["models"]["use"]
    params = config["models"][model_name]
    model = init_model(model_name, params)

    img_path = osp.join(SAVE_DIR, args.name + ".png")
    model.infer(args.prompt, img_path, img_height=args.height, img_width=args.width)
    print("Image saved:", img_path)
