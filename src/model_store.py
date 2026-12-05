"""Restore the approved Phase 1 artifact from its existing DagsHub storage."""
import hashlib
import os
import tempfile
from pathlib import Path
from urllib.request import urlopen


def restore(path):
    if path.exists():
        return
    url = "https://dagshub.com/faizan-tnvr004/spamshield-mlops/raw/main/models/model.joblib"
    expected = "27a37e712b3a88f746942551832bd07fc9606a9d3a950859c99effd696da92c4"
    with urlopen(url, timeout=60) as response:
        data = response.read(346434)
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError("Downloaded artifact does not match the release checksum")
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as out:
        tmp = Path(out.name)
    try:
        tmp.write_bytes(data)
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)
