import requests
from typing import List, Dict
from datetime import datetime, timedelta
from loguru import logger
from .base_crawler import BaseCrawler

class TwitterCrawler(BaseCrawler):
    """Twitter/X爬虫"""
    
    def __init__(self, config: Dict):
        super().__init__(config)
        self.bearer_token = config.get('TWITTER_BEARER_TOKEN', '')
        self.keywords = config.get('keywords', ['comate', '@comate'])
        self.session.headers.update({
            'Authorization': f'Bearer {self.bearer_token}',
            'User-Agent': 'CoMate-Feedback-Bot/2.0'
        })
    
    def crawl(self) -> List[Dict]:
        """抓取Twitter负面提及"""
        if not self.bearer_token:
            logger.warning("未配置Twitter Bearer Token，跳过Twitter抓取")
            return []
        
        try:
            all_tweets = []
            
            for keyword in self.keywords:
                tweets = self._search_tweets(keyword)
                all_tweets.extend(tweets)
                self.random_delay()
            
            return all_tweets
            
        except Exception as e:
            logger.error(f"Twitter抓取失败: {e}")
            return []
    
    def _search_tweets(self, keyword: str) -> List[Dict]:
        """搜索推文"""
        tweets = []
        
        # 构建搜索查询
        query = f'{keyword} -is:retweet lang:zh OR lang:en'
        
        # 添加负面情感关键词
        negative_keywords = ['bug', 'error', 'problem', 'issue', 'crash', 'slow', 
                           '问题', '错误', '故障', '崩溃', '慢', '不好用']
        query += ' (' + ' OR '.join(negative_keywords) + ')'
        
        url = 'https://api.twitter.com/2/tweets/search/recent'
        params = {
            'query': query,
            'max_results': 50,
            'tweet.fields': 'created_at,author_id,public_metrics,context_annotations,lang',
            'user.fields': 'username,name,verified',
            'expansions': 'author_id'
        }
        
        try:
            response = self.get_page(url, params=params)
            data = response.json()
            
            if 'data' not in data:
                return tweets
            
            # 处理用户信息
            users = {}
            if 'includes' in data and 'users' in data['includes']:
                for user in data['includes']['users']:
                    users[user['id']] = user
            
            for tweet_data in data['data']:
                if self.is_negative_content(tweet_data['text']):
                    processed_tweet = self._process_tweet(tweet_data, users)
                    if processed_tweet:
                        tweets.append(processed_tweet)
            
            logger.info(f"从Twitter搜索 '{keyword}' 抓取到 {len(tweets)} 条负面推文")
            
        except Exception as e:
            logger.error(f"Twitter搜索失败: {e}")
        
        return tweets
    
    def _process_tweet(self, tweet: Dict, users: Dict) -> Dict:
        """处理推文数据"""
        author_id = tweet['author_id']
        author_info = users.get(author_id, {})
        
        return {
            'platform': 'twitter',
            'source_url': f"https://twitter.com/i/status/{tweet['id']}",
            'title': f"Twitter - @{author_info.get('username', 'unknown')}",
            'content': tweet['text'],
            'author': author_info.get('name', 'Unknown User'),
            'created_at': tweet['created_at'],
            'raw_data': {
                'tweet_id': tweet['id'],
                'author_id': author_id,
                'username': author_info.get('username', ''),
                'verified': author_info.get('verified', False),
                'retweet_count': tweet.get('public_metrics', {}).get('retweet_count', 0),
                'like_count': tweet.get('public_metrics', {}).get('like_count', 0),
                'reply_count': tweet.get('public_metrics', {}).get('reply_count', 0),
                'lang': tweet.get('lang', 'unknown')
            }
        }