import requests
from typing import List, Dict
from datetime import datetime, timedelta
from loguru import logger
from .base_crawler import BaseCrawler

class RedditCrawler(BaseCrawler):
    """Reddit爬虫"""
    
    def __init__(self, config: Dict):
        super().__init__(config)
        self.subreddits = config.get('subreddits', [])
        self.client_id = config.get('REDDIT_CLIENT_ID', '')
        self.client_secret = config.get('REDDIT_CLIENT_SECRET', '')
        self.user_agent = 'CoMate-Feedback-Bot/1.0'
        self.access_token = None
        
    def crawl(self) -> List[Dict]:
        """抓取Reddit帖子和评论"""
        if not self.client_id or not self.client_secret:
            logger.warning("未配置Reddit API密钥，跳过Reddit抓取")
            return []
        
        try:
            self._authenticate()
            all_posts = []
            
            for subreddit in self.subreddits:
                posts = self._crawl_subreddit(subreddit)
                all_posts.extend(posts)
                self.random_delay()
            
            return all_posts
            
        except Exception as e:
            logger.error(f"Reddit抓取失败: {e}")
            return []
    
    def _authenticate(self):
        """Reddit API认证"""
        auth = requests.auth.HTTPBasicAuth(self.client_id, self.client_secret)
        data = {'grant_type': 'client_credentials'}
        headers = {'User-Agent': self.user_agent}
        
        response = requests.post('https://www.reddit.com/api/v1/access_token',
                               auth=auth, data=data, headers=headers)
        
        if response.status_code == 200:
            self.access_token = response.json()['access_token']
            self.session.headers.update({
                'Authorization': f'bearer {self.access_token}',
                'User-Agent': self.user_agent
            })
        else:
            raise Exception(f"Reddit认证失败: {response.status_code}")
    
    def _crawl_subreddit(self, subreddit: str) -> List[Dict]:
        """抓取单个subreddit"""
        posts = []
        
        # 抓取热门帖子
        for sort_type in ['hot', 'new']:
            url = f'https://oauth.reddit.com/r/{subreddit}/{sort_type}'
            params = {'limit': 25, 't': 'day'}
            
            try:
                response = self.get_page(url, params=params)
                data = response.json()
                
                for post_data in data['data']['children']:
                    post = post_data['data']
                    
                    # 检查是否为负面内容
                    title_content = f"{post['title']} {post.get('selftext', '')}"
                    if self.is_negative_content(title_content):
                        processed_post = self._process_post(post, subreddit)
                        if processed_post:
                            posts.append(processed_post)
                            
                            # 抓取评论
                            comments = self._get_post_comments(subreddit, post['id'])
                            posts.extend(comments)
                
            except Exception as e:
                logger.error(f"抓取subreddit {subreddit} 失败: {e}")
        
        logger.info(f"从 r/{subreddit} 抓取到 {len(posts)} 条负面内容")
        return posts
    
    def _process_post(self, post: Dict, subreddit: str) -> Dict:
        """处理Reddit帖子"""
        return {
            'platform': 'reddit',
            'source_url': f"https://reddit.com{post['permalink']}",
            'title': post['title'],
            'content': post.get('selftext', ''),
            'author': post['author'],
            'created_at': datetime.fromtimestamp(post['created_utc']).isoformat(),
            'raw_data': {
                'subreddit': subreddit,
                'score': post['score'],
                'upvote_ratio': post['upvote_ratio'],
                'num_comments': post['num_comments'],
                'flair': post.get('link_flair_text', ''),
                'post_id': post['id']
            }
        }
    
    def _get_post_comments(self, subreddit: str, post_id: str) -> List[Dict]:
        """获取帖子评论"""
        comments = []
        
        try:
            url = f'https://oauth.reddit.com/r/{subreddit}/comments/{post_id}'
            response = self.get_page(url)
            data = response.json()
            
            if len(data) > 1:
                comment_data = data[1]['data']['children']
                
                for comment_item in comment_data[:10]:  # 限制评论数量
                    if comment_item['kind'] == 't1':  # 确保是评论
                        comment = comment_item['data']
                        
                        if self.is_negative_content(comment.get('body', '')):
                            processed_comment = {
                                'platform': 'reddit',
                                'source_url': f"https://reddit.com{comment['permalink']}",
                                'title': f"评论 - {post_id}",
                                'content': comment.get('body', ''),
                                'author': comment.get('author', ''),
                                'created_at': datetime.fromtimestamp(comment['created_utc']).isoformat(),
                                'raw_data': {
                                    'subreddit': subreddit,
                                    'score': comment['score'],
                                    'parent_id': comment['parent_id'],
                                    'comment_id': comment['id'],
                                    'is_comment': True
                                }
                            }
                            comments.append(processed_comment)
            
        except Exception as e:
            logger.error(f"获取评论失败: {e}")
        
        return comments