# 网页资源抓取器

这是一个Python脚本，用于抓取网页的所有资源（images、js、css和html），并按照路径生成对应的文件夹目录结构，同时将首页保存为index.html。

## 功能特性

- 🔍 自动提取网页中的所有资源链接（图片、CSS、JavaScript、HTML页面）
- 📁 按照原始路径结构创建本地文件夹
- 🏠 将主页面保存为index.html
- 🔗 自动更新HTML中的资源引用路径为相对路径
- 📊 详细的下载日志和统计信息
- 🛡️ 错误处理和重试机制
- ⚡ 避免重复下载相同资源

## 安装依赖

```bash
pip install -r requirements.txt
```

## 使用方法

### 基本用法

```bash
python web_scraper.py https://example.com
```

### 指定输出目录

```bash
python web_scraper.py https://example.com -o my_website
```

### 命令行参数

- `url`: 要抓取的网页地址（必需）
- `-o, --output`: 输出目录（可选，默认为 `downloaded_website`）

## 示例

```bash
# 抓取百度首页
python web_scraper.py https://www.baidu.com

# 抓取GitHub并保存到github_website目录
python web_scraper.py https://github.com -o github_website
```

## 输出结构

脚本会在指定的输出目录中创建以下结构：

```
downloaded_website/
├── index.html              # 主页面
├── css/                    # CSS文件目录
│   ├── style.css
│   └── bootstrap.css
├── js/                     # JavaScript文件目录
│   ├── main.js
│   └── jquery.js
├── images/                 # 图片文件目录
│   ├── logo.png
│   └── banner.jpg
└── about.html             # 其他HTML页面
```

## 注意事项

1. **网络连接**: 确保有稳定的网络连接
2. **网站权限**: 某些网站可能有反爬虫机制，请遵守网站的robots.txt
3. **文件大小**: 大型网站可能包含大量资源，下载时间较长
4. **路径处理**: 脚本会自动处理相对路径和绝对路径
5. **编码问题**: 支持UTF-8编码的网页

## 错误处理

脚本会记录所有下载失败的文件，并在最后显示统计信息：

- 成功下载的文件数量
- 下载失败的文件列表
- 详细的错误日志

## 技术实现

- **requests**: 用于HTTP请求
- **BeautifulSoup**: 用于HTML解析
- **urllib.parse**: 用于URL处理
- **pathlib**: 用于路径操作
- **logging**: 用于日志记录

## 许可证

MIT License 