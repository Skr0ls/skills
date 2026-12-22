"""Finalizing a job using a shared unit of work."""

from dataclasses import dataclass
from typing import Protocol


@dataclass
class Job:
    key: str
    result: str | None = None


class WriteConflict(Exception):
    """Affected tracked objects, possibly empty if the store lacks details."""

    def __init__(self, entries: tuple[object, ...]) -> None:
        super().__init__("Concurrent write")
        self.entries = entries


class Store(Protocol):
    def save(self, job: Job, result: str) -> None:
        """Flush all pending writes, including unrelated changes, atomically."""
        ...

    def read(self, key: str) -> Job:
        """Read a fresh committed snapshot."""
        ...


def finish(store: Store, job: Job, result: str) -> None:
    store.save(job, result)
