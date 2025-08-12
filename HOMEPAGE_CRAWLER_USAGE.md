# DefenseNews 主页爬虫使用说明

## 概述

新创建的 `adapters/defensenews_homepage.py` 专门用于爬取 [DefenseNews](https://www.defensenews.com/) 主页的第一条新闻，并支持使用中国大模型（DeepSeek、豆包、智谱AI）进行中文翻译。

## 文件说明

- `adapters/defensenews_homepage.py` - 主页爬虫适配器
- `crawl_homepage.py` - 主页爬虫主程序（支持翻译）
- `utils/translator.py` - 翻译模块，支持多种中国大模型
- `test_homepage_crawler.py` - 测试脚本
- `env_example.txt` - 环境变量配置示例

## 使用方法

### 1. 基本使用（英文版本）

```bash
python crawl_homepage.py
```

默认会将结果保存到 `homepage_news.docx`

### 2. 翻译为中文（推荐）

```bash
# 使用环境变量中的API密钥
python crawl_homepage.py --translate

# 指定翻译模型和API密钥
python crawl_homepage.py --translate --translator deepseek --api-key YOUR_API_KEY
```

### 3. 显示详细信息

```bash
python crawl_homepage.py --translate --show-info
```

### 4. 自定义输出文件

```bash
python crawl_homepage.py --translate --outfile 今日军事新闻.docx
```

### 5. 运行测试

```bash
python test_homepage_crawler.py
```

## 翻译配置

### 支持的翻译模型

1. **DeepSeek** (推荐)
   - 获取API: https://platform.deepseek.com/
   - 环境变量: `DEEPSEEK_API_KEY`

2. **豆包** (字节跳动)
   - 获取API: https://console.volcengine.com/ark
   - 环境变量: `DOUBAO_API_KEY`

3. **智谱AI**
   - 获取API: https://open.bigmodel.cn/
   - 环境变量: `ZHIPU_API_KEY`

### 配置方法

#### 方法1: 环境变量（推荐）
```bash
# Windows
set DEEPSEEK_API_KEY=your_api_key_here

# Linux/Mac
export DEEPSEEK_API_KEY=your_api_key_here
```

#### 方法2: 命令行参数
```bash
python crawl_homepage.py --translate --translator deepseek --api-key YOUR_API_KEY
```

## 功能特点

- 自动识别DefenseNews主页的第一条新闻
- 智能翻译为中文，保持格式和结构
- 提取完整的文章内容：
  - 标题（中英文双语）
  - 正文（中英文双语）
  - 发布时间
  - 作者信息（中英文双语）
  - 相关图片
- 导出为Word文档格式
- 完善的错误处理和异常捕获

## 命令行参数

```bash
python crawl_homepage.py [选项]

选项:
  --outfile FILE          输出文件路径 (默认: homepage_news.docx)
  --show-info            显示文章详细信息
  --translate            翻译为中文
  --translator MODEL     指定翻译模型 (deepseek, doubao, zhipu)
  --api-key KEY         翻译API密钥
  --no-chinese          导出时不使用中文内容（即使已翻译）
```

## 使用示例

```bash
# 爬取并翻译，显示详细信息
python crawl_homepage.py --translate --show-info

# 使用指定模型翻译
python crawl_homepage.py --translate --translator deepseek --api-key sk-xxx

# 翻译但导出英文版本
python crawl_homepage.py --translate --no-chinese

# 自定义输出文件名
python crawl_homepage.py --translate --outfile "Defense_News_$(date +%Y%m%d).docx"
```

## 配置

新的适配器已添加到 `configs/sources.yml` 中：

```yaml
defensenews_homepage:
  adapter: "adapters.defensenews_homepage:DefenseNewsHomepageAdapter"
  description: "Defense News 主页第一条新闻爬虫"
```

## 注意事项

- 确保网络连接正常
- 第一次运行需要安装依赖：`pip install -r requirements.txt`
- 翻译功能需要API密钥，部分服务可能收费
- 如果网站结构发生变化，可能需要更新选择器
- 翻译质量取决于所选择的大模型
