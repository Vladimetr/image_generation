import os
import os.path as osp
import traceback
from datetime import datetime
import logging
import yaml
from random import choice
import string

ID_VALID_CHARS : list = string.ascii_lowercase + string.digits


class Logger:
    def __init__(self, name=None, dir="logs"):
        self.dir = dir
        self.name = name or "imgen"
        self.date = self._get_date()
        self.f_handler = None
        os.makedirs(dir, exist_ok=True)

        logger = logging.getLogger(name)
        logger.setLevel(logging.DEBUG)
        # remove all handlers
        while logger.hasHandlers():
            logger.removeHandler(logger.handlers[0])
        handler = logging.StreamHandler()
        handler.setLevel(logging.INFO)
        fmt = "[%(levelname)s] %(message)s "
        formatter = logging.Formatter(fmt)
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        self.logger = logger

        self._set_file_handler()

    def _set_file_handler(self):
        log_fname = f"{self.date}.log"
        log_file = osp.join(self.dir, log_fname)

        f_handler = logging.FileHandler(log_file, "a")
        fmt = "%(asctime)s [%(levelname)s] %(message)s "
        formatter = logging.Formatter(fmt, "%H:%M.%S")
        f_handler.setFormatter(formatter)
        f_handler.setLevel(logging.DEBUG)

        # delete previous file handler
        if self.f_handler:
            self.logger.removeHandler(self.f_handler)
        # and add new one
        self.logger.addHandler(f_handler)
        self.f_handler = f_handler

    @staticmethod
    def _get_date():
        return datetime.today().strftime("%Y-%m-%d")

    def _get_message(
        self, status_code: int, id_: str = None, response_time: float = None, **kwargs
    ):
        # template
        id_ = id_ or "None"
        log_message = "ID={:<10} | status={} | ".format(id_, status_code)
        if response_time is not None:
            log_message += "response_time={:.3f} | ".format(response_time)
        if kwargs:
            add_params = []
            for k, v in kwargs.items():
                if isinstance(v, str):
                    v = v.replace('"', "").replace("'", "")
                    add_params.append(f'{k}="{v}"')
                elif isinstance(v, float):
                    add_params.append("{}={:.3f}".format(k, v))
                else:
                    add_params.append(f"{k}={v}")
            log_message += " | ".join(add_params)
        return log_message

    def debug(
        self, status_code: int, id_: str = None, response_time: float = None, **kwargs
    ):
        today = self._get_date()
        if today != self.date:
            self.date = today
            self._set_file_handler()

        message = self._get_message(status_code, id_, response_time, **kwargs)
        self.logger.debug(message)

    def info(
        self, status_code: int, id_: str = None, response_time: float = None, **kwargs
    ):
        today = self._get_date()
        if today != self.date:
            self.date = today
            self._set_file_handler()

        kwargs.pop("text", None)
        message = self._get_message(status_code, id_, response_time, **kwargs)
        self.logger.info(message)

    def error(
        self, status_code: int, id_: str = None, response_time: float = None, **kwargs
    ):
        today = self._get_date()
        if today != self.date:
            self.date = today
            self._set_file_handler()

        message = self._get_message(status_code, id_, response_time, **kwargs)
        self.logger.error(message)


def exception2traceback(exception: Exception, oneline=False) -> str:
    tb = "".join(traceback.TracebackException.from_exception(exception).format())
    if oneline:
        tb = tb.replace("\n", ". ")
    return tb


def generate_id(length:int=10) -> str:
    rand_id = ''.join(choice(ID_VALID_CHARS) \
                      for _ in range(length))
    return rand_id


def load_config_from_yaml(config_yaml: str):
    """
    env variable example:
    batch_size: '${BATCH_SIZE}'
    batch_size: '${BATCH_SIZE: 30}' # with default value
    """
    with open(config_yaml) as f:
        config = yaml.load(f, Loader=yaml.FullLoader)
    return config
