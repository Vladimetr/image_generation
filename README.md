Text to Image Generation
=====================
Use text description as prompt to get images with different sizes

## Define variables in .env
See `.env.example`
>NOTE: create folders `IMAGES_DIR`, `LOGS_DIR`, `MODELS_DIR` before starting docker. Otherwise these folders will be created by root and you may face with permission denied promblem.

## Setup
Build docker image for model inference via backend
```bash
cd docker
docker build -f ./Dockerfile.server -t imgen-server:latest
```

Build docker image for Web UI (if needed)
```bash
cd docker
docker build -f ./Dockerfile.webui -t imgen-webui:latest
```

Build docker image for tests
```bash
cd docker
docker build -f ./Dockerfile.test -t imgen-test:latest
```

## Run container for debug
Run docker container for debug
```bash
cd docker
sh run.sh
```
inside docker container
```bash
cd /app
python3 -m imgen.model --prompt "Beautiful women in red dress drives yellow lamgorghini"
```
See resulted image in `SAVE_DIR` (defined in `.env`)

## Start FastAPI server (backend only)
Run docker container for debug
```bash
cd docker
sh start_server.sh
```
Send request
```bash
python3 -m imgen.client --url "http://host:{BACKEND_PORT}" --id debug --prompt "Beautiful women in red dress drives yellow lamgorghini"
```
See resulted image in `SAVE_DIR` (defined in `.env`)

### 1. POST `/generate_image`

- **Request:**
  * `prompt: str` "Beautiful women in red dress drives yellow lamgorghini" - prompt for image generation
  * `id: str`: "some_id_123" - ID of request. Image with corresponding name will be save in `SAVE_DIR`
  * `img_height: str`: - image height in px. Note that some models always generate image with size that divisible by 16.
  * `img_width: str`: - image width in px. Note that some models always generate image with size that divisible by 16.
  * additional params that affect on inference. They are described in `config.yaml:models:infer_params`

  >NOTE: `img_height`, `img_width` and additional infer params expect values in the range of **[min, max]** that is defined in `config.yaml`. </br>
  For example
  ```yaml
  img_height:
    def: 1024
    min: 256
    max: 4096
  ```
  Means that value of `img_height` must be between **[256, 4096]**. And 1024 is defalt value.

- **Python example:**
```python
import requests

url = "http://localhost:8888"
data = {
    "prompt": "Beautiful women in red dress drives yellow lamgorghini",
    "id": "v74bayq",
}
response = requests.post(
              url=url + f"/generate_image",
              json=data,
              headers={"Content-Type": "application/json"},
            )
if not response.ok:
    raise ValueError(response.status_code, response.text)
print(response.json())  # image ID
```

- **Response:**
  * `id: str`: Image ID that refers to `{SAVE_DIR}/{id}.png`


## Start FastAPI server with Web UI
```bash
cd docker
sh start_compose.sh
```
Go to: "http://localhost:{WEBUI_PORT}"

#### Stop docker compose
```bash
cd docker
sh stop_compose.sh
```

## Models
* Flux.1-dev
  [Hugging Face](https://huggingface.co/black-forest-labs/FLUX.1-dev)
  ```yaml
  Flux:
    model: /models/flux.1-dev
    infer_params:
      num_inference_steps:
        def: 50
        min: 5
        max: 100
        label: "Diffusion steps"
      max_sequence_length:
        def: 512
        min: 512
        max: 512
      guidance_scale:
        def: 3.5
        min: 3.5
        max: 3.5
  ```
