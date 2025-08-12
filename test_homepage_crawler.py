#!/usr/bin/env python3
"""
测试脚本，用于验证DefenseNews主页爬虫和翻译功能是否正常工作
"""

import os
from adapters.defensenews_homepage import DefenseNewsHomepageAdapter
from utils.translator import get_translator_from_env, TranslatorFactory


def test_homepage_crawler():
    """测试主页爬虫功能"""
    print("开始测试DefenseNews主页爬虫...")
    
    try:
        adapter = DefenseNewsHomepageAdapter()
        
        # 测试获取第一条新闻元信息
        print("1. 获取主页第一条新闻元信息...")
        meta = adapter.get_first_article()
        print(f"   标题: {meta.title}")
        print(f"   URL: {meta.url}")
        print(f"   发布时间: {meta.date}")
        print(f"   摘要: {meta.summary[:100]}..." if meta.summary else "   摘要: 无")
        
        # 测试获取完整文章详情
        print("\n2. 获取完整文章详情...")
        detail = adapter.fetch(meta.url)
        print(f"   正文长度: {len(detail.body)} 字符")
        print(f"   作者: {detail.author or '未知'}")
        print(f"   图片数量: {len(detail.images)}")
        
        # 显示正文前200字符作为预览
        if detail.body:
            preview = detail.body[:200] + "..." if len(detail.body) > 200 else detail.body
            print(f"   正文预览: {preview}")
        
        print("\n✅ 爬虫测试成功！")
        return detail
        
    except Exception as e:
        print(f"\n❌ 爬虫测试失败: {e}")
        import traceback
        traceback.print_exc()
        return None


def test_translation(article):
    """测试翻译功能"""
    print("\n开始测试翻译功能...")
    
    # 检查环境变量
    translator = get_translator_from_env()
    if not translator:
        print("⚠️ 未找到翻译API配置，跳过翻译测试")
        print("请设置环境变量: DEEPSEEK_API_KEY, DOUBAO_API_KEY, 或 ZHIPU_API_KEY")
        return False
    
    try:
        # 测试翻译标题
        print("3. 测试标题翻译...")
        test_title = "Breaking: Pentagon Awards $7.8 Billion in Missile Contracts"
        translated_title = translator.translate(test_title)
        print(f"   原文: {test_title}")
        print(f"   译文: {translated_title}")
        
        # 测试翻译短文本
        print("\n4. 测试短文本翻译...")
        test_text = "The Pentagon ordered thousands of new missiles for the Air Force, Navy and a host of allies, including NATO nations, Ukraine and Israel, among others."
        translated_text = translator.translate(test_text)
        print(f"   原文: {test_text}")
        print(f"   译文: {translated_text}")
        
        print("\n✅ 翻译测试成功！")
        return True
        
    except Exception as e:
        print(f"\n❌ 翻译测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主测试函数"""
    print("=" * 60)
    print("DefenseNews 主页爬虫和翻译功能测试")
    print("=" * 60)
    
    # 测试爬虫
    article = test_homepage_crawler()
    if not article:
        return
    
    # 测试翻译
    test_translation(article)
    
    print("\n" + "=" * 60)
    print("测试完成！")
    print("如需测试完整翻译功能，请运行:")
    print("python crawl_homepage.py --translate --show-info")
    print("=" * 60)


if __name__ == "__main__":
    main()
