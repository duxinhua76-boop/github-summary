import os


GITHUB_API_BASE = "https://api.github.com"
DEFAULT_GITHUB_QUERY = (
    "(ai OR artificial intelligence OR machine learning OR deep learning OR LLM OR generative)"
)

VOICE_NAME = os.getenv("VOICE_NAME", "zh-CN-XiaoxiaoNeural")
SPEECH_RATE = os.getenv("SPEECH_RATE", "0%")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

REQUEST_TIMEOUT_SEC = 20
MAX_README_BYTES = 2_000_000
MAX_IMAGES_PER_REPO = 10
MAX_SENTENCE_DURATION_SEC = 18
TARGET_FPS = 30
CANVAS_SIZE = (1280, 720)
VIDEO_BG_COLOR = (16, 16, 16)
TEXT_COLOR = (240, 240, 240)
FONT_PATH = None  # 可选自定义中文字体路径

