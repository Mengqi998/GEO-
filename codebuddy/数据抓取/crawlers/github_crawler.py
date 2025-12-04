from typing import List, Dict
from datetime import datetime, timedelta
import requests
from loguru import logger
from .base_crawler import BaseCrawler

class GitHubCrawler(BaseCrawler):
    """GitHub Issues爬虫"""
    
    def __init__(self, config: Dict):
        super().__init__(config)
        self.token = config.get('GITHUB_TOKEN', '')
        if self.token:
            self.session.headers.update({
                'Authorization': f'token {self.token}',
                'Accept': 'application/vnd.github.v3+json'
            })
    
    def crawl(self) -> List[Dict]:
        """抓取GitHub Issues中的负面反馈"""
        all_issues = []
        
        for repo in self.config.get('repos', []):
            try:
                issues = self.crawl_repo_issues(repo)
                all_issues.extend(issues)
                self.random_delay()
            except Exception as e:
                logger.error(f"抓取仓库 {repo} 失败: {e}")
        
        return all_issues
    
    def crawl_repo_issues(self, repo: str) -> List[Dict]:
        """抓取单个仓库的Issues"""
        issues = []
        page = 1
        
        # 获取最近7天的issues
        since = (datetime.now() - timedelta(days=7)).isoformat()
        
        while page <= self.config.get('MAX_PAGES', 10):
            url = f'https://api.github.com/repos/{repo}/issues'
            params = {
                'state': 'all',
                'since': since,
                'page': page,
                'per_page': 100,
                'sort': 'created',
                'direction': 'desc'
            }
            
            try:
                response = self.get_page(url, params=params)
                data = response.json()
                
                if not data:
                    break
                
                for issue in data:
                    # 跳过Pull Request
                    if 'pull_request' in issue:
                        continue
                    
                    processed_issue = self.process_issue(issue, repo)
                    if processed_issue and self.is_negative_issue(processed_issue):
                        issues.append(processed_issue)
                
                page += 1
                
            except Exception as e:
                logger.error(f"获取 {repo} 第 {page} 页失败: {e}")
                break
        
        logger.info(f"从 {repo} 抓取到 {len(issues)} 个负面Issue")
        return issues
    
    def process_issue(self, issue: Dict, repo: str) -> Dict:
        """处理单个Issue数据"""
        return {
            'platform': 'github',
            'source_url': issue['html_url'],
            'title': issue['title'],
            'content': issue['body'] or '',
            'author': issue['user']['login'],
            'created_at': issue['created_at'],
            'labels': [label['name'] for label in issue['labels']],
            'state': issue['state'],
            'repo': repo,
            'raw_data': {
                'number': issue['number'],
                'comments': issue['comments'],
                'assignees': [assignee['login'] for assignee in issue['assignees']],
                'milestone': issue['milestone']['title'] if issue['milestone'] else None
            }
        }
    
    def is_negative_issue(self, issue: Dict) -> bool:
        """判断是否为负面Issue"""
        title = issue['title'].lower()
        content = issue['content'].lower()
        labels = [label.lower() for label in issue['labels']]
        
        # 检查标签
        negative_labels = ['bug', 'error', 'issue', 'problem', 'crash', 'fail']
        if any(label in negative_labels for label in labels):
            return True
        
        # 检查标题和内容
        negative_keywords = [
            'bug', 'error', 'issue', 'problem', 'crash', 'fail', 'broken',
            'not working', 'doesnt work', 'cannot', 'unable', 'slow',
            '问题', '错误', '失败', '不能', '无法', '崩溃', '卡顿'
        ]
        
        text_to_check = f"{title} {content}"
        return any(keyword in text_to_check for keyword in negative_keywords)
    
    def get_issue_comments(self, repo: str, issue_number: int) -> List[Dict]:
        """获取Issue的评论"""
        url = f'https://api.github.com/repos/{repo}/issues/{issue_number}/comments'
        
        try:
            response = self.get_page(url)
            comments = response.json()
            
            processed_comments = []
            for comment in comments:
                processed_comments.append({
                    'author': comment['user']['login'],
                    'content': comment['body'],
                    'created_at': comment['created_at'],
                    'url': comment['html_url']
                })
            
            return processed_comments
            
        except Exception as e:
            logger.error(f"获取Issue评论失败: {e}")
            return []