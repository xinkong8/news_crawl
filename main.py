import argparse
import importlib
from datetime import datetime
from pathlib import Path
from typing import List

import yaml

from core.exporter import export_docx
from core.models import ArticleDetail


def load_adapter(source_key: str):
    """根据配置加载指定新闻源适配器类并实例化。"""
    with open("configs/sources.yml", "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)

    src_cfg = cfg.get(source_key)
    if not src_cfg:
        raise ValueError(f"未找到新闻源 {source_key} 的配置。")

    module_path, class_name = src_cfg["adapter"].split(":")
    module = importlib.import_module(module_path)
    return getattr(module, class_name)()


def crawl_sources(
    sources: List[str],
    topics: List[str],
    start_date: datetime,
    end_date: datetime,
) -> List[ArticleDetail]:
    """遍历新闻源和主题，抓取符合条件的文章详情。"""

    all_articles: List[ArticleDetail] = []
    for src in sources:
        adapter = load_adapter(src)
        for topic in topics:
            try:
                metas = adapter.search(topic, start_date, end_date)
            except Exception as e:
                print(f"[WARN] 搜索 {src}/{topic} 失败: {e}")
                continue

            for meta in metas:
                try:
                    detail = adapter.fetch(meta.url)
                    all_articles.append(detail)
                except Exception as e:
                    print(f"[WARN] 抓取文章 {meta.url} 失败: {e}")
    return all_articles


def main():
    parser = argparse.ArgumentParser(description="多新闻源爬虫 CLI")
    parser.add_argument(
        "--sources", required=True, help="逗号分隔的新闻源 key，例如 defensenews"
    )
    parser.add_argument("--topics", required=True, help="逗号分隔的主题 key，如 air,land")
    parser.add_argument("--start", required=True, help="开始日期 YYYY-MM-DD")
    parser.add_argument("--end", required=True, help="结束日期 YYYY-MM-DD")
    parser.add_argument("--outfile", default="result.docx", help="输出 Word 文件路径")
    args = parser.parse_args()

    sources = [s.strip() for s in args.sources.split(",") if s.strip()]
    topics = [t.strip() for t in args.topics.split(",") if t.strip()]

    start_date = datetime.strptime(args.start, "%Y-%m-%d")
    end_date = datetime.strptime(args.end, "%Y-%m-%d")

    # 抓取
    articles = crawl_sources(sources, topics, start_date, end_date)

    # 导出
    Path(args.outfile).parent.mkdir(parents=True, exist_ok=True)
    export_docx(articles, args.outfile)

    print(f"完成，共抓取 {len(articles)} 篇文章，已导出至 {args.outfile}")


if __name__ == "__main__":
    main() 