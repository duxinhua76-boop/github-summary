from __future__ import annotations

import os
from typing import List, Tuple

from moviepy import AudioFileClip, ImageClip, VideoClip, CompositeAudioClip, CompositeVideoClip, concatenate_videoclips
from PIL import Image, ImageDraw, ImageFont
import uuid

from .config import CANVAS_SIZE, TARGET_FPS, TEXT_COLOR, VIDEO_BG_COLOR
from .tts_engine import TTSSegment
from .utils import ensure_dir


def _render_text_image(text: str, width: int, height: int) -> str:
    img = Image.new("RGB", (width, height), VIDEO_BG_COLOR)
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("arial.ttf", 42)
    except Exception:
        font = ImageFont.load_default()

    margin = 60
    max_width = width - margin * 2
    lines = []
    words = text.split()
    line = ""
    for w in words:
        trial = (line + " " + w).strip()
        if draw.textlength(trial, font=font) <= max_width:
            line = trial
        else:
            lines.append(line)
            line = w
    if line:
        lines.append(line)

    y = (height - len(lines) * 54) // 2
    for l in lines:
        tw = draw.textlength(l, font=font)
        x = (width - tw) // 2
        draw.text((x, y), l, fill=TEXT_COLOR, font=font)
        y += 54

    tmp_dir = "/workspace/tmp_subtitles"
    ensure_dir(tmp_dir)
    tmp_path = os.path.join(tmp_dir, f"subtitle_{uuid.uuid4().hex}.jpg")
    img.save(tmp_path, format="JPEG", quality=92)
    return tmp_path


def make_subtitle_clip(text: str, duration: float) -> VideoClip:
    path = _render_text_image(text, CANVAS_SIZE[0], CANVAS_SIZE[1])
    clip = ImageClip(path).with_duration(duration)
    return clip


def make_image_clip(image_path: str, duration: float) -> VideoClip:
    img = ImageClip(image_path).with_duration(duration)
    img = img.resize(width=CANVAS_SIZE[0]).on_color(size=CANVAS_SIZE, color=VIDEO_BG_COLOR, pos=("center", "center"))
    return img


def build_video_for_segments(segments: List[TTSSegment], image_paths: List[str], out_path: str) -> str:
    ensure_dir(os.path.dirname(out_path))
    clips: List[VideoClip] = []
    audio_clips: List[AudioFileClip] = []

    img_cycle = list(image_paths) if image_paths else []
    img_idx = 0

    for seg in segments:
        dur = max(0.6, seg.duration_ms / 1000.0)
        if img_cycle:
            clip = make_image_clip(img_cycle[img_idx % len(img_cycle)], dur)
            img_idx += 1
        else:
            clip = make_subtitle_clip(seg.text, dur)
        clips.append(clip)
        audio_clips.append(AudioFileClip(seg.path))

    video = concatenate_videoclips(clips, method="compose")
    audio = CompositeAudioClip(audio_clips)
    video = video.with_audio(audio)

    video.write_videofile(
        out_path,
        fps=TARGET_FPS,
        codec="libx264",
        audio_codec="aac",
        preset="medium",
        threads=2,
        temp_audiofile=os.path.join(os.path.dirname(out_path), "temp-audio.m4a"),
        remove_temp=True,
    )
    return out_path

