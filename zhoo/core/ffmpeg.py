"""مكان برنامج ffmpeg: المثبت بالنظام، وإلا النسخة الجاهزة من مكتبة imageio-ffmpeg."""
from __future__ import annotations

import shutil
from functools import lru_cache


@lru_cache(maxsize=1)
def path() -> str | None:
    found = shutil.which("ffmpeg")
    if found:
        return found
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:  # noqa: BLE001 — المكتبة ناقصة أو ماكو نسخة لهذا الجهاز
        return None
