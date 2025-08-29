from typing import List
import os.path as osp
from PIL import Image
import gradio as gr
import requests
from .utils import load_config_from_yaml

SAVE_DIR = "/app/output"
BACKEND_URL = "http://server:8888"
CONFIG_YAML = "/app/config.yaml"
params: List[str] = []  # for match with *args. Will be defined later


def generate_image(prompt: str, id: str, width: int, height: int, *args):
    assert len(params) == len(args)
    # match args with the names to get key-value-args (kwargs)
    # just because gradio doesn't support kwargs
    infer_params = {param: value for param, value in zip(params, args)}

    url = BACKEND_URL + "/generate_image"
    data = {
        "prompt": prompt,
        "id": id,
        "img_width": width,
        "img_height": height,
        **infer_params,
    }
    response = requests.post(
        url=url, json=data, headers={"Content-Type": "application/json"}
    )
    if not response.ok:
        raise ValueError(response.status_code, response.text)

    img_id = response.json()
    img_path = osp.join(SAVE_DIR, img_id + ".png")
    image = Image.open(img_path, mode="r")
    return image


# Load config
config: dict = load_config_from_yaml(CONFIG_YAML)

# main input
inputs = [
    gr.Textbox(
        label="Prompt",
        value="Blue lamgorghini sian in Dubai",
        placeholder="Enter the prompt",
        max_length=100,
    ),
    gr.Textbox(
        label="Request ID",
        value="",
        placeholder="Enter the request ID (optional)",
        max_length=10,
    ),
    gr.Number(
        label="Width",
        value=config["img_width"]["def"],
        placeholder="Set the image width divisible by 16",
        minimum=config["img_width"]["min"],
        maximum=config["img_width"]["max"],
    ),
    gr.Number(
        label="Height",
        value=config["img_height"]["def"],
        placeholder="Set the image height divisible by 16",
        minimum=config["img_height"]["min"],
        maximum=config["img_height"]["max"],
    ),
]

# add extra input params
model = config["models"]["use"]
model_cfg = config["models"][model]
infer_params = model_cfg["infer_params"]
for param, values in infer_params.items():
    label = values.get("label", param)
    try:
        slider = gr.Slider(
            label=label,
            value=values["def"],  # default value
            minimum=values["min"],
            maximum=values["max"],
            step=1,
        )
    except ValueError:
        slider = gr.Number(
            label=label,
            value=values["def"],  # default value
            minimum=values["min"],
            maximum=values["max"],
        )
    inputs.append(slider)
    params.append(param)

out_image = gr.Image()

interface = gr.Interface(fn=generate_image, inputs=inputs, outputs=gr.Image())

print("Starting gradio...", flush=True)
interface.launch(debug=True, share=True, server_name="0.0.0.0", server_port=7860)
