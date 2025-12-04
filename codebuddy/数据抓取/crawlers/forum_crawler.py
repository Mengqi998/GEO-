from typing import List, Dict
from datetime import datetime, timedelta
import re
from loguru import logger
from .base_crawler import BaseCrawler

class ForumCrawler(BaseCrawler):
    """论坛爬虫"""
    
    def __init__(self, config: Dict):
        super().__init__(config)
        self.forum_urls = config.get('urls', [])
    
    def crawl(self) -> List[Dict]:
        """抓取论坛负面反馈"""
        all_posts = []
        
        for forum_url in self.forum_urls:
            try:
                posts = self.crawl_forum(forum_url)
                all_posts.extend(posts)
                self.random_delay()
            except Exception as e:
                logger.error(f"抓取论坛 {forum_url} 失败: {e}")
        
        return all_posts
    
    def crawl_forum(self, base_url: str) -> List[Dict]:
        """抓取单个论坛"""
        posts = []
        
        try:
            # 获取论坛首页
            response = self.get_page(base_url)
            soup = self.parse_html(response.text)
            
            # 根据不同论坛类型解析
            if 'discourse' in base_url.lower():
                posts = self.parse_discourse_forum(soup, base_url)
            elif 'phpbb' in base_url.lower():
                posts = self.parse_phpbb_forum(soup, base_url)
            else:
                posts = self.parse_generic_forum(soup, base_url)
                
        except Exception as e:
            logger.error(f"解析论坛 {base_url} 失败: {e}")
        
        logger.info(f"从论坛 {base_url} 抓取到 {len(posts)} 个负面帖子")
        return posts
    
    def parse_discourse_forum(self, soup, base_url: str) -> List[Dict]:
        """解析Discourse论坛"""
        posts = []
        
        # 查找帖子列表
        topic_list = soup.find('table', class_='topic-list')
        if not topic_list:
            return posts
        
        for row in topic_list.find_all('tr')[1:]:  # 跳过表头
            try:
                title_cell = row.find('td', class_='main-link')
                if not title_cell:
                    continue
                
                title_link = title_cell.find('a')
                if not title_link:
                    continue
                
                title = self.extract_text(title_link)
                post_url = base_url.rstrip('/') + title_link.get('href', '')
                
                # 检查是否为负面内容
                if self.is_negative_content(title):
                    post_detail = self.get_post_detail(post_url)
                    if post_detail:
                        posts.append(post_detail)
                        
            except Exception as e:
                logger.error(f"解析Discourse帖子失败: {e}")
                continue
        
        return posts
    
    def parse_phpbb_forum(self, soup, base_url: str) -> List[Dict]:
        """解析phpBB论坛"""
        posts = []
        
        # 查找帖子列表
        topics = soup.find_all('dl', class_='row-item')
        
        for topic in topics:
            try:
                title_link = topic.find('a', class_='topictitle')
                if not title_link:
                    continue
                
                title = self.extract_text(title_link)
                post_url = base_url.rstrip('/') + title_link.get('href', '')
                
                if self.is_negative_content(title):
                    post_detail = self.get_post_detail(post_url)
                    if post_detail:
                        posts.append(post_detail)
                        
            except Exception as e:
                logger.error(f"解析phpBB帖子失败: {e}")
                continue
        
        return posts
    
    def parse_generic_forum(self, soup, base_url: str) -> List[Dict]:
        """解析通用论坛格式"""
        posts = []
        
        # 尝试多种常见的帖子链接选择器
        selectors = [
            'a[href*="topic"]',
            'a[href*="thread"]',
            'a[href*="post"]',
            '.topic-title a',
            '.thread-title a',
            '.post-title a'
        ]
        
        for selector in selectors:
            links = soup.select(selector)
            if links:
                for link in links[:20]:  # 限制数量
                    try:
                        title = self.extract_text(link)
                        if not title:
                            continue
                        
                        href = link.get('href', '')
                        if href.startswith('/'):
                            post_url = base_url.rstrip('/') + href
                        elif href.startswith('http'):
                            post_url = href
                        else:
                            continue
                        
                        if self.is_negative_content(title):
                            post_detail = self.get_post_detail(post_url)
                            if post_detail:
                                posts.append(post_detail)
                                
                    except Exception as e:
                        logger.error(f"解析通用论坛帖子失败: {e}")
                        continue
                break
        
        return posts
    
    def get_post_detail(self, post_url: str) -> Dict:
        """获取帖子详细内容"""
        try:
            response = self.get_page(post_url)
            soup = self.parse_html(response.text)
            
            # 尝试提取帖子内容
            content_selectors = [
                '.post-content',
                '.message-content',
                '.topic-content',
                '.post-body',
                '.message-body',
                'article',
                '.content'
            ]
            
            content = ""
            for selector in content_selectors:
                content_elem = soup.select_one(selector)
                if content_elem:
                    content = self.extract_text(content_elem)
                    break
            
            # 提取作者信息
            author_selectors = [
                '.post-author',
                '.message-author',
                '.username',
                '.author'
            ]
            
            author = "未知用户"
            for selector in author_selectors:
                author_elem = soup.select_one(selector)
                if author_elem:
                    author = self.extract_text(author_elem)
                    break
            
            # 提取时间
            time_selectors = [
                '.post-time',
                '.message-time',
                '.timestamp',
                'time'
            ]
            
            created_at = datetime.now().isoformat()
            for selector in time_selectors:
                time_elem = soup.select_one(selector)
                if time_elem:
                    time_text = self.extract_text(time_elem)
                    # 这里可以添加时间解析逻辑
                    break
            
            return {
                'platform': 'forum',
                'source_url': post_url,
                'title': soup.title.string if soup.title else '无标题',
                'content': self.clean_text(content),
                'author': author,
                'created_at': created_at,
                'raw_data': {
                    'domain': self.extract_domain(post_url)
                }
            }
            
        except Exception as e:
            logger.error(f"获取帖子详情失败 {post_url}: {e}")
            return None
    
    def extract_domain(self, url: str) -> str:
        """提取域名"""
        import urllib.parse
        parsed = urllib.parse.urlparse(url)
        return parsed.netloc