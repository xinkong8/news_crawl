#!/usr/bin/env python3
"""
API密钥调试脚本
帮助诊断API密钥问题
"""

import os
import requests


def check_env_vars():
    """检查环境变量"""
    print("🔍 检查环境变量...")
    
    deepseek_key = os.getenv("DEEPSEEK_API_KEY")
    doubao_key = os.getenv("DOUBAO_API_KEY") 
    zhipu_key = os.getenv("ZHIPU_API_KEY")
    
    if deepseek_key:
        print(f"✅ DEEPSEEK_API_KEY: {deepseek_key[:8]}...{deepseek_key[-4:] if len(deepseek_key) > 12 else '****'}")
        return "deepseek", deepseek_key
    elif doubao_key:
        print(f"✅ DOUBAO_API_KEY: {doubao_key[:8]}...{doubao_key[-4:] if len(doubao_key) > 12 else '****'}")
        return "doubao", doubao_key
    elif zhipu_key:
        print(f"✅ ZHIPU_API_KEY: {zhipu_key[:8]}...{zhipu_key[-4:] if len(zhipu_key) > 12 else '****'}")
        return "zhipu", zhipu_key
    else:
        print("❌ 未找到任何API密钥环境变量")
        return None, None


def test_deepseek_api(api_key):
    """测试DeepSeek API"""
    print("\n🧪 测试DeepSeek API...")
    
    url = "https://api.deepseek.com/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    data = {
        "model": "deepseek-chat",
        "messages": [
            {
                "role": "user",
                "content": "Hello"
            }
        ],
        "max_tokens": 10
    }
    
    try:
        response = requests.post(url, headers=headers, json=data, timeout=10)
        print(f"状态码: {response.status_code}")
        
        if response.status_code == 200:
            print("✅ API调用成功！")
            result = response.json()
            print(f"响应: {result.get('choices', [{}])[0].get('message', {}).get('content', 'N/A')}")
            return True
        elif response.status_code == 401:
            print("❌ 401 Unauthorized - API密钥无效")
            print("可能的原因:")
            print("  1. API密钥格式错误")
            print("  2. API密钥已过期")
            print("  3. 账户余额不足")
            print("  4. API密钥权限不足")
        elif response.status_code == 429:
            print("❌ 429 Too Many Requests - 请求频率过高")
        else:
            print(f"❌ API调用失败: {response.status_code}")
            print(f"响应内容: {response.text}")
        
        return False
        
    except requests.exceptions.RequestException as e:
        print(f"❌ 网络请求失败: {e}")
        return False


def show_solutions():
    """显示解决方案"""
    print("\n" + "="*60)
    print("🔧 解决方案")
    print("="*60)
    
    print("\n1. 检查API密钥格式:")
    print("   - DeepSeek密钥应该以 'sk-' 开头")
    print("   - 长度通常是64个字符左右")
    
    print("\n2. 重新获取API密钥:")
    print("   - 访问: https://platform.deepseek.com/")
    print("   - 登录账户")
    print("   - 进入 API Keys 页面")
    print("   - 创建新的API密钥")
    
    print("\n3. 检查账户状态:")
    print("   - 确保账户已验证")
    print("   - 检查余额是否充足")
    print("   - 确认API权限已开通")
    
    print("\n4. 重新设置环境变量:")
    print("   set DEEPSEEK_API_KEY=sk-你的新密钥")
    
    print("\n5. 或者直接使用命令行参数:")
    print("   python crawl_homepage.py --translate --translator deepseek --api-key sk-你的密钥")


def main():
    print("="*60)
    print("🔧 API密钥问题诊断工具")
    print("="*60)
    
    # 检查环境变量
    model_type, api_key = check_env_vars()
    
    if not api_key:
        print("\n请先设置API密钥环境变量:")
        print("set DEEPSEEK_API_KEY=sk-your-actual-key")
        return
    
    # 测试API
    if model_type == "deepseek":
        success = test_deepseek_api(api_key)
        if not success:
            show_solutions()
    else:
        print(f"\n⚠️  当前使用 {model_type} API，暂时只支持诊断DeepSeek API")
    
    print("\n" + "="*60)


if __name__ == "__main__":
    main()
