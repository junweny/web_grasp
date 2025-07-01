#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
网页资源抓取器
根据网页地址获取所有的images、js、css和html，并按照路径生成对应的文件夹目录结构
"""

import os
import re
import requests
from urllib.parse import urljoin, urlparse, urlunparse
from bs4 import BeautifulSoup
import mimetypes
from pathlib import Path
import time
import logging

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class WebScraper:
    def __init__(self, base_url, output_dir="downloaded_website"):
        self.base_url = base_url
        self.output_dir = output_dir
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        self.downloaded_urls = set()
        self.failed_urls = set()
        
        # 创建输出目录
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        
    def download_file(self, url, local_path):
        """下载文件到指定路径"""
        try:
            if url in self.downloaded_urls:
                return True
                
            logger.info(f"下载: {url}")
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            
            # 确保目录存在
            Path(local_path).parent.mkdir(parents=True, exist_ok=True)
            
            # 写入文件
            with open(local_path, 'wb') as f:
                f.write(response.content)
                
            self.downloaded_urls.add(url)
            return True
            
        except Exception as e:
            logger.error(f"下载失败 {url}: {e}")
            self.failed_urls.add(url)
            return False
    
    def get_file_extension(self, url, content_type=None):
        """获取文件扩展名"""
        # 从URL中提取扩展名
        parsed_url = urlparse(url)
        path = parsed_url.path
        if '.' in path:
            ext = path.split('.')[-1].lower()
            if ext in ['html', 'htm', 'css', 'js', 'jpg', 'jpeg', 'png', 'gif', 'svg', 'ico', 'woff', 'woff2', 'ttf', 'eot']:
                return ext
        
        # 从Content-Type中推断扩展名
        if content_type:
            ext = mimetypes.guess_extension(content_type)
            if ext:
                return ext[1:]  # 去掉开头的点
        
        # 默认扩展名
        return 'html'
    
    def normalize_url(self, url):
        """标准化URL"""
        if not url:
            return None
            
        # 处理相对路径
        if url.startswith('//'):
            return f"https:{url}"
        elif url.startswith('/'):
            return urljoin(self.base_url, url)
        elif not url.startswith(('http://', 'https://')):
            return urljoin(self.base_url, url)
        
        return url
    
    def get_local_path(self, url, is_main_page=False):
        """获取本地文件路径"""
        parsed_url = urlparse(url)
        path = parsed_url.path
        
        # 如果是主页面，保存为index.html
        if is_main_page:
            return os.path.join(self.output_dir, 'index.html')
        
        # 处理根路径
        if path == '/' or path == '':
            return os.path.join(self.output_dir, 'index.html')
        
        # 移除开头的斜杠
        if path.startswith('/'):
            path = path[1:]
        
        # 如果路径没有扩展名，添加.html
        if '.' not in path.split('/')[-1]:
            path += '.html'
        
        return os.path.join(self.output_dir, path)
    
    def extract_resources(self, soup, base_url):
        """从HTML中提取所有资源链接"""
        resources = {
            'images': [],
            'css': [],
            'js': [],
            'links': []
        }
        
        # 提取图片
        for img in soup.find_all('img'):
            src = img.get('src') or img.get('data-src')
            if src:
                resources['images'].append(self.normalize_url(src))
        
        # 提取CSS文件
        for link in soup.find_all('link', rel='stylesheet'):
            href = link.get('href')
            if href:
                resources['css'].append(self.normalize_url(href))
        
        # 提取JavaScript文件
        for script in soup.find_all('script', src=True):
            src = script.get('src')
            if src:
                resources['js'].append(self.normalize_url(src))
        
        # 提取其他链接（可能是其他HTML页面）
        for link in soup.find_all('a', href=True):
            href = link.get('href')
            if href and not href.startswith(('#', 'javascript:', 'mailto:', 'tel:')):
                normalized_url = self.normalize_url(href)
                if normalized_url and normalized_url.startswith(self.base_url):
                    resources['links'].append(normalized_url)
        
        return resources
    
    def update_html_references(self, soup, base_url):
        """更新HTML中的资源引用路径为相对路径"""
        # 更新图片路径
        for img in soup.find_all('img'):
            src = img.get('src') or img.get('data-src')
            if src:
                normalized_url = self.normalize_url(src)
                if normalized_url:
                    local_path = self.get_local_path(normalized_url)
                    relative_path = os.path.relpath(local_path, self.output_dir)
                    img['src'] = relative_path.replace('\\', '/')
        
        # 更新CSS路径
        for link in soup.find_all('link', rel='stylesheet'):
            href = link.get('href')
            if href:
                normalized_url = self.normalize_url(href)
                if normalized_url:
                    local_path = self.get_local_path(normalized_url)
                    relative_path = os.path.relpath(local_path, self.output_dir)
                    link['href'] = relative_path.replace('\\', '/')
        
        # 更新JavaScript路径
        for script in soup.find_all('script', src=True):
            src = script.get('src')
            if src:
                normalized_url = self.normalize_url(src)
                if normalized_url:
                    local_path = self.get_local_path(normalized_url)
                    relative_path = os.path.relpath(local_path, self.output_dir)
                    script['src'] = relative_path.replace('\\', '/')
        
        # 更新链接路径
        for link in soup.find_all('a', href=True):
            href = link.get('href')
            if href and not href.startswith(('#', 'javascript:', 'mailto:', 'tel:')):
                normalized_url = self.normalize_url(href)
                if normalized_url and normalized_url.startswith(self.base_url):
                    local_path = self.get_local_path(normalized_url)
                    relative_path = os.path.relpath(local_path, self.output_dir)
                    link['href'] = relative_path.replace('\\', '/')
        
        return soup
    
    def scrape_website(self):
        """抓取整个网站"""
        logger.info(f"开始抓取网站: {self.base_url}")
        
        # 下载主页面
        try:
            response = self.session.get(self.base_url, timeout=30)
            response.raise_for_status()
            
            # 解析HTML
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # 提取所有资源
            resources = self.extract_resources(soup, self.base_url)
            
            # 下载所有资源
            all_resources = []
            for category, urls in resources.items():
                all_resources.extend(urls)
            
            logger.info(f"发现 {len(all_resources)} 个资源文件")
            
            # 下载资源文件
            for url in all_resources:
                if url and url not in self.downloaded_urls:
                    local_path = self.get_local_path(url)
                    self.download_file(url, local_path)
                    time.sleep(0.1)  # 避免请求过快
            
            # 更新HTML中的引用路径
            soup = self.update_html_references(soup, self.base_url)
            
            # 保存主页面为index.html
            index_path = os.path.join(self.output_dir, 'index.html')
            with open(index_path, 'w', encoding='utf-8') as f:
                f.write(str(soup))
            
            logger.info(f"主页面已保存为: {index_path}")
            
            # 下载其他HTML页面
            for url in resources['links']:
                if url not in self.downloaded_urls:
                    try:
                        response = self.session.get(url, timeout=30)
                        response.raise_for_status()
                        
                        soup = BeautifulSoup(response.content, 'html.parser')
                        soup = self.update_html_references(soup, url)
                        
                        local_path = self.get_local_path(url)
                        with open(local_path, 'w', encoding='utf-8') as f:
                            f.write(str(soup))
                        
                        logger.info(f"页面已保存: {local_path}")
                        time.sleep(0.1)
                        
                    except Exception as e:
                        logger.error(f"下载页面失败 {url}: {e}")
            
            logger.info(f"抓取完成！输出目录: {self.output_dir}")
            logger.info(f"成功下载: {len(self.downloaded_urls)} 个文件")
            logger.info(f"下载失败: {len(self.failed_urls)} 个文件")
            
            if self.failed_urls:
                logger.warning("下载失败的文件:")
                for url in self.failed_urls:
                    logger.warning(f"  - {url}")
                    
        except Exception as e:
            logger.error(f"抓取网站失败: {e}")

def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='网页资源抓取器')
    parser.add_argument('url', help='要抓取的网页地址')
    parser.add_argument('-o', '--output', default='downloaded_website', 
                       help='输出目录 (默认: downloaded_website)')
    
    args = parser.parse_args()
    
    # 创建抓取器并开始抓取
    scraper = WebScraper(args.url, args.output)
    scraper.scrape_website()

if __name__ == "__main__":
    main() 