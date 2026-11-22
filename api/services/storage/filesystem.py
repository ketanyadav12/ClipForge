from pathlib import Path
from api.services.storage.base import BaseStorage


class FileSystemStorage(BaseStorage):
    def __init__(self, base_path: str):
        self.base = Path(base_path)
        self.base.mkdir(parents=True, exist_ok=True)

    def project_dir(self, project_id: str) -> Path:
        d = self.base / project_id
        d.mkdir(parents=True, exist_ok=True)
        return d

    def save_bytes(self, project_id: str, filename: str, data: bytes) -> str:
        dest = self.project_dir(project_id) / filename
        dest.write_bytes(data)
        return str(dest)

    def file_url(self, absolute_path: str) -> str:
        # Served via /files/ static route in Phase 4; for now return API endpoint
        rel = Path(absolute_path).relative_to(self.base)
        return f"/storage/{rel.as_posix()}"
