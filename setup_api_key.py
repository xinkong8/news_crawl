#!/usr/bin/env python3
"""
API密钥设置助手脚本
帮助用户轻松设置翻译API密钥
"""

import os
import sys


def check_existing_keys():
    """检查已存在的API密钥"""
    print("检查现有API密钥配置...")
    
    keys_found = []
    
    if os.getenv("DEEPSEEK_API_KEY"):
        key = os.getenv("DEEPSEEK_API_KEY")
        masked_key = key[:8] + "*" * (len(key) - 12) + key[-4:] if len(key) > 12 else key[:4] + "*" * 4
        keys_found.append(f"DeepSeek: {masked_key}")
    
    if os.getenv("DOUBAO_API_KEY"):
        key = os.getenv("DOUBAO_API_KEY")
        masked_key = key[:8] + "*" * (len(key) - 12) + key[-4:] if len(key) > 12 else key[:4] + "*" * 4
        keys_found.append(f"豆包: {masked_key}")
    
    if os.getenv("ZHIPU_API_KEY"):
        key = os.getenv("ZHIPU_API_KEY")
        masked_key = key[:8] + "*" * (len(key) - 12) + key[-4:] if len(key) > 12 else key[:4] + "*" * 4
        keys_found.append(f"智谱AI: {masked_key}")
    
    if keys_found:
        print("✅ 找到以下API密钥:")
        for key_info in keys_found:
            print(f"   {key_info}")
        return True
    else:
        print("❌ 未找到任何API密钥配置")
        return False


def show_setup_instructions():
    """显示设置说明"""
    print("\n" + "="*60)
    print("API密钥设置说明")
    print("="*60)
    
    print("\n🔑 推荐：DeepSeek API")
    print("1. 访问: https://platform.deepseek.com/")
    print("2. 注册并登录")
    print("3. 创建API密钥")
    print("4. 复制密钥")
    
    print("\n💻 设置环境变量:")
    
    if os.name == 'nt':  # Windows
        print("Windows系统:")
        print('   set DEEPSEEK_API_KEY=sk-your-actual-key-here')
        print('   或永久设置: setx DEEPSEEK_API_KEY "sk-your-actual-key-here"')
    else:  # Linux/Mac
        print("Linux/Mac系统:")
        print('   export DEEPSEEK_API_KEY=sk-your-actual-key-here')
        print('   或添加到 ~/.bashrc: echo \'export DEEPSEEK_API_KEY=sk-your-key\' >> ~/.bashrc')
    
    print("\n🚀 使用方法:")
    print("   python crawl_homepage.py --translate --show-info")
    
    print("\n📝 其他选项:")
    print("   豆包API: https://console.volcengine.com/ark")
    print("   智谱AI: https://open.bigmodel.cn/")


def test_api_connection():
    """测试API连接"""
    print("\n🧪 测试API连接...")
    
    try:
        from utils.translator import get_translator_from_env
        translator = get_translator_from_env()
        
        if not translator:
            print("❌ 未找到可用的翻译器配置")
            return False
        
        print("✅ 翻译器配置正常")
        
        # 测试简单翻译
        test_text = "Hello, world!"
        print(f"测试翻译: {test_text}")
        
        try:
            result = translator.translate(test_text)
            print(f"翻译结果: {result}")
            print("✅ API连接测试成功！")
            return True
        except Exception as e:
            print(f"❌ API调用失败: {e}")
            print("请检查API密钥是否正确，或网络连接是否正常")
            return False
            
    except ImportError as e:
        print(f"❌ 导入模块失败: {e}")
        return False


def main():
    """主函数"""
    print("="*60)
    print("DefenseNews 翻译功能 - API密钥设置助手")
    print("="*60)
    
    # 检查现有密钥
    has_keys = check_existing_keys()
    
    if has_keys:
        print("\n🎯 你已经配置了API密钥！")
        
        # 询问是否测试连接
        try:
            response = input("\n是否测试API连接？(y/n): ").lower().strip()
            if response in ['y', 'yes', '是']:
                test_api_connection()
            
            print("\n可以直接运行:")
            print("python crawl_homepage.py --translate --show-info")
            
        except KeyboardInterrupt:
            print("\n\n程序已退出")
            return
    else:
        show_setup_instructions()
        
        print("\n" + "="*60)
        print("设置完成后，重新运行此脚本测试连接")
        print("或直接运行: python crawl_homepage.py --translate")
        print("="*60)


if __name__ == "__main__":
    main()
