import requests
from typing import List, Dict
from datetime import datetime, timedelta
from loguru import logger
from .base_crawler import BaseCrawler

class ZhihuCrawler(BaseCrawler):
    """知乎爬虫"""
    
    def __init__(self, config: Dict):
        super().__init__(config)
        self.keywords = config.get('keywords', ['comate'])
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
            'Referer': 'https://www.zhihu.com/',
            'Accept': 'application/json, text/plain, */*'
        })
        
    def crawl(self) -> List[Dict]:
        """抓取知乎内容"""
        try:
            all_content = []
            
            for keyword in self.keywords:
                # 搜索问题
                questions = self._search_questions(keyword)
                all_content.extend(questions)
                
                # 搜索文章
                articles = self._search_articles(keyword)
                all_content.extend(articles)
                
                self.random_delay()
            
            return all_content
            
        except Exception as e:
            logger.error(f"知乎抓取失败: {e}")
            return []
    
    def _search_questions(self, keyword: str) -> List[Dict]:
        """搜索知乎问题"""
        questions = []
        
        try:
            # 知乎搜索API（简化版，实际需要处理反爬虫）
            search_url = 'https://www.zhihu.com/api/v4/search_v3'
            params = {
                'q': keyword,
                'type': 'question',
                'limit': 20,
                'offset': 0
            }
            
            response = self.get_page(search_url, params=params)
            data = response.json()
            
            if 'data' in data:
                for item in data['data']:
                    if item.get('type') == 'search_result':
                        object_data = item.get('object', {})
                        
                        # 检查是否为负面内容
                        title = object_data.get('title', '')
                        excerpt = object_data.get('excerpt', '')
                        
                        if self.is_negative_content(f"{title} {excerpt}"):
                            processed_question = self._process_question(object_data)
                            if processed_question:
                                questions.append(processed_question)
            
            logger.info(f"从知乎搜索 '{keyword}' 抓取到 {len(questions)} 个问题")
            
        except Exception as e:
            logger.error(f"知乎问题搜索失败: {e}")
        
        return questions
    
    def _search_articles(self, keyword: str) -> List[Dict]:
        """搜索知乎文章"""
        articles = []
        
        try:
            search_url = 'https://www.zhihu.com/api/v4/search_v3'
            params = {
                'q': keyword,
                'type': 'content',
                'limit': 20,
                'offset': 0
            }
            
            response = self.get_page(search_url, params=params)
            data = response.json()
            
            if 'data' in data:
                for item in data['data']:
                    if item.get('type') == 'search_result':
                        object_data = item.get('object', {})
                        
                        # 检查内容类型和负面情感
                        if object_data.get('type') == 'article':
                            title = object_data.get('title', '')
                            excerpt = object_data.get('excerpt', '')
                            
                            if self.is_negative_content(f"{title} {excerpt}"):
                                processed_article = self._process_article(object_data)
                                if processed_article:
                                    articles.append(processed_article)
            
            logger.info(f"从知乎搜索 '{keyword}' 抓取到 {len(articles)} 篇文章")
            
        except Exception as e:
            logger.error(f"知乎文章搜索失败: {e}")
        
        return articles
    
    def _process_question(self, question: Dict) -> Dict:
        """处理知乎问题"""
        return {
            'platform': 'zhihu',
            'source_url': f"https://www.zhihu.com/question/{question.get('id', '')}",
            'title': question.get('title', ''),
            'content': self.clean_text(question.get('excerpt', '')),
            'author': question.get('author', {}).get('name', '匿名用户'),
            'created_at': datetime.now().isoformat(),  # 知乎API可能不直接提供创建时间
            'raw_data': {
                'question_id': question.get('id'),
                'answer_count': question.get('answer_count', 0),
                'follower_count': question.get('follower_count', 0),
                'visit_count': question.get('visit_count', 0),
                'question_type': question.get('question_type', ''),
                'topics': [topic.get('name', '') for topic in question.get('topics', [])]
            }
        }
    
    def _process_article(self, article: Dict) -> Dict:
        """处理知乎文章"""
        return {
            'platform': 'zhihu',
            'source_url': f"https://zhuanlan.zhihu.com/p/{article.get('id', '')}",
            'title': article.get('title', ''),
            'content': self.clean_text(article.get('excerpt', '')),
            'author': article.get('author', {}).get('name', '匿名用户'),
            'created_at': datetime.now().isoformat(),
            'raw_data': {
                'article_id': article.get('id'),
                'voteup_count': article.get('voteup_count', 0),
                'comment_count': article.get('comment_count', 0),
                'reading_count': article.get('reading_count', 0),
                'article_type': 'article'
            }
        }