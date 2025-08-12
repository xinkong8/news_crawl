from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional


@dataclass
class ArticleMeta:
    """列表页提取到的元信息"""

    title: str
    url: str
    summary: Optional[str]
    date: datetime
    # 翻译后的中文内容
    title_zh: Optional[str] = None
    summary_zh: Optional[str] = None


@dataclass
class ArticleDetail:
    """文章正文详情"""

    meta: ArticleMeta
    body: str
    images: List[str]
    author: Optional[str] = None
    # 翻译后的中文内容
    body_zh: Optional[str] = None
    author_zh: Optional[str] = None 