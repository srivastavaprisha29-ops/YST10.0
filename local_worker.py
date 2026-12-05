"""Exclusive local process ownership and restart recovery (POSIX)."""
from contextlib import contextmanager
from pathlib import Path
import fcntl

@contextmanager
def ownership(db_path):
    path=Path(str(Path(db_path).resolve())+".worker.lock")
    with path.open("a") as lock:
        try:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise RuntimeError("Another studio worker owns this database") from exc
        try:yield
        finally:fcntl.flock(lock,fcntl.LOCK_UN)
