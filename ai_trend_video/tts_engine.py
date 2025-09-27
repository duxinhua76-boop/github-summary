from __future__ import annotations

import asyncio
import os
from dataclasses import dataclass
from typing import List

import edge_tts
import pyttsx3
from moviepy import AudioFileClip
import shutil
import subprocess

from .config import SPEECH_RATE, VOICE_NAME
from .utils import ensure_dir


@dataclass
class TTSSegment:
    text: str
    path: str
    duration_ms: int


async def tts_edge(sentences: List[str], out_dir: str) -> List[TTSSegment]:
    ensure_dir(out_dir)
    segments: List[TTSSegment] = []
    for idx, text in enumerate(sentences):
        out_path = os.path.join(out_dir, f"seg_{idx:03d}.mp3")
        try:
            communicate = edge_tts.Communicate(text=text, voice=VOICE_NAME, rate=SPEECH_RATE)
            await communicate.save(out_path)
            with AudioFileClip(out_path) as ac:
                duration_ms = int(ac.duration * 1000)
            segments.append(TTSSegment(text=text, path=out_path, duration_ms=duration_ms))
        except Exception:
            raise
    return segments


def tts_pyttsx3(sentences: List[str], out_dir: str) -> List[TTSSegment]:
    ensure_dir(out_dir)
    engine = pyttsx3.init()
    engine.setProperty("rate", 180)
    segments: List[TTSSegment] = []
    for idx, text in enumerate(sentences):
        out_path = os.path.join(out_dir, f"seg_{idx:03d}.wav")
        engine.save_to_file(text, out_path)
        engine.runAndWait()
        with AudioFileClip(out_path) as ac:
            duration_ms = int(ac.duration * 1000)
        segments.append(TTSSegment(text=text, path=out_path, duration_ms=duration_ms))
    return segments


def synthesize_sentences(sentences: List[str], out_dir: str) -> List[TTSSegment]:
    try:
        segments = asyncio.run(tts_edge(sentences, out_dir))
        if segments:
            return segments
    except Exception:
        pass
    # Try espeak-ng/espeak CLI
    try:
        segments = tts_espeak(sentences, out_dir)
        if segments:
            return segments
    except Exception:
        pass
    # Fallback to pyttsx3
    return tts_pyttsx3(sentences, out_dir)


def tts_espeak(sentences: List[str], out_dir: str) -> List[TTSSegment]:
    ensure_dir(out_dir)
    espeak_ng = shutil.which("espeak-ng")
    espeak = shutil.which("espeak")
    if not espeak_ng and not espeak:
        raise RuntimeError("espeak not installed")
    voice = "zh"
    rate = "180"
    segments: List[TTSSegment] = []
    for idx, text in enumerate(sentences):
        out_path = os.path.join(out_dir, f"seg_{idx:03d}.wav")
        cmd = None
        if espeak_ng:
            cmd = [espeak_ng, "-v", voice, "-s", rate, "-w", out_path, text]
        else:
            cmd = [espeak, "-v", voice, "-s", rate, "-w", out_path, text]
        try:
            subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            if not os.path.exists(out_path) or os.path.getsize(out_path) == 0:
                raise RuntimeError("espeak output empty")
            with AudioFileClip(out_path) as ac:
                duration_ms = int(ac.duration * 1000)
            segments.append(TTSSegment(text=text, path=out_path, duration_ms=duration_ms))
        except Exception as e:
            # if one sentence fails, continue to next
            continue
    if not segments:
        raise RuntimeError("espeak failed for all sentences")
    return segments

