AI 趋势解说视频生成器

概述
本工具每天早上从 GitHub 获取最热门的 AI 相关项目，为每个项目自动生成中文讲解词（背景与痛点、项目能力、技术架构、部署与上手），合成语音，组合 README 图片与文字生成配套视频，最后将音视频对齐导出为 mp4 文件。

功能
- 获取 GitHub 最近热门 AI 项目（可配置时间窗口与数量）
- 解析项目 README，提取文本与图片
- 生成中文讲解词（可选调用大模型，或使用模板回退）
- 按句合成 TTS 语音（优先使用 edge-tts，回退为离线 pyttsx3）
- 根据句子时长对齐画面，使用 README 图片或自动生成字幕画面
- 导出 H.264 + AAC 编码的 mp4 视频

快速开始
1) 准备环境
```
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

2) 可选：复制环境变量样例并填写密钥
```
cp .env.example .env
# 编辑 .env 填写 OPENAI_API_KEY 与 GITHUB_TOKEN（可选）
```

3) 运行
```
python cli.py --limit 3 --days 2 --lang zh --outdir output
```

依赖
- 需要安装 ffmpeg（用于视频与音频处理）
  - Debian/Ubuntu: `sudo apt-get update && sudo apt-get install -y ffmpeg`
  - macOS (brew): `brew install ffmpeg`
  - 若无法安装，将退化输出纯音频或失败

配置说明
- OPENAI_API_KEY（可选）：存在时使用大模型生成更高质量讲解词，否则使用模板生成
- GITHUB_TOKEN（可选）：提升 GitHub API 速率限制
- 语音：默认使用 edge-tts 的 `zh-CN-XiaoxiaoNeural`，可在 `ai_trend_video/config.py` 修改

输出
- 默认输出在 `output/YYYY-MM-DD/OWNER-REPO.mp4`，并保留中间资产（音频片段、字幕、封面等）

许可
MIT

# github-summary