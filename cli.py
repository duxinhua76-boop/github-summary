import argparse
import datetime as dt
import os
from dotenv import load_dotenv

from ai_trend_video.pipeline import run_daily_pipeline


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="AI 趋势解说视频生成器")
    parser.add_argument("--limit", type=int, default=3, help="处理的项目数量")
    parser.add_argument("--days", type=int, default=2, help="查询最近多少天内的项目")
    parser.add_argument("--lang", type=str, default="zh", choices=["zh", "en"], help="输出语言")
    parser.add_argument("--outdir", type=str, default="output", help="输出目录")
    parser.add_argument("--date", type=str, default=dt.date.today().isoformat(), help="运行日期，用于输出分目录")
    return parser.parse_args()


def main() -> None:
    load_dotenv()
    args = parse_args()
    os.makedirs(args.outdir, exist_ok=True)
    run_daily_pipeline(limit=args.limit, days=args.days, language=args.lang, base_output_dir=args.outdir, run_date=args.date)


if __name__ == "__main__":
    main()

