"""Storage service abstraction."""
from abc import ABC, abstractmethod
from pathlib import Path


class BaseStorage(ABC):
    @abstractmethod
    def project_dir(self, project_id: str) -> Path:
        ...

    @abstractmethod
    def save_bytes(self, project_id: str, filename: str, data: bytes) -> str:
        """Save bytes, return absolute path."""
        ...

    @abstractmethod
    def file_url(self, absolute_path: str) -> str:
        """Return a URL the browser can fetch."""
        ...
