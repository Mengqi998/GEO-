#!/usr/bin/env python3
"""
Comate负面评价专项爬虫
专门抓取与Comate相关的负面用户反馈
"""

import requests
import sqlite3
import json
import re
from datetime import datetime
from bs4 import BeautifulSoup
import time

class ComateNegativeCrawler:
    def __init__(self):
        self.comate_keywords = [
            'comate', 'comate.ai', 'comate ai', 'comate-ai',
            'comate编程', 'comate代码', 'comate助手'
        ]
        
        self.negative_keywords = [
            # 中文负面词汇
            '不好用', '难用', '垃圾', '差劲', '失望', '糟糕', '问题', '错误', 
            '崩溃', '卡顿', '慢', '无法使用', '不能用', '有bug', '故障',
            '不满意', '抱怨', '投诉', '差评', '不推荐', '后悔', '坑',
            
            # 英文负面词汇
            'bad', 'terrible', 'awful', 'horrible', 'disappointing',
            'useless', 'broken', 'buggy', 'slow', 'crash', 'error',
            'problem', 'issue', 'fail', 'worst', 'hate', 'regret'
        ]
    
    def is_comate_related(self, text):
        """检查文本是否与Comate相关"""
        text_lower = text.lower()
        return any(keyword.lower() in text_lower for keyword in self.comate_keywords)
    
    def is_negative_feedback(self, text):
        """检查是否为负面反馈"""
        text_lower = text.lower()
        negative_count = sum(1 for keyword in self.negative_keywords if keyword in text_lower)
        return negative_count >= 1
    
    def calculate_negativity_score(self, text):
        """计算负面程度分数 (0-100)"""
        text_lower = text.lower()
        negative_matches = [keyword for keyword in self.negative_keywords if keyword in text_lower]
        
        # 基础分数
        base_score = len(negative_matches) * 10
        
        # 强烈负面词汇加权
        strong_negative = ['垃圾', '糟糕', 'terrible', 'awful', 'hate', '崩溃', 'crash']
        strong_matches = sum(1 for word in strong_negative if word in text_lower)
        
        final_score = min(100, base_score + strong_matches * 20)
        return final_score
    
    def crawl_github_comate_issues(self):
        """抓取GitHub上Comate相关的负面Issues"""
        print("🐙 搜索GitHub上的Comate相关问题...")
        
        results = []
        try:
            # 搜索Comate相关的Issues
            search_queries = [
                'comate bug', 'comate error', 'comate problem', 
                'comate issue', 'comate不好用', 'comate问题'
            ]
            
            for query in search_queries:
                url = f"https://api.github.com/search/issues"
                params = {
                    'q': f'{query} type:issue',
                    'sort': 'updated',
                    'per_page': 10
                }
                
                response = requests.get(url, params=params, timeout=10)
                if response.status_code == 200:
                    data = response.json()
                    
                    for item in data.get('items', []):
                        title = item.get('title', '')
                        body = item.get('body', '') or ''
                        full_text = f"{title} {body}"
                        
                        if self.is_comate_related(full_text) and self.is_negative_feedback(full_text):
                            negativity_score = self.calculate_negativity_score(full_text)
                            
                            results.append({
                                'platform': 'github',
                                'source_url': item.get('html_url', ''),
                                'title': title,
                                'content': body[:500],
                                'author': item.get('user', {}).get('login', 'unknown'),
                                'created_at': item.get('created_at', ''),
                                'category': self.classify_issue(full_text),
                                'severity': self.get_severity(negativity_score),
                                'priority': min(95, 50 + negativity_score // 2),
                                'negativity_score': negativity_score,
                                'tags': json.dumps(['comate', 'negative', 'github']),
                                'raw_data': json.dumps({
                                    'issue_number': item.get('number'),
                                    'state': item.get('state'),
                                    'labels': [label.get('name') for label in item.get('labels', [])]
                                })
                            })
                
                time.sleep(1)  # 避免API限制
            
            print(f"  ✅ GitHub搜索完成，找到 {len(results)} 条Comate负面反馈")
            
        except Exception as e:
            print(f"  ❌ GitHub搜索失败: {e}")
        
        return results
    
    def crawl_stackoverflow_comate(self):
        """抓取StackOverflow上Comate相关的负面问题"""
        print("📚 搜索StackOverflow上的Comate问题...")
        
        results = []
        try:
            url = "https://api.stackexchange.com/2.3/search"
            params = {
                'order': 'desc',
                'sort': 'creation',
                'intitle': 'comate',
                'site': 'stackoverflow',
                'pagesize': 20,
                'filter': 'withbody'
            }
            
            response = requests.get(url, params=params, timeout=10)
            if response.status_code == 200:
                data = response.json()
                
                for item in data.get('items', []):
                    title = item.get('title', '')
                    body = item.get('body', '') or ''
                    full_text = f"{title} {body}"
                    
                    if self.is_comate_related(full_text) and self.is_negative_feedback(full_text):
                        negativity_score = self.calculate_negativity_score(full_text)
                        
                        results.append({
                            'platform': 'stackoverflow',
                            'source_url': item.get('link', ''),
                            'title': title,
                            'content': body[:500],
                            'author': item.get('owner', {}).get('display_name', 'anonymous'),
                            'created_at': datetime.fromtimestamp(item.get('creation_date', 0)).isoformat(),
                            'category': self.classify_issue(full_text),
                            'severity': self.get_severity(negativity_score),
                            'priority': min(95, 50 + negativity_score // 2),
                            'negativity_score': negativity_score,
                            'tags': json.dumps(['comate', 'negative', 'stackoverflow']),
                            'raw_data': json.dumps({
                                'question_id': item.get('question_id'),
                                'score': item.get('score'),
                                'view_count': item.get('view_count')
                            })
                        })
            
            print(f"  ✅ StackOverflow搜索完成，找到 {len(results)} 条Comate负面反馈")
            
        except Exception as e:
            print(f"  ❌ StackOverflow搜索失败: {e}")
        
        return results
    
    def crawl_reddit_comate(self):
        """搜索Reddit上的Comate负面讨论"""
        print("🔍 搜索Reddit上的Comate讨论...")
        
        results = []
        try:
            # 使用Reddit的JSON API（无需认证）
            subreddits = ['programming', 'MachineLearning', 'artificial', 'coding']
            
            for subreddit in subreddits:
                url = f"https://www.reddit.com/r/{subreddit}/search.json"
                params = {
                    'q': 'comate',
                    'sort': 'new',
                    'limit': 10,
                    'restrict_sr': 1
                }
                
                headers = {'User-Agent': 'CoMate-Feedback-Crawler/1.0'}
                response = requests.get(url, params=params, headers=headers, timeout=10)
                
                if response.status_code == 200:
                    data = response.json()
                    
                    for post in data.get('data', {}).get('children', []):
                        post_data = post.get('data', {})
                        title = post_data.get('title', '')
                        selftext = post_data.get('selftext', '') or ''
                        full_text = f"{title} {selftext}"
                        
                        if self.is_comate_related(full_text) and self.is_negative_feedback(full_text):
                            negativity_score = self.calculate_negativity_score(full_text)
                            
                            results.append({
                                'platform': 'reddit',
                                'source_url': f"https://reddit.com{post_data.get('permalink', '')}",
                                'title': title,
                                'content': selftext[:500],
                                'author': post_data.get('author', 'unknown'),
                                'created_at': datetime.fromtimestamp(post_data.get('created_utc', 0)).isoformat(),
                                'category': self.classify_issue(full_text),
                                'severity': self.get_severity(negativity_score),
                                'priority': min(95, 50 + negativity_score // 2),
                                'negativity_score': negativity_score,
                                'tags': json.dumps(['comate', 'negative', 'reddit']),
                                'raw_data': json.dumps({
                                    'subreddit': post_data.get('subreddit'),
                                    'score': post_data.get('score'),
                                    'num_comments': post_data.get('num_comments')
                                })
                            })
                
                time.sleep(2)  # Reddit API限制
            
            print(f"  ✅ Reddit搜索完成，找到 {len(results)} 条Comate负面反馈")
            
        except Exception as e:
            print(f"  ❌ Reddit搜索失败: {e}")
        
        return results
    
    def classify_issue(self, text):
        """根据文本内容分类问题"""
        text_lower = text.lower()
        
        if any(word in text_lower for word in ['crash', 'error', 'bug', '崩溃', '错误', '故障']):
            return '功能缺陷'
        elif any(word in text_lower for word in ['slow', 'lag', 'performance', '慢', '卡顿', '性能']):
            return '响应慢'
        elif any(word in text_lower for word in ['ui', 'interface', 'design', '界面', '设计']):
            return 'UI设计'
        elif any(word in text_lower for word in ['browser', 'chrome', 'firefox', '浏览器', '兼容']):
            return '浏览器兼容'
        elif any(word in text_lower for word in ['security', 'privacy', 'data', '安全', '隐私', '数据']):
            return '数据泄露'
        else:
            return '功能改进'
    
    def get_severity(self, negativity_score):
        """根据负面程度确定严重级别"""
        if negativity_score >= 80:
            return '紧急'
        elif negativity_score >= 60:
            return '高'
        elif negativity_score >= 40:
            return '中'
        else:
            return '低'
    
    def save_to_database(self, feedback_list):
        """保存到数据库"""
        if not feedback_list:
            return 0
        
        try:
            conn = sqlite3.connect('comate_feedback.db')
            cursor = conn.cursor()
            
            saved_count = 0
            for feedback in feedback_list:
                # 检查是否已存在
                cursor.execute('SELECT COUNT(*) FROM feedback WHERE source_url = ?', 
                             (feedback['source_url'],))
                
                if cursor.fetchone()[0] == 0:
                    cursor.execute('''
                        INSERT INTO feedback (
                            platform, source_url, title, content, author, 
                            created_at, category, severity, priority, status,
                            tags, raw_data, sentiment_score
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        feedback['platform'], feedback['source_url'], feedback['title'],
                        feedback['content'], feedback['author'], feedback['created_at'],
                        feedback['category'], feedback['severity'], feedback['priority'],
                        'pending', feedback['tags'], feedback['raw_data'],
                        -feedback['negativity_score'] / 100  # 转换为负面情感分数
                    ))
                    saved_count += 1
            
            conn.commit()
            conn.close()
            
            return saved_count
            
        except Exception as e:
            print(f"❌ 保存数据失败: {e}")
            return 0
    
    def run_crawl(self):
        """执行完整的Comate负面反馈抓取"""
        print("=" * 80)
        print("🎯 Comate负面用户评价专项抓取")
        print("=" * 80)
        
        all_results = []
        
        # 抓取各个平台
        github_results = self.crawl_github_comate_issues()
        all_results.extend(github_results)
        
        stackoverflow_results = self.crawl_stackoverflow_comate()
        all_results.extend(stackoverflow_results)
        
        reddit_results = self.crawl_reddit_comate()
        all_results.extend(reddit_results)
        
        # 保存到数据库
        if all_results:
            saved_count = self.save_to_database(all_results)
            
            print(f"\n🎉 Comate负面反馈抓取完成！")
            print(f"📊 总共找到: {len(all_results)} 条负面反馈")
            print(f"💾 成功保存: {saved_count} 条新数据")
            
            # 统计信息
            platforms = {}
            categories = {}
            high_priority = 0
            
            for result in all_results:
                platform = result['platform']
                category = result['category']
                priority = result['priority']
                
                platforms[platform] = platforms.get(platform, 0) + 1
                categories[category] = categories.get(category, 0) + 1
                
                if priority >= 80:
                    high_priority += 1
            
            print(f"\n📈 抓取统计:")
            print(f"  平台分布: {platforms}")
            print(f"  问题分类: {categories}")
            print(f"  高优先级: {high_priority} 条")
            
            # 显示最严重的几个问题
            serious_issues = sorted(all_results, key=lambda x: x['priority'], reverse=True)[:3]
            print(f"\n🚨 最严重的问题:")
            for i, issue in enumerate(serious_issues, 1):
                print(f"  {i}. [{issue['platform']}] {issue['title'][:50]}... (优先级: {issue['priority']})")
            
        else:
            print("⚠️  未找到Comate相关的负面反馈")
        
        print(f"\n💡 查看详细数据:")
        print(f"  Web界面: http://localhost:8000")
        print(f"  命令行: python3 view_data.py")

def main():
    crawler = ComateNegativeCrawler()
    crawler.run_crawl()

if __name__ == "__main__":
    main()