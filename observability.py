# observability.py

import logging
import time
import uuid
import inspect

from functools import wraps


# =========================================================
# LOGGING CONFIGURATION
# =========================================================

logging.basicConfig(
    level=logging.INFO,
    format=(
        "%(asctime)s | "
        "%(levelname)s | "
        "%(name)s | "
        "%(message)s"
    ),
    handlers=[
        logging.FileHandler(
            "app.log",
            encoding="utf-8",
        ),
        logging.StreamHandler(),
    ],
)


logger = logging.getLogger("AI_Agents")


# =========================================================
# REQUEST ID
# =========================================================

def generate_request_id():

    return str(uuid.uuid4())


# =========================================================
# OBSERVABILITY DECORATOR
# =========================================================

def observe(func):

    # -----------------------------------------------------
    # ASYNC FUNCTION
    # -----------------------------------------------------

    if inspect.iscoroutinefunction(func):

        @wraps(func)
        async def async_wrapper(*args, **kwargs):

            start_time = time.perf_counter()

            function_name = func.__name__

            logger.info(
                f"[ASYNC START] {function_name}"
            )

            try:

                result = await func(
                    *args,
                    **kwargs,
                )

                elapsed = (
                    time.perf_counter()
                    - start_time
                )

                logger.info(
                    f"[ASYNC SUCCESS] "
                    f"{function_name} "
                    f"| latency={elapsed:.3f}s"
                )

                return result

            except Exception as error:

                elapsed = (
                    time.perf_counter()
                    - start_time
                )

                logger.exception(
                    f"[ASYNC ERROR] "
                    f"{function_name} "
                    f"| latency={elapsed:.3f}s "
                    f"| error={error}"
                )

                raise

        return async_wrapper

    # -----------------------------------------------------
    # SYNCHRONOUS FUNCTION
    # -----------------------------------------------------

    @wraps(func)
    def sync_wrapper(*args, **kwargs):

        start_time = time.perf_counter()

        function_name = func.__name__

        logger.info(
            f"[START] {function_name}"
        )

        try:

            result = func(
                *args,
                **kwargs,
            )

            elapsed = (
                time.perf_counter()
                - start_time
            )

            logger.info(
                f"[SUCCESS] "
                f"{function_name} "
                f"| latency={elapsed:.3f}s"
            )

            return result

        except Exception as error:

            elapsed = (
                time.perf_counter()
                - start_time
            )

            logger.exception(
                f"[ERROR] "
                f"{function_name} "
                f"| latency={elapsed:.3f}s "
                f"| error={error}"
            )

            raise

    return sync_wrapper


# =========================================================
# EXPLICIT ASYNC OBSERVABILITY
# =========================================================

def observe_async(func):

    @wraps(func)
    async def wrapper(*args, **kwargs):

        start_time = time.perf_counter()

        function_name = func.__name__

        logger.info(
            f"[ASYNC START] {function_name}"
        )

        try:

            result = await func(
                *args,
                **kwargs,
            )

            elapsed = (
                time.perf_counter()
                - start_time
            )

            logger.info(
                f"[ASYNC SUCCESS] "
                f"{function_name} "
                f"| latency={elapsed:.3f}s"
            )

            return result

        except Exception as error:

            elapsed = (
                time.perf_counter()
                - start_time
            )

            logger.exception(
                f"[ASYNC ERROR] "
                f"{function_name} "
                f"| latency={elapsed:.3f}s "
                f"| error={error}"
            )

            raise

    return wrapper