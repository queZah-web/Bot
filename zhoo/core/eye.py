"""فحص العري المجاني: نموذجين صغار يشتغلون على السيرفر نفسه (بدون مفتاح، والصور ما تطلع لأي خدمة).

- NudeNet: يدوّر على الأجزاء المكشوفة ⋅ OpenNSFW: يقيّم الصورة كلها.
- ملفات النماذج تنزل مرة وحدة من PyPI وتنحفظ يم قاعدة البيانات (data/models)، ونتأكد من بصمتها.
- يكشف الإباحي بس. القتل والتعذيب يحتاجون فحص Claude (systems/scan.py).
"""
from __future__ import annotations

import hashlib
import io
import logging
import subprocess
import threading
import time
import urllib.request
import zipfile
from pathlib import Path

from zhoo.core import ffmpeg

log = logging.getLogger(__name__)

_PYPI = "https://files.pythonhosted.org/packages/"
# الاسم: (الرابط، بصمة الحزمة، الملف داخلها، بصمة النموذج)
MODELS = {
    "nudenet.onnx": (
        _PYPI + "1c/ee/1aa02d44ba958cc77e16ff1e41a0aac5e721037db7bf62b9c9d124917f87/nudenet-3.4.2-py3-none-any.whl",
        "5937dbd84e5d8e5de038f08ffea5a1bb50a08475776bf2b4795914ce0eaf0331", "nudenet/320n.onnx",
        "c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f"),
    "opennsfw.onnx": (
        _PYPI + "fb/9e/a9b10a114931f52afff1e4b6af162b4f7cad59b01e02e54bd3e9ac67e6be/"
        "opennsfw_standalone-0.0.6-py3-none-any.whl",
        "e3357078a9f18c40d5c254f1396f47dcd46a2fbc819138b81f72087e17bec259", "opennsfw_standalone/open-nsfw.onnx",
        "864bb37bf8863564b87eb330ab8c785a79a773f4e7c43cb96db52ed8611305fa"),
}
# أرقام الأصناف بـ NudeNet
_BUTTOCKS, _BREAST, _GENITALS = 2, 3, (4, 6, 14)
SIZE, NSFW_SIZE = 320, 224
RETRY_AFTER = 600          # إذا فشل التنزيل ما نعيده ويه كل صورة

# صورة وحدة بيها النسختين: فوك المربعة لـ NudeNet، وجوه المقصوصة لـ OpenNSFW
_FILTER = (f"split[a][b];[a]scale={SIZE}:{SIZE}:force_original_aspect_ratio=decrease,pad={SIZE}:{SIZE}:0:0:black[x];"
           f"[b]scale=256:256,crop={NSFW_SIZE}:{NSFW_SIZE},pad={SIZE}:{SIZE}:0:0:black[y];[x][y]vstack")

_lock = threading.Lock()
_sessions: tuple | None = None
_failed: tuple[float, str] = (0.0, "")


class EyeError(Exception):
    """kind: lib (المكتبة ناقصة) | ffmpeg | download | image"""
    def __init__(self, kind: str):
        super().__init__(kind)
        self.kind = kind


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _fetch(folder: Path, name: str) -> Path:
    url, wheel_sha, member, model_sha = MODELS[name]
    path = folder / name
    if path.is_file() and _sha(path.read_bytes()) == model_sha:
        return path
    try:
        with urllib.request.urlopen(url, timeout=60) as r:  # noqa: S310 — رابط ثابت https
            wheel = r.read()
        if _sha(wheel) != wheel_sha:
            raise ValueError("بصمة الحزمة مو مطابقة")
        data = zipfile.ZipFile(io.BytesIO(wheel)).read(member)
        if _sha(data) != model_sha:
            raise ValueError("بصمة النموذج مو مطابقة")
        folder.mkdir(parents=True, exist_ok=True)
        part = path.with_suffix(".part")
        part.write_bytes(data)
        part.replace(path)
    except (OSError, ValueError) as e:
        log.warning("ما نزل نموذج الفحص %s: %s", name, e)
        raise EyeError("download")
    return path


def _load(folder: Path) -> tuple:
    global _sessions, _failed
    with _lock:
        if _sessions is not None:
            return _sessions
        if time.monotonic() < _failed[0]:
            raise EyeError(_failed[1])
        try:
            if ffmpeg.path() is None:
                raise EyeError("ffmpeg")
            try:
                import onnxruntime as ort
            except ImportError:
                raise EyeError("lib")
            opts = ort.SessionOptions()
            opts.intra_op_num_threads = opts.inter_op_num_threads = 1    # السيرفر صغير: ما ناخذ كل المعالج
            opts.enable_cpu_mem_arena = False
            _sessions = tuple(ort.InferenceSession(str(_fetch(folder, n)), opts, providers=["CPUExecutionProvider"])
                              for n in MODELS)
        except EyeError as e:
            _failed = (time.monotonic() + RETRY_AFTER, e.kind)
            raise
        return _sessions


def retry_now() -> None:
    global _failed
    _failed = (0.0, "")


def _pixels(image: bytes):
    import numpy as np
    out = subprocess.run([ffmpeg.path(), "-nostdin", "-loglevel", "error", "-i", "pipe:0", "-frames:v", "1",
                          "-filter_complex", _FILTER, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         input=image, capture_output=True, timeout=20, check=False).stdout
    if len(out) != SIZE * SIZE * 2 * 3:
        raise EyeError("image")
    both = np.frombuffer(out, np.uint8).reshape(SIZE * 2, SIZE, 3).astype(np.float32)
    return both[:SIZE], both[SIZE:SIZE + NSFW_SIZE, :NSFW_SIZE]


def decide(genitals: float, breast: float, buttocks: float, nsfw: float) -> bool:
    """الحدود متحفظة: دليل قوي من نموذج واحد، أو دليل متوسط من الاثنين."""
    return (genitals >= 0.45 or breast >= 0.5 or nsfw >= 0.9
            or (nsfw >= 0.6 and max(genitals, breast, buttocks) >= 0.3))


def is_porn(folder: Path, images: list[bytes]) -> bool:
    """يشتغل داخل thread. يرفع EyeError إذا ما گدر يفحص ولا صورة."""
    nude, nsfw = _load(folder)
    import numpy as np
    seen = 0
    for image in images:
        try:
            full, crop = _pixels(image)
        except (EyeError, subprocess.SubprocessError):
            continue
        seen += 1
        out = nude.run(None, {nude.get_inputs()[0].name: (full / 255).transpose(2, 0, 1)[None]})[0][0]
        best = out[4:].max(axis=1)
        blob = (crop[:, :, ::-1] - np.array([104, 117, 123], np.float32))[None]
        score = float(nsfw.run(None, {nsfw.get_inputs()[0].name: blob})[0][0][1])
        if decide(max(float(best[i]) for i in _GENITALS), float(best[_BREAST]), float(best[_BUTTOCKS]), score):
            return True
    if not seen:
        raise EyeError("image")
    return False
