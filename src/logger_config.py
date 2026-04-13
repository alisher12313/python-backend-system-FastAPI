import logging

def setup_logging() -> None:
    formatter = logging.Formatter(
        "%(asctime)s - %(levelname)s - %(name)s - %(message)s"
    )

    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    request_logger = logging.getLogger("app.request")
    request_logger.setLevel(logging.INFO)
    request_logger.handlers.clear()
    request_logger.addHandler(console_handler)
    request_logger.propagate = False