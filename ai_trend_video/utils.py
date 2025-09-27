import os
import re
import subprocess
from typing import Iterable, List


def ensure_dir(path: str) -> None:
    os.makedirs(path, exist_ok=True)


def slugify(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-z0-9\-_.]+", "-", text)
    text = re.sub(r"-+", "-", text).strip("-")
    return text or "item"


def split_sentences(text: str) -> List[str]:
    parts = re.split(r"(?<=[。！？!?.])\s+", text.strip())
    return [p.strip() for p in parts if p.strip()]


def which(cmd: str) -> str | None:
    from shutil import which as swhich

    return swhich(cmd)


def check_ffmpeg_available() -> bool:
    if which("ffmpeg") and which("ffprobe"):
        return True
    try:
        subprocess.run(["ffmpeg", "-version"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run(["ffprobe", "-version"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True
    except Exception:
        return False


def chunk_text(text: str, max_chars: int = 800) -> List[str]:
    paragraphs = [p.strip() for p in text.splitlines() if p.strip()]
    chunks: List[str] = []
    current: List[str] = []
    current_len = 0
    for p in paragraphs:
        if current_len + len(p) + 1 > max_chars and current:
            chunks.append("\n".join(current))
            current = [p]
            current_len = len(p)
        else:
            current.append(p)
            current_len += len(p) + 1
    if current:
        chunks.append("\n".join(current))
    return chunks

