from __future__ import annotations

import io
import os
import re
from dataclasses import dataclass
from typing import List, Optional, Tuple

import requests
from bs4 import BeautifulSoup
from markdown import markdown
from PIL import Image

from .config import MAX_README_BYTES, MAX_IMAGES_PER_REPO
from .utils import ensure_dir


@dataclass
class ReadmeAssets:
    text: str
    image_paths: List[str]


def markdown_to_text(md: str) -> str:
    html = markdown(md)
    soup = BeautifulSoup(html, "html.parser")
    # 移除代码块
    for tag in soup(["code", "pre"]):
        tag.decompose()
    text = soup.get_text("\n")
    # 规整多余空行
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def resolve_image_url(base_html_url: str, img_src: str) -> Optional[str]:
    if img_src.startswith("http://") or img_src.startswith("https://"):
        return img_src
    # GitHub 相对路径图片，直接拼原始内容 URL 可能复杂，此处简单用页面原始地址的 raw 链接规则
    # 将 .../blob/<branch>/path.png -> .../raw/<branch>/path.png
    if "/blob/" in base_html_url:
        raw_base = base_html_url.replace("/blob/", "/raw/")
        if img_src.startswith("/"):
            # 仓库根路径
            parts = raw_base.split("/raw/")
            if len(parts) >= 2:
                left = parts[0]
                branch_and_path = parts[1].split("/", 1)[0]
                branch = branch_and_path
                return f"{left}/raw/{branch}{img_src}"
        else:
            # 相对路径
            return f"{raw_base.rsplit('/', 1)[0]}/{img_src}"
    return None


def download_and_save_image(url: str, out_dir: str, index: int) -> Optional[str]:
    try:
        r = requests.get(url, timeout=20)
        r.raise_for_status()
        content = r.content
        if len(content) > MAX_README_BYTES:
            return None
        img = Image.open(io.BytesIO(content)).convert("RGB")
        ensure_dir(out_dir)
        out_path = os.path.join(out_dir, f"img_{index:02d}.jpg")
        img.save(out_path, format="JPEG", quality=90)
        return out_path
    except Exception:
        return None


def extract_assets_from_readme(md: str, repo_html_readme_url: Optional[str], out_dir: str) -> ReadmeAssets:
    text = markdown_to_text(md)
    html = markdown(md)
    soup = BeautifulSoup(html, "html.parser")
    images: List[str] = []
    index = 0
    for img in soup.find_all("img"):
        if len(images) >= MAX_IMAGES_PER_REPO:
            break
        src = img.get("src") or ""
        url = None
        if repo_html_readme_url and src:
            url = resolve_image_url(repo_html_readme_url, src)
        if not url and src and src.startswith("http"):
            url = src
        if url:
            saved = download_and_save_image(url, out_dir, index)
            if saved:
                images.append(saved)
                index += 1
    return ReadmeAssets(text=text, image_paths=images)

