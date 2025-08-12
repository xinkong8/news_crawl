from typing import List

from docx import Document

from .models import ArticleDetail


def export_docx(articles: List[ArticleDetail], outfile: str, use_chinese: bool = True) -> None:
    """将文章列表导出为 Word 文档 (.docx)。
    
    Args:
        articles: 文章列表
        outfile: 输出文件路径
        use_chinese: 是否优先使用中文内容，默认为True
    """

    doc = Document()
    doc.add_heading("新闻爬取结果", 0)

    for article in articles:
        # 标题 - 优先使用中文
        title = article.meta.title_zh if (use_chinese and article.meta.title_zh) else article.meta.title
        doc.add_heading(title, level=1)

        # 基本信息
        doc.add_paragraph(f"来源: {article.meta.url}")
        doc.add_paragraph(f"日期: {article.meta.date.strftime('%Y-%m-%d')}")
        
        # 作者信息
        if article.author:
            author = article.author_zh if (use_chinese and article.author_zh) else article.author
            doc.add_paragraph(f"作者: {author}")

        # 摘要 - 优先使用中文
        summary = None
        if use_chinese and article.meta.summary_zh:
            summary = article.meta.summary_zh
        elif article.meta.summary:
            summary = article.meta.summary
            
        if summary:
            doc.add_paragraph(summary, style="Intense Quote")

        # 正文 - 优先使用中文
        body = article.body_zh if (use_chinese and article.body_zh) else article.body
        doc.add_paragraph(body)
        
        # 如果有翻译内容，添加原文链接
        if use_chinese and (article.meta.title_zh or article.body_zh):
            doc.add_paragraph()
            doc.add_paragraph("原文链接: " + article.meta.url, style="Caption")

        # 分页符
        doc.add_page_break()

    doc.save(outfile) 