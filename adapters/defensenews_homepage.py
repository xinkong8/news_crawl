import requests
from bs4 import BeautifulSoup
from datetime import datetime
from dateutil.parser import parse as parse_date
from typing import List

from core.models import ArticleMeta, ArticleDetail


class DefenseNewsHomepageAdapter:
    """DefenseNews 主页适配器，专门爬取主页的第一条新闻。"""

    BASE_URL = "https://www.defensenews.com"

    def get_first_article(self) -> ArticleMeta:
        """获取主页第一条新闻的元信息。"""
        resp = requests.get(self.BASE_URL, timeout=10)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "lxml")

        # 查找主页第一条新闻
        # 根据网站结构，主要新闻通常在特定的选择器中
        first_article = None
        
        # 尝试多种可能的选择器来找到第一条新闻
        selectors = [
            "article.card:first-of-type",  # 第一个文章卡片
            ".featured-story",  # 特色故事
            ".hero-story",  # 头条故事
            "article:first-of-type",  # 第一个文章
            ".main-story",  # 主要故事
        ]
        
        for selector in selectors:
            first_article = soup.select_one(selector)
            if first_article:
                break
        
        if not first_article:
            # 如果没有找到特定的结构，就查找第一个包含标题和链接的元素
            first_article = soup.select_one("article")
        
        if not first_article:
            raise ValueError("未能在主页找到新闻文章")

        # 提取标题
        title_tag = first_article.select_one("h1, h2, h3, h4, h5, h6")
        if not title_tag:
            title_tag = first_article.select_one("a")  # 如果没有标题标签，尝试链接文本
        
        if not title_tag:
            raise ValueError("未能找到文章标题")
        
        title = title_tag.get_text(strip=True)

        # 提取链接
        link_tag = first_article.select_one("a")
        if not link_tag:
            raise ValueError("未能找到文章链接")
        
        href = link_tag.get("href")
        if not href:
            raise ValueError("链接为空")
        
        full_url = href if href.startswith("http") else f"{self.BASE_URL}{href}"

        # 提取时间
        date_tag = first_article.select_one("time")
        try:
            date = (
                parse_date(date_tag["datetime"])
                if date_tag and date_tag.get("datetime")
                else datetime.now()
            )
        except Exception:
            date = datetime.now()

        # 提取摘要
        summary_tag = first_article.select_one("p, .summary, .excerpt")
        summary = summary_tag.get_text(strip=True) if summary_tag else ""

        return ArticleMeta(
            title=title,
            url=full_url,
            summary=summary,
            date=date,
        )

    def fetch(self, url: str) -> ArticleDetail:
        """抓取单篇文章正文详情。"""
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "lxml")

        title_tag = soup.select_one("h1")
        title = title_tag.get_text(strip=True) if title_tag else ""

        # 提取正文内容
        body_paras = soup.select("div.article-body p, .content p, .story-body p")
        if not body_paras:
            # 如果没有找到特定的正文选择器，尝试更通用的方法
            body_paras = soup.select("article p, .main-content p")
        
        body_text = "\n".join(p.get_text(" ", strip=True) for p in body_paras)

        # 提取发布时间
        date_tag = soup.select_one("time")
        date = (
            parse_date(date_tag["datetime"])
            if date_tag and date_tag.get("datetime")
            else datetime.now()
        )

        # 提取图片
        images = []
        img_tags = soup.select("div.article-body img, .content img, .story-body img, article img")
        for img in img_tags:
            src = img.get("src")
            if src:
                # 确保图片URL是完整的
                if src.startswith("//"):
                    src = "https:" + src
                elif src.startswith("/"):
                    src = self.BASE_URL + src
                images.append(src)

        # 提取作者
        author_tag = soup.select_one("span.author-name, .author, .byline")
        author = author_tag.get_text(strip=True) if author_tag else None

        meta = ArticleMeta(title=title, url=url, summary=None, date=date)
        return ArticleDetail(meta=meta, body=body_text, images=images, author=author)

    def get_first_article_detail(self) -> ArticleDetail:
        """获取主页第一条新闻的完整详情。"""
        meta = self.get_first_article()
        return self.fetch(meta.url)
