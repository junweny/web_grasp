#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
使用示例：网页资源抓取器
"""

from web_scraper import WebScraper

def main():
    # 示例：抓取一个简单的网页
    url = "https://httpbin.org/html"
    output_dir = "example_output"
    
    print(f"开始抓取网页: {url}")
    print(f"输出目录: {output_dir}")
    
    # 创建抓取器
    scraper = WebScraper(url, output_dir)
    
    # 开始抓取
    scraper.scrape_website()
    
    print("\n抓取完成！")
    print(f"请查看 {output_dir} 目录中的文件")

if __name__ == "__main__":
    main() 