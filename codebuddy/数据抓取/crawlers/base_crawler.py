from abc import ABC, abstractmethod
from typing import List, Dict
import requests
from bs4 import BeautifulSoup
import time
import random
from loguru import logger

class BaseCrawler(ABC):
    """爬虫基类"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    @abstractmethod
    def crawl(self) -> List[Dict]:
        """抓取数据的抽象方法"""
        pass
    
    def get_page(self, url: str, **kwargs) -> requests.Response:
        """获取网页内容"""
        try:
            response = self.session.get(url, timeout=10, **kwargs)
            response.raise_for_status()
            return response
        except requests.RequestException as e:
            logger.error(f"请求失败: {url}, 错误: {e}")
            raise
    
    def parse_html(self, html: str) -> BeautifulSoup:
        """解析HTML"""
        return BeautifulSoup(html, 'html.parser')
    
    def random_delay(self, min_delay: float = 1.0, max_delay: float = 3.0):
        """随机延迟，避免被反爬"""
        delay = random.uniform(min_delay, max_delay)
        time.sleep(delay)
    
    def extract_text(self, element) -> str:
        """提取元素文本内容"""
        if element:
            return element.get_text(strip=True)
        return ""
    
    def is_negative_content(self, text: str) -> bool:
        """简单判断是否为负面内容"""
        negative_keywords = [
            '问题', '错误', '失败', '不能', '无法', '崩溃', 
            '卡顿', '慢', '差', '糟糕', '垃圾', '不好用',
            'bug', 'error', 'fail', 'crash', 'slow', 'bad'
        ]
        
        text_lower = text.lower()
        return any(keyword in text_lower for keyword in negative_keywords)
    
    def clean_text(self, text: str) -> str:
        """清理文本内容"""
        if not text:
            return ""
        
        # 移除多余空白字符
        text = ' '.join(text.split())
        
        # 移除特殊字符
        import re
        text = re.sub(r'[^\w\s\u4e00-\u9fff.,!?;:]', '', text)
        
        return text.strip()