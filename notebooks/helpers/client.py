"""Sign in to the TabPFN API, and call it quietly."""
import time
from collections import deque
from contextlib import redirect_stdout
from io import StringIO

import tabpfn_client


def sign_in():
    """Use TABPFN_TOKEN or a saved login if there is one. Otherwise ask for an API key."""
    try:
        tabpfn_client.init()
    except RuntimeError:
        tabpfn_client.interactive_login()
        tabpfn_client.init()


def quiet(call, *args, **kwargs):
    """Run a call without its progress messages."""
    with redirect_stdout(StringIO()):
        return call(*args, **kwargs)


def timed(call, *args, **kwargs):
    """Run a call quietly. Returns its result and the seconds it took."""
    start = time.perf_counter()
    result = quiet(call, *args, **kwargs)
    return result, time.perf_counter() - start


def paced(model, per_minute=50):
    """Keep a model under the API's limit of 60 predictions a minute, by waiting when needed."""
    predict_proba, recent = model.predict_proba, deque(maxlen=per_minute)

    def wait_then_predict(X):
        if len(recent) == per_minute:
            time.sleep(max(0, 60 - (time.monotonic() - recent[0])))
        recent.append(time.monotonic())
        return predict_proba(X)

    model.predict_proba = wait_then_predict
    return model
