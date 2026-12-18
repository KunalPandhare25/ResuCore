from functools import lru_cache
from pathlib import Path


# Cache stylesheet contents
@lru_cache(maxsize=64)
def _read_stylesheet(path, modified_at, size):

    return Path(path).read_text(
        encoding="utf-8"
    )


# Load stylesheet and detect file changes
def read_stylesheet(path):

    path = Path(path).resolve()

    metadata = path.stat()

    return _read_stylesheet(
        str(path),
        metadata.st_mtime_ns,
        metadata.st_size
    )