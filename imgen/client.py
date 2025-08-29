import requests

URL = "http://localhost:8888"


def imgen_request(url: str, prompt: str, id: str = None):
    data = {
        "prompt": prompt,
        "id": id or "",
        # additional infer params (see config.yaml:models:infer_params)
    }
    response = requests.post(
        url=url + f"/generate_image",
        json=data,
        headers={"Content-Type": "application/json"},
    )
    if not response.ok:
        raise ValueError(response.status_code, response.text)
    return response.json()  # str


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="STT test")
    parser.add_argument("--prompt", "-p", type=str, required=True)
    parser.add_argument("--url", "-u", type=str, default=URL)
    parser.add_argument("--id", type=str)
    args = parser.parse_args()

    print(imgen_request(args.url, args.prompt, args.id))
