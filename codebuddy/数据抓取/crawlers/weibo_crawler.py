import requests
from typing import List, Dict
from datetime import datetime, timedelta
from loguru import logger
from .base_crawler import BaseCrawler

class WeiboCrawler(BaseCrawler):
    """微博爬虫"""
    
    def __init__(self, config: Dict):
        super().__init__(config)
        self.keywords = config.get('keywords', ['comate'])
        self.access_token = config.get('WEIBO_ACCESS_TOKEN', '')
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 14_0 like Mac OS X) AppleWebKit/605.1.15',
            'Referer': 'https://m.weibo.cn/',
            'Accept': 'application/json, text/plain, */*'
        })
        
    def crawl(self) -> List[Dict]:
        """抓取微博内容"""
        try:
            all_weibos = []
            
            for keyword in self.keywords:
                weibos = self._search_weibos(keyword)
                all_weibos.extend(weibos)
                self.random_delay()
            
            return all_weibos
            
        except Exception as e:
            logger.error(f"微博抓取失败: {e}")
            return []
    
    def _search_weibos(self, keyword: str) -> List[Dict]:
        """搜索微博"""
        weibos = []
        
        try:
            # 使用微博移动端搜索接口
            search_url = 'https://m.weibo.cn/api/container/getIndex'
            params = {
                'type': 'wb',
                'queryVal': keyword,
                'featurecode': '20000320',
                'luicode': '10000011',
                'lfid': '100103type=1&q=' + keyword,
                'title': keyword,
                'containerid': '100103type=1&q=' + keyword,
                'page': 1
            }
            
            response = self.get_page(search_url, params=params)
            data = response.json()
            
            if data.get('ok') == 1 and 'data' in data:
                cards = data['data'].get('cards', [])
                
                for card in cards:
                    if card.get('card_type') == 9:  # 微博卡片类型
                        mblog = card.get('mblog', {})
                        
                        # 检查是否为负面内容
                        text = mblog.get('text', '')
                        if self.is_negative_content(text):
                            processed_weibo = self._process_weibo(mblog)
                            if processed_weibo:
                                weibos.append(processed_weibo)
            
            logger.info(f"从微博搜索 '{keyword}' 抓取到 {len(weibos)} 条负面微博")
            
        except Exception as e:
            logger.error(f"微博搜索失败: {e}")
        
        return weibos
    
    def _process_weibo(self, weibo: Dict) -> Dict:
        """处理微博数据"""
        # 清理HTML标签
        import re
        text = weibo.get('text', '')
        clean_text = re.sub(r'<[^>]+>', '', text)
        
        return {
            'platform': 'weibo',
            'source_url': f"https://m.weibo.cn/detail/{weibo.get('id', '')}",
            'title': f"微博 - @{weibo.get('user', {}).get('screen_name', '未知用户')}",
            'content': self.clean_text(clean_text),
            'author': weibo.get('user', {}).get('screen_name', '未知用户'),
            'created_at': weibo.get('created_at', datetime.now().isoformat()),
            'raw_data': {
                'weibo_id': weibo.get('id'),
                'mid': weibo.get('mid'),
                'reposts_count': weibo.get('reposts_count', 0),
                'comments_count': weibo.get('comments_count', 0),
                'attitudes_count': weibo.get('attitudes_count', 0),
                'user_id': weibo.get('user', {}).get('id'),
                'user_followers': weibo.get('user', {}).get('followers_count', 0),
                'user_verified': weibo.get('user', {}).get('verified', False),
                'source': weibo.get('source', ''),
                'pic_urls': [pic.get('thumbnail_pic', '') for pic in weibo.get('pic_urls', [])]
            }
        }