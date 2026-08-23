from __future__ import annotations

import os
import stat
from pathlib import Path


def check_cookie_file_permissions(path: Path) -> str | None:
    """Return a safe warning when a cookie file is group/world readable."""
    try:
        mode = stat.S_IMODE(path.stat().st_mode)
    except OSError:
        return None
    if os.name == "posix" and mode & 0o044:
        return f"Warning: cookie file is broadly readable: {path}; restrict it to your user if possible."
    return None
