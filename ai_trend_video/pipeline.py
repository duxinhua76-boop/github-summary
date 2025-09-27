from __future__ import annotations

import os
from dataclasses import asdict
from typing import List

from .github_fetcher import Repo, fetch_readme, search_trending_ai
from .readme_parser import extract_assets_from_readme
from .script_generator import generate_script, script_to_sentences
from .tts_engine import synthesize_sentences
from .video_builder import build_video_for_segments
from .utils import ensure_dir, slugify, check_ffmpeg_available


def run_daily_pipeline(limit: int, days: int, language: str, base_output_dir: str, run_date: str) -> None:
    if not check_ffmpeg_available():
        print("[WARN] ffmpeg/ffprobe 未找到，视频合成可能失败。请先安装 ffmpeg。")

    repos: List[Repo] = search_trending_ai(days=days, limit=limit)
    print(f"[INFO] 命中 {len(repos)} 个候选项目")
    out_dir = os.path.join(base_output_dir, run_date)
    ensure_dir(out_dir)

    for repo in repos:
        owner, name = repo.full_name.split("/")
        repo_dir = os.path.join(out_dir, slugify(repo.full_name))
        ensure_dir(repo_dir)
        print(f"[INFO] 处理 {repo.full_name} -> {repo_dir}")

        md = fetch_readme(owner, name, repo.default_branch)
        if not md:
            print("[WARN] 未找到 README，跳过图片提取")
            readme_text = ""
            image_paths: List[str] = []
        else:
            assets = extract_assets_from_readme(md, f"https://github.com/{repo.full_name}/blob/{repo.default_branch}/README.md", os.path.join(repo_dir, "images"))
            readme_text = assets.text
            image_paths = assets.image_paths

        script = generate_script(asdict(repo), readme_text, language=language)
        sentences = script_to_sentences(script)

        audio_dir = os.path.join(repo_dir, "audio")
        segments = synthesize_sentences(sentences, audio_dir)

        video_path = os.path.join(repo_dir, f"{slugify(repo.full_name)}.mp4")
        result = build_video_for_segments(segments, image_paths, video_path)
        print(f"[OK] 导出: {result}")

