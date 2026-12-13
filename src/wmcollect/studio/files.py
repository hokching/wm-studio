"""Find attached reference files without inventing the ones that are absent."""

from __future__ import annotations

from pathlib import Path


def locate(root: Path, filename: str, repo_paths: list[str] | None = None) -> tuple[Path | None, str]:
    """Return ``(path, source)`` where source is ``upload``, ``repository``, or ``absent``."""
    root = Path(root)
    uploads = [
        root / "uploads" / filename,
        Path("/agent/uploads") / filename,
        Path("/uploads") / filename,
    ]
    for path in uploads:
        if path.is_file():
            return path, "upload"
    search = list(repo_paths) if repo_paths else [f"reference/{filename}"]
    seen: set[str] = set()
    for relative in search:
        if relative in seen:
            continue
        seen.add(relative)
        path = root / relative
        if path.is_file():
            return path, "repository"
    direct = root / filename
    if direct.is_file():
        return direct, "repository"
    return None, "absent"
