"""File manager for exports and downloads."""

import os
import uuid
from pathlib import Path

from app.config import settings


class FileManager:
    """Manage exported files and downloads."""

    def __init__(self):
        self.export_dir = Path(settings.export_dir)
        self.upload_dir = Path(settings.upload_dir)
        self._ensure_dirs()

    def _ensure_dirs(self):
        self.export_dir.mkdir(parents=True, exist_ok=True)
        self.upload_dir.mkdir(parents=True, exist_ok=True)

    def get_export_path(self, filename: str) -> Path:
        """Get full path for an export file."""
        return self.export_dir / filename

    def generate_export_filename(self, base_name: str, extension: str) -> str:
        """Generate a unique export filename."""
        token = str(uuid.uuid4())[:8]
        safe_name = "".join(c if c.isalnum() or c in "-_." else "_" for c in base_name)
        return f"webvault-{safe_name}-{token}.{extension}"

    def get_file_size(self, filepath: Path) -> int:
        """Get file size in bytes."""
        return filepath.stat().st_size if filepath.exists() else 0

    def cleanup_old_exports(self, max_age_hours: int = 24):
        """Remove export files older than max_age_hours."""
        import time

        cutoff = time.time() - (max_age_hours * 3600)
        for f in self.export_dir.iterdir():
            if f.is_file() and f.stat().st_mtime < cutoff:
                f.unlink()


file_manager = FileManager()
