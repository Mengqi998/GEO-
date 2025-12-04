#!/usr/bin/env python3
"""
快速爬虫启动脚本
"""

import os
import sys
import sqlite3
from datetime import datetime

def simple_github_crawl():
    """简单的GitHub数据抓取"""
    print("🐙 开始GitHub数据抓取...")
    
    try:
        import requests
        from bs4 import BeautifulSoup
        
        # 抓取GitHub上的公开问题（不需要API密钥）
        url = "https://github.com/microsoft/vscode/issues"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # 查找issue链接
            issues = soup.find_all('a', {'data-hovercard-type': 'issue'})[:3]  # 只取前3个
            
            crawled_data = []
            for issue in issues:
                title = issue.get_text(strip=True)
                if title and len(title) > 10:  # 过滤太短的标题
                    crawled_data.append({
                        'platform': 'github',
                        'title': title,
                        'content': f'GitHub issue: {title}',
                        'author': 'github_user',
                        'source_url': f"https://github.com{issue.get('href', '')}",
                        'category': '功能缺陷' if any(word in title.lower() for word in ['bug', 'error', 'crash', 'fail']) else '功能改进',
                        'severity': '中',
                        'priority': 60,
                        'created_at': datetime.now().isoformat()
                    })
            
            print(f"  ✅ GitHub抓取完成，获取 {len(crawled_data)} 条数据")
            return crawled_data
        else:
            print(f"  ⚠️  GitHub访问失败: {response.status_code}")
            return []
            
    except Exception as e:
        print(f"  ❌ GitHub抓取失败: {e}")
        return []

def simple_stackoverflow_crawl():
    """简单的StackOverflow数据抓取"""
    print("📚 开始StackOverflow数据抓取...")
    
    try:
        import requests
        
        # 使用StackOverflow API（无需密钥）
        url = "https://api.stackexchange.com/2.3/questions"
        params = {
            'order': 'desc',
            'sort': 'creation',
            'tagged': 'python',
            'site': 'stackoverflow',
            'pagesize': 3,
            'filter': 'withbody'
        }
        
        response = requests.get(url, params=params, timeout=10)
        if response.status_code == 200:
            data = response.json()
            
            crawled_data = []
            for item in data.get('items', []):
                title = item.get('title', '')
                body = item.get('body', '')[:200]  # 只取前200字符
                
                if title:
                    crawled_data.append({
                        'platform': 'stackoverflow',
                        'title': title,
                        'content': body,
                        'author': item.get('owner', {}).get('display_name', 'anonymous'),
                        'source_url': item.get('link', ''),
                        'category': '新功能需求' if '?' in title else '功能缺陷',
                        'severity': '低',
                        'priority': 45,
                        'created_at': datetime.now().isoformat()
                    })
            
            print(f"  ✅ StackOverflow抓取完成，获取 {len(crawled_data)} 条数据")
            return crawled_data
        else:
            print(f"  ⚠️  StackOverflow访问失败: {response.status_code}")
            return []
            
    except Exception as e:
        print(f"  ❌ StackOverflow抓取失败: {e}")
        return []

def save_to_database(data_list):
    """保存数据到数据库"""
    if not data_list:
        return 0
    
    try:
        conn = sqlite3.connect('comate_feedback.db')
        cursor = conn.cursor()
        
        saved_count = 0
        for data in data_list:
            cursor.execute('''
                INSERT INTO feedback (
                    platform, source_url, title, content, author, 
                    created_at, category, severity, priority
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                data['platform'], data['source_url'], data['title'], 
                data['content'], data['author'], data['created_at'],
                data['category'], data['severity'], data['priority']
            ))
            saved_count += 1
        
        conn.commit()
        conn.close()
        
        print(f"💾 已保存 {saved_count} 条数据到数据库")
        return saved_count
        
    except Exception as e:
        print(f"❌ 保存数据失败: {e}")
        return 0

def main():
    print("=" * 60)
    print("🚀 快速爬虫测试")
    print("=" * 60)
    
    all_data = []
    
    # 抓取GitHub数据
    github_data = simple_github_crawl()
    all_data.extend(github_data)
    
    # 抓取StackOverflow数据
    so_data = simple_stackoverflow_crawl()
    all_data.extend(so_data)
    
    # 保存到数据库
    if all_data:
        saved_count = save_to_database(all_data)
        
        print(f"\n🎉 爬取完成！")
        print(f"📊 总共抓取: {len(all_data)} 条数据")
        print(f"💾 成功保存: {saved_count} 条数据")
        
        # 显示抓取摘要
        platforms = {}
        for item in all_data:
            platform = item['platform']
            platforms[platform] = platforms.get(platform, 0) + 1
        
        print(f"📈 平台分布: {platforms}")
        
        print(f"\n💡 查看数据:")
        print(f"  Web界面: http://localhost:8000")
        print(f"  命令行: python3 view_data.py")
        
    else:
        print("⚠️  未抓取到任何数据")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())