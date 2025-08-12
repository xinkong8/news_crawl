import requests
from bs4 import BeautifulSoup
from datetime import datetime
from dateutil.parser import parse as parse_date
from typing import List

from core.models import ArticleMeta, ArticleDetail


class DefenseNewsAdapter:
    """DefenseNews 网站适配器，支持按主题与日期区间抓取文章。"""

    BASE_URL = "https://www.defensenews.com"

    # 站内主题路径映射，可按需补充
    TOPIC_PATH = {
        "air": "air",
        "land": "land",
        "naval": "naval",
        "space": "space",
        "pentagon": "pentagon",
    }

    def search(
        self, topic: str, start_date: datetime, end_date: datetime
    ) -> List[ArticleMeta]:
        """返回满足条件的文章元信息列表。"""
        path = self.TOPIC_PATH.get(topic.lower())
        if not path:
            raise ValueError(f"Unsupported topic {topic}")

        url = f"{self.BASE_URL}/{path}/"
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "lxml")

        metas: List[ArticleMeta] = []
        for card in soup.select("article.card"):
            title_tag = card.select_one("h5.card-title, h4.card-title, h3.card-title")
            if not title_tag:
                continue
            title = title_tag.get_text(strip=True)

            link_tag = title_tag.find("a")
            href = link_tag["href"] if link_tag else None
            if not href:
                continue
            full_url = href if href.startswith("http") else f"{self.BASE_URL}{href}"

            # 时间
            date_tag = card.select_one("time")
            try:
                date = (
                    parse_date(date_tag["datetime"]).date()
                    if date_tag and date_tag.get("datetime")
                    else None
                )
            except Exception:
                date = None
            if not date:
                continue

            if not (start_date.date() <= date <= end_date.date()):
                continue

            summary_tag = card.select_one("div.card-body p")
            summary = summary_tag.get_text(strip=True) if summary_tag else ""

            metas.append(
                ArticleMeta(
                    title=title,
                    url=full_url,
                    summary=summary,
                    date=datetime.combine(date, datetime.min.time()),
                )
            )
        return metas

    def fetch(self, url: str) -> ArticleDetail:
        """抓取单篇文章正文详情。"""
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "lxml")

        title_tag = soup.select_one("h1")
        title = title_tag.get_text(strip=True) if title_tag else ""

        body_paras = soup.select("div.article-body p")
        body_text = "\n".join(p.get_text(" ", strip=True) for p in body_paras)

        date_tag = soup.select_one("time")
        date = (
            parse_date(date_tag["datetime"])
            if date_tag and date_tag.get("datetime")
            else datetime.now()
        )

        images = [img["src"] for img in soup.select("div.article-body img") if img.get("src")]

        author_tag = soup.select_one("span.author-name")
        author = author_tag.get_text(strip=True) if author_tag else None

        meta = ArticleMeta(title=title, url=url, summary=None, date=date)
        return ArticleDetail(meta=meta, body=body_text, images=images, author=author) 