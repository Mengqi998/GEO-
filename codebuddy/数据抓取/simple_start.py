#!/usr/bin/env python3
"""
简化版启动脚本（不依赖外部库）
"""

import os
import sys
import sqlite3
import json
from datetime import datetime
from http.server import HTTPServer, SimpleHTTPRequestHandler
import threading
import time

def init_database():
    """初始化数据库"""
    print("🗄️  初始化数据库...")
    
    conn = sqlite3.connect('comate_feedback.db')
    cursor = conn.cursor()
    
    # 创建反馈数据表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            platform TEXT NOT NULL,
            source_url TEXT,
            title TEXT,
            content TEXT NOT NULL,
            author TEXT,
            created_at DATETIME,
            collected_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            sentiment_score REAL,
            category TEXT,
            severity TEXT,
            priority INTEGER,
            status TEXT DEFAULT 'pending',
            tags TEXT,
            raw_data TEXT
        )
    ''')
    
    # 创建解决方案表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS solutions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            feedback_id INTEGER,
            solution_text TEXT NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            status TEXT DEFAULT 'proposed',
            assignee TEXT,
            FOREIGN KEY (feedback_id) REFERENCES feedback (id)
        )
    ''')
    
    conn.commit()
    conn.close()
    print("  ✓ 数据库初始化完成")

