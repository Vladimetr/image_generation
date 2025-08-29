import os
import os.path as osp
from time import time
import argparse
import uvicorn
import fastapi
from pydantic import BaseModel, Field, ConfigDict
from .model import init_model, InferParamError
from . import SAVE_DIR, LOGS_DIR
from . import utils


CONFIG_YAML = "/app/config.yaml"


class TestError(Exception):
    # test 5xx error
    pass


ERROR_CODES = {
    TestError: 555,
    InferParamError: 401,
}


def _error2status_code(error: Exception) -> int:
    """
    type(AudioError) != type(AudioError)
    but
    isinstance(AudioError, AudioError) -> True
    """
    try:
        status_code = ERROR_CODES[type(error)]
        return status_code
    except KeyError:
        pass

    for expected_err, status_code in ERROR_CODES.items():
        if isinstance(error, expected_err):
            return status_code
    return 500  # unknown server error


def _exception2str(error: Exception) -> str:
    return str(type(error))[8:-2]


def _is_server_error(status_code: int) -> bool:
    return status_code // 100 == 5


def form_response(
    response: fastapi.Response,
    id_: str = None,
    error: Exception = None,
    response_time: float = None,
    **kwargs
) -> str:
    """
    Args:
        response
        id_ (str): request id
        error (Exception): if response was failed
        **kwargs: additional log parameters
    Returns:
        str: error message, if status code == 4**
             'Internal server error' if status code == 5**
             'OK', if status code == 2**
    """
    log_kwargs = {
        "status_code": 200,
        "response_time": response_time,
        "id_": id_,
        **kwargs,
    }
    if isinstance(error, Exception):
        error_name = _exception2str(error)
        status_code = _error2status_code(error)
        response.status_code = status_code
        log_kwargs["status_code"] = status_code
        log_kwargs["msg"] = error_name
        if _is_server_error(status_code):
            # unknown error - Internal server error
            logger.error(**log_kwargs)
            # full info for debug
            full_msg = utils.exception2traceback(error, oneline=False)
            log_kwargs["msg"] = "\n" + full_msg
            logger.debug(**log_kwargs)
            return "Internal server error"

        # handled error - from ERROR_CODES
        logger.info(**log_kwargs)
        # full info for debug
        log_kwargs["msg"] = str(error)
        logger.debug(**log_kwargs)
        return str(error)

    # correct response
    response.status_code = 200
    logger.info(**log_kwargs)
    return "OK"


parser = argparse.ArgumentParser(description="Image generation service")
parser.add_argument("--port", "-p", type=int, default=8888)
parser.add_argument("--config", "-c", type=str, default="/app/config.yaml")
parser.add_argument("--debug", "-d", action="store_true", default=False)
parser.add_argument("--n-workers", type=int, default=1)
args = parser.parse_args()

app = fastapi.FastAPI()

# Load config
config: dict = utils.load_config_from_yaml(CONFIG_YAML)

# init model
model = config["models"]["use"]
model_cfg = config["models"][model]
model = init_model(model, model_cfg)

# init logger
logger = utils.Logger(dir=LOGS_DIR)

os.makedirs(SAVE_DIR, exist_ok=True)


class BaseInput(BaseModel):
    prompt: str = Field(
        ..., min_length=config["min_prompt"], max_length=config["max_prompt"]
    )
    id: str = Field(
        None, description="The ID of request. If empty, it will be generated"
    )
    img_height: int = Field(
        config["img_height"]["def"],
        ge=config["img_height"]["min"],
        le=config["img_height"]["max"],
    )
    img_width: int = Field(
        config["img_width"]["def"],
        ge=config["img_width"]["min"],
        le=config["img_width"]["max"],
    )
    # allow additional (extra) fields
    model_config = ConfigDict(extra="allow")


@app.get("/version", status_code=200)
async def version(response: fastapi.Response = None):
    # as commit
    return "1.0"


@app.get("/check", status_code=200)
async def health_check(response: fastapi.Response = None):
    return "OK"


@app.get("/get_infer_params", status_code=200)
async def get_infer_params(response: fastapi.Response = None):
    infer_params = {
        "img_height": config["img_height"],
        "img_width": config["img_width"],
        **model.get_infer_params(),
    }
    return infer_params


@app.post("/generate_image", status_code=200)
async def audio2text(input: BaseInput, response: fastapi.Response = None):
    start_time = time()
    input = input.dict()
    id_ = input.pop("id") or utils.generate_id()
    prompt = input.pop("prompt")
    try:
        if id_ == "ERROR":
            raise TestError("Simulate Internal server error")
        save_path = osp.join(SAVE_DIR, id_ + ".png")
        model.infer(prompt, save_path, **input)
    except Exception as err:
        msg = form_response(response, id_, error=err)
        return msg

    # correct response
    dtime = time() - start_time
    form_response(response, id_, response_time=dtime)
    return id_


# run server
uvicorn.run(app, host="0.0.0.0", port=args.port, access_log=args.debug)
