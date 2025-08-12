#!/usr/bin/env python3
"""
DefenseNews主页第一条新闻爬虫
专门用于爬取DefenseNews主页的第一条新闻，支持中文翻译
"""

import argparse
import os
from pathlib import Path
from typing import List

from adapters.defensenews_homepage import DefenseNewsHomepageAdapter
from core.exporter import export_docx
from core.models import ArticleDetail
from utils.translator import get_translator_from_env, TranslatorFactory, translate_article_content


def crawl_homepage_first_news(translate: bool = False, translator_model: str = None, api_key: str = None) -> ArticleDetail:
    """爬取DefenseNews主页第一条新闻的详细信息。
    
    Args:
        translate: 是否翻译为中文
        translator_model: 翻译模型名称 (deepseek, doubao, zhipu)
        api_key: API密钥
    """
    adapter = DefenseNewsHomepageAdapter()
    
    try:
        print("正在爬取DefenseNews主页第一条新闻...")
        article = adapter.get_first_article_detail()
        print(f"成功获取文章: {article.meta.title}")
        
        # 如果需要翻译
        if translate:
            translator = None
            
            # 优先使用指定的翻译器
            if translator_model and api_key:
                try:
                    translator = TranslatorFactory.create_translator(translator_model, api_key)
                    print(f"使用 {translator_model} 进行翻译...")
                except Exception as e:
                    print(f"创建翻译器失败: {e}")
            
            # 如果没有指定翻译器，尝试从环境变量获取
            if not translator:
                translator = get_translator_from_env()
                if translator:
                    print("从环境变量获取翻译器配置...")
                else:
                    print("未找到翻译器配置，请设置API密钥或环境变量")
                    return article
            
            # 执行翻译
            try:
                translated_title, translated_body = translate_article_content(
                    article.meta.title, article.body, translator
                )
                
                # 更新文章对象
                article.meta.title_zh = translated_title
                article.body_zh = translated_body
                
                # 翻译作者名（如果存在）
                if article.author:
                    article.author_zh = translator.translate(article.author)
                
                # 翻译摘要（如果存在）
                if article.meta.summary:
                    article.meta.summary_zh = translator.translate(article.meta.summary)
                
                print("翻译完成！")
                
            except Exception as e:
                print(f"翻译失败: {e}")
                print("将使用原文内容")
        
        return article
        
    except Exception as e:
        print(f"爬取失败: {e}")
        raise


def main():
    parser = argparse.ArgumentParser(description="DefenseNews主页第一条新闻爬虫")
    parser.add_argument("--outfile", default="homepage_news.docx", help="输出 Word 文件路径")
    parser.add_argument("--show-info", action="store_true", help="显示文章详细信息")
    parser.add_argument("--translate", action="store_true", help="翻译为中文")
    parser.add_argument("--translator", choices=["deepseek", "doubao", "zhipu"], 
                       help="指定翻译模型 (deepseek, doubao, zhipu)")
    parser.add_argument("--api-key", help="翻译API密钥")
    parser.add_argument("--no-chinese", action="store_true", help="导出时不使用中文内容（即使已翻译）")
    args = parser.parse_args()

    # 爬取文章
    article = crawl_homepage_first_news(
        translate=args.translate,
        translator_model=args.translator,
        api_key=args.api_key
    )
    
    # 显示文章信息
    if args.show_info:
        print("\n" + "="*50)
        # 显示原文信息
        print(f"原文标题: {article.meta.title}")
        print(f"URL: {article.meta.url}")
        print(f"发布时间: {article.meta.date}")
        print(f"作者: {article.author or '未知'}")
        print(f"摘要: {article.meta.summary or '无摘要'}")
        print(f"图片数量: {len(article.images)}")
        print(f"正文长度: {len(article.body)} 字符")
        
        # 显示翻译信息
        if article.meta.title_zh:
            print("\n--- 翻译内容 ---")
            print(f"中文标题: {article.meta.title_zh}")
            if article.author_zh:
                print(f"作者(中文): {article.author_zh}")
            if article.meta.summary_zh:
                print(f"摘要(中文): {article.meta.summary_zh}")
            print(f"正文(中文)长度: {len(article.body_zh)} 字符")
        print("="*50)

    # 导出到Word文档
    articles: List[ArticleDetail] = [article]
    Path(args.outfile).parent.mkdir(parents=True, exist_ok=True)
    
    # 确定是否使用中文内容
    use_chinese = args.translate and not args.no_chinese
    export_docx(articles, args.outfile, use_chinese=use_chinese)

    content_type = "中文" if use_chinese and article.meta.title_zh else "英文"
    print(f"\n完成！文章已导出至: {args.outfile} ({content_type}版本)")


if __name__ == "__main__":
    main()
