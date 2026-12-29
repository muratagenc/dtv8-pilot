import time


def with_retry(fn, attempts=12, base=0.5):
    """Call fn(); on any exception wait and try again. The wait doubles each time."""
    wait = base
    for i in range(attempts):
        try:
            return fn()
        except Exception:
            if i == attempts - 1:
                raise
            time.sleep(wait)
            wait = wait * 2
