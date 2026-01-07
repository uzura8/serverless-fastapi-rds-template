# app/log.py
import logging


def init_log(name: str = "app", log_level: str = "INFO") -> logging.Logger:
    logger = logging.getLogger(name)
    logger.setLevel(log_level)

    # handler 増殖防止
    if not any(isinstance(h, logging.StreamHandler) for h in logger.handlers):
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter("%(message)s"))
        logger.addHandler(handler)

    # root へ二重に流さない（必要なら True に戻す）
    logger.propagate = False

    return logger