def add_sample_data():
    """添加示例数据"""
    print("📝 添加示例数据...")
    
    conn = sqlite3.connect('comate_feedback.db')
    cursor = conn.cursor()
    
    sample_data = [
        {
            'platform': 'github',
            'source_url': 'https://github.com/comate-ai/comate/issues/1',
            'title': '系统启动时崩溃',
            'content': '在Windows 10环境下启动应用时经常出现崩溃，错误代码0x0001，严重影响用户使用',
            'author': 'user1',
            'created_at': datetime.now().isoformat(),
            'sentiment_score': -0.8,
            'category': '功能缺陷',
            'severity': '紧急',
            'priority': 95,
            'tags': json.dumps(['崩溃', 'Windows', '启动']),
            'raw_data': json.dumps({'issue_number': 1, 'labels': ['bug', 'critical']})
        },
        {
            'platform': 'forum',
            'source_url': 'https://forum.comate.ai/topic/123',
            'title': '界面响应速度慢',
            'content': '使用过程中发现界面响应很慢，特别是在处理大文件时，希望能够优化性能',
            'author': 'user2',
            'created_at': datetime.now().isoformat(),
            'sentiment_score': -0.5,
            'category': '响应慢',
            'severity': '中',
            'priority': 70,
            'tags': json.dumps(['性能', '响应慢', '大文件']),
            'raw_data': json.dumps({'forum_id': 123, 'replies': 5})
        },
        {
            'platform': 'stackoverflow',
            'source_url': 'https://stackoverflow.com/questions/123456',
            'title': '希望添加自动保存功能',
            'content': '建议添加自动保存功能，避免意外关闭时丢失工作内容，这对用户体验很重要',
            'author': 'user3',
            'created_at': datetime.now().isoformat(),
            'sentiment_score': 0.2,
            'category': '新功能需求',
            'severity': '低',
            'priority': 40,
            'tags': json.dumps(['功能请求', '自动保存']),
            'raw_data': json.dumps({'question_id': 123456, 'score': 15})
        },
        {
            'platform': 'reddit',
            'source_url': 'https://reddit.com/r/programming/comments/abc123',
            'title': '浏览器兼容性问题',
            'content': '在Chrome浏览器中显示异常，部分功能无法正常使用，Firefox中正常',
            'author': 'user4',
            'created_at': datetime.now().isoformat(),
            'sentiment_score': -0.6,
            'category': '浏览器兼容',
            'severity': '高',
            'priority': 80,
            'tags': json.dumps(['兼容性', 'Chrome', '浏览器']),
            'raw_data': json.dumps({'post_id': 'abc123', 'upvotes': 25})
        },
        {
            'platform': 'twitter',
            'source_url': 'https://twitter.com/user5/status/123456789',
            'title': '数据安全担忧',
            'content': '担心用户数据的安全性，希望能够加强数据保护措施，增加用户信任',
            'author': 'user5',
            'created_at': datetime.now().isoformat(),
            'sentiment_score': -0.4,
            'category': '数据泄露',
            'severity': '高',
            'priority': 85,
            'tags': json.dumps(['安全', '数据保护', '隐私']),
            'raw_data': json.dumps({'tweet_id': '123456789', 'retweets': 10})
        }
    ]
    
    for data in sample_data:
        cursor.execute('''
            INSERT INTO feedback (
                platform, source_url, title, content, author, 
                created_at, sentiment_score, category, severity, 
                priority, tags, raw_data
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            data['platform'], data['source_url'], data['title'], 
            data['content'], data['author'], data['created_at'],
            data['sentiment_score'], data['category'], data['severity'],
            data['priority'], data['tags'], data['raw_data']
        ))
    
    conn.commit()
    conn.close()
    print(f"  ✓ 已添加 {len(sample_data)} 条示例数据")

def get_dashboard_data():
    """获取仪表板数据"""
    conn = sqlite3.connect('comate_feedback.db')
    cursor = conn.cursor()
    
    # 获取统计数据
    cursor.execute('SELECT COUNT(*) FROM feedback')
    total_feedback = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM feedback WHERE status = "pending"')
    pending_feedback = cursor.fetchone()[0]
    
    cursor.execute('SELECT AVG(priority) FROM feedback')
    avg_priority = cursor.fetchone()[0] or 0
    
    cursor.execute('SELECT platform, COUNT(*) FROM feedback GROUP BY platform')
    platform_stats = cursor.fetchall()
    
    cursor.execute('SELECT category, COUNT(*) FROM feedback GROUP BY category')
    category_stats = cursor.fetchall()
    
    cursor.execute('SELECT severity, COUNT(*) FROM feedback GROUP BY severity')
    severity_stats = cursor.fetchall()
    
    # 获取最新反馈
    cursor.execute('''
        SELECT title, content, category, severity, priority, platform, created_at 
        FROM feedback 
        ORDER BY created_at DESC 
        LIMIT 10
    ''')
    recent_feedback = cursor.fetchall()
    
    conn.close()
    
    return {
        'total_feedback': total_feedback,
        'pending_feedback': pending_feedback,
        'avg_priority': round(avg_priority, 1),
        'platform_stats': platform_stats,
        'category_stats': category_stats,
        'severity_stats': severity_stats,
        'recent_feedback': recent_feedback
    }

def create_simple_dashboard():
    """创建简单的HTML仪表板"""
    data = get_dashboard_data()
    
    html_content = f'''
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Comate负向反馈管理系统</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            margin: 0;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 30px;
            text-align: center;
        }}
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }}
        .stat-card {{
            background: white;
            padding: 25px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            text-align: center;
        }}
        .stat-number {{
            font-size: 2.5em;
            font-weight: bold;
            color: #667eea;
            margin-bottom: 10px;
        }}
        .stat-label {{
            color: #666;
            font-size: 1.1em;
        }}
        .section {{
            background: white;
            padding: 25px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            margin-bottom: 20px;
        }}
        .section h2 {{
            color: #333;
            border-bottom: 2px solid #667eea;
            padding-bottom: 10px;
            margin-bottom: 20px;
        }}
        .feedback-item {{
            border-left: 4px solid #667eea;
            padding: 15px;
            margin-bottom: 15px;
            background: #f8f9fa;
            border-radius: 0 5px 5px 0;
        }}
        .feedback-title {{
            font-weight: bold;
            color: #333;
            margin-bottom: 8px;
        }}
        .feedback-content {{
            color: #666;
            margin-bottom: 10px;
            line-height: 1.5;
        }}
        .feedback-meta {{
            display: flex;
            gap: 15px;
            font-size: 0.9em;
            color: #888;
        }}
        .priority-high {{ border-left-color: #e74c3c; }}
        .priority-medium {{ border-left-color: #f39c12; }}
        .priority-low {{ border-left-color: #27ae60; }}
        .stats-list {{
            list-style: none;
            padding: 0;
        }}
        .stats-list li {{
            display: flex;
            justify-content: space-between;
            padding: 8px 0;
            border-bottom: 1px solid #eee;
        }}
        .refresh-btn {{
            background: #667eea;
            color: white;
            border: none;
            padding: 10px 20px;
            border-radius: 5px;
            cursor: pointer;
            font-size: 1em;
        }}
        .refresh-btn:hover {{
            background: #5a6fd8;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🎯 Comate负向反馈管理系统</h1>
            <p>智能化用户反馈分析与处理平台</p>
            <button class="refresh-btn" onclick="location.reload()">🔄 刷新数据</button>
        </div>
        
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-number">{data['total_feedback']}</div>
                <div class="stat-label">总反馈数</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{data['pending_feedback']}</div>
                <div class="stat-label">待处理</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{data['avg_priority']}</div>
                <div class="stat-label">平均优先级</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{len(data['platform_stats'])}</div>
                <div class="stat-label">数据源平台</div>
            </div>
        </div>
        
        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-bottom: 30px;">
            <div class="section">
                <h2>📊 平台分布</h2>
                <ul class="stats-list">
                    {''.join([f'<li><span>{platform}</span><span>{count}</span></li>' for platform, count in data['platform_stats']])}
                </ul>
            </div>
            
            <div class="section">
                <h2>🏷️ 问题分类</h2>
                <ul class="stats-list">
                    {''.join([f'<li><span>{category}</span><span>{count}</span></li>' for category, count in data['category_stats']])}
                </ul>
            </div>
        </div>
        
        <div class="section">
            <h2>📋 最新反馈</h2>
            {''.join([f'''
            <div class="feedback-item priority-{'high' if priority >= 80 else 'medium' if priority >= 50 else 'low'}">
                <div class="feedback-title">{title}</div>
                <div class="feedback-content">{content[:100]}{'...' if len(content) > 100 else ''}</div>
                <div class="feedback-meta">
                    <span>📱 {platform}</span>
                    <span>🏷️ {category}</span>
                    <span>⚠️ {severity}</span>
                    <span>📊 优先级: {priority}</span>
                    <span>📅 {created_at[:10]}</span>
                </div>
            </div>
            ''' for title, content, category, severity, priority, platform, created_at in data['recent_feedback']])}
        </div>
        
        <div class="section">
            <h2>ℹ️ 系统信息</h2>
            <p><strong>版本:</strong> 1.0.0</p>
            <p><strong>状态:</strong> 🟢 运行正常</p>
            <p><strong>数据库:</strong> SQLite</p>
            <p><strong>最后更新:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        </div>
    </div>
</body>
</html>
    '''
    
    with open('dashboard.html', 'w', encoding='utf-8') as f:
        f.write(html_content)

def start_web_server():
    """启动简单的Web服务器"""
    class DashboardHandler(SimpleHTTPRequestHandler):
        def do_GET(self):
            if self.path == '/' or self.path == '/dashboard':
                create_simple_dashboard()
                self.path = '/dashboard.html'
            return super().do_GET()
    
    server = HTTPServer(('localhost', 8000), DashboardHandler)
    print("🌐 Web服务器启动成功: http://localhost:8000")
    server.serve_forever()

def main():
    print("=" * 60)
    print("🚀 Comate负向反馈管理系统 - 简化版启动")
    print("=" * 60)
    
    try:
        # 初始化数据库
        init_database()
        
        # 检查是否有数据，没有则添加示例数据
        conn = sqlite3.connect('comate_feedback.db')
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) FROM feedback')
        count = cursor.fetchone()[0]
        conn.close()
        
        if count == 0:
            add_sample_data()
        else:
            print(f"📊 数据库中已有 {count} 条反馈数据")
        
        # 创建仪表板
        create_simple_dashboard()
        print("📊 仪表板生成完成")
        
        print("\n🎉 系统启动成功！")
        print("📋 功能说明:")
        print("  • 数据库: SQLite (comate_feedback.db)")
        print("  • 仪表板: dashboard.html")
        print("  • Web服务: http://localhost:8000")
        
        print("\n🔧 可用操作:")
        print("  1. 直接打开 dashboard.html 查看仪表板")
        print("  2. 按 Ctrl+C 退出")
        print("  3. 等待依赖包安装完成后运行完整版本")
        
        # 启动Web服务器
        print("\n🌐 启动Web服务器...")
        start_web_server()
        
    except KeyboardInterrupt:
        print("\n👋 系统已停止")
    except Exception as e:
        print(f"❌ 启动失败: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())