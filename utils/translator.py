"""
翻译模块，支持多种中国大模型API进行英文到中文的翻译
支持DeepSeek、豆包、智谱AI等模型
"""

import requests
import json
import os
from typing import Optional, Dict, Any
from abc import ABC, abstractmethod


class BaseTranslator(ABC):
    """翻译器基类"""
    
    @abstractmethod
    def translate(self, text: str) -> str:
        """翻译文本从英文到中文"""
        pass


class DeepSeekTranslator(BaseTranslator):
    """DeepSeek翻译器"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.deepseek.com/v1/chat/completions"
    
    def translate(self, text: str) -> str:
        """使用DeepSeek API翻译文本"""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        prompt = f"""请将以下英文新闻翻译成中文，保持原文的格式和结构，确保翻译准确、流畅、符合中文表达习惯：

{text}

请只返回翻译后的中文内容，不要添加任何解释或说明。"""
        
        data = {
            "model": "deepseek-chat",
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": 0.1,
            "max_tokens": 4000
        }
        
        try:
            response = requests.post(self.base_url, headers=headers, json=data, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            translated_text = result["choices"][0]["message"]["content"].strip()
            return translated_text
            
        except Exception as e:
            print(f"DeepSeek翻译失败: {e}")
            return text  # 翻译失败时返回原文


class DoubaoTranslator(BaseTranslator):
    """豆包翻译器"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://ark.cn-beijing.volces.com/api/v3/chat/completions"
    
    def translate(self, text: str) -> str:
        """使用豆包API翻译文本"""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        prompt = f"""请将以下英文新闻翻译成中文，保持原文的格式和结构，确保翻译准确、流畅、符合中文表达习惯：

{text}

请只返回翻译后的中文内容，不要添加任何解释或说明。"""
        
        data = {
            "model": "doubao-pro-32k",
            "messages": [
                {
                    "role": "user", 
                    "content": prompt
                }
            ],
            "temperature": 0.1,
            "max_tokens": 4000
        }
        
        try:
            response = requests.post(self.base_url, headers=headers, json=data, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            translated_text = result["choices"][0]["message"]["content"].strip()
            return translated_text
            
        except Exception as e:
            print(f"豆包翻译失败: {e}")
            return text  # 翻译失败时返回原文


class ZhipuTranslator(BaseTranslator):
    """智谱AI翻译器"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://open.bigmodel.cn/api/paas/v4/chat/completions"
    
    def translate(self, text: str) -> str:
        """使用智谱AI翻译文本"""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        prompt = f"""请将以下英文新闻翻译成中文，保持原文的格式和结构，确保翻译准确、流畅、符合中文表达习惯：

{text}

请只返回翻译后的中文内容，不要添加任何解释或说明。"""
        
        data = {
            "model": "glm-4",
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": 0.1,
            "max_tokens": 4000
        }
        
        try:
            response = requests.post(self.base_url, headers=headers, json=data, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            translated_text = result["choices"][0]["message"]["content"].strip()
            return translated_text
            
        except Exception as e:
            print(f"智谱AI翻译失败: {e}")
            return text  # 翻译失败时返回原文


class SimpleTranslator(BaseTranslator):
    """简单翻译器，使用免费的翻译服务"""
    
    def __init__(self):
        pass
    
    def translate(self, text: str) -> str:
        """简单翻译实现 - 这里可以集成免费翻译服务"""
        # 这里可以集成Google Translate、百度翻译等免费服务
        # 目前返回提示信息
        return f"[需要翻译] {text}"


class TranslatorFactory:
    """翻译器工厂类"""
    
    SUPPORTED_MODELS = {
        "deepseek": DeepSeekTranslator,
        "doubao": DoubaoTranslator,
        "zhipu": ZhipuTranslator,
        "simple": SimpleTranslator,
    }
    
    @classmethod
    def create_translator(cls, model_name: str, api_key: str) -> BaseTranslator:
        """创建翻译器实例"""
        model_name = model_name.lower()
        if model_name not in cls.SUPPORTED_MODELS:
            raise ValueError(f"不支持的模型: {model_name}. 支持的模型: {list(cls.SUPPORTED_MODELS.keys())}")
        
        translator_class = cls.SUPPORTED_MODELS[model_name]
        return translator_class(api_key)


def get_translator_from_env() -> Optional[BaseTranslator]:
    """从环境变量获取翻译器配置"""
    # 按优先级检查环境变量
    if os.getenv("DEEPSEEK_API_KEY"):
        return DeepSeekTranslator(os.getenv("DEEPSEEK_API_KEY"))
    elif os.getenv("DOUBAO_API_KEY"):
        return DoubaoTranslator(os.getenv("DOUBAO_API_KEY"))
    elif os.getenv("ZHIPU_API_KEY"):
        return ZhipuTranslator(os.getenv("ZHIPU_API_KEY"))
    else:
        return None


def translate_article_content(title: str, body: str, translator: BaseTranslator) -> tuple[str, str]:
    """翻译文章标题和正文"""
    print("正在翻译文章标题...")
    translated_title = translator.translate(title)
    
    print("正在翻译文章正文...")
    # 如果正文太长，分段翻译
    if len(body) > 3000:
        paragraphs = body.split('\n')
        translated_paragraphs = []
        
        for i, paragraph in enumerate(paragraphs):
            if paragraph.strip():
                print(f"翻译段落 {i+1}/{len(paragraphs)}")
                translated_paragraph = translator.translate(paragraph)
                translated_paragraphs.append(translated_paragraph)
            else:
                translated_paragraphs.append("")
        
        translated_body = '\n'.join(translated_paragraphs)
    else:
        translated_body = translator.translate(body)
    
    return translated_title, translated_body
