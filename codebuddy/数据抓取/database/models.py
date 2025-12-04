import sqlite3
from datetime import datetime
from typing import List, Dict, Optional
import json

class DatabaseManager:
    def __init__(self, db_path: str = 'comate_feedback.db'):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """初始化数据库表结构"""
        conn = sqlite3.connect(self.db_path)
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
        
        # 创建统计表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS statistics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date DATE,
                platform TEXT,
                category TEXT,
                count INTEGER,
                avg_sentiment REAL
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def insert_feedback(self, feedback_data: Dict) -> int:
        """插入反馈数据"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO feedback (
                platform, source_url, title, content, author, 
                created_at, sentiment_score, category, severity, 
                priority, tags, raw_data
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            feedback_data.get('platform'),
            feedback_data.get('source_url'),
            feedback_data.get('title'),
            feedback_data.get('content'),
            feedback_data.get('author'),
            feedback_data.get('created_at'),
            feedback_data.get('sentiment_score'),
            feedback_data.get('category'),
            feedback_data.get('severity'),
            feedback_data.get('priority'),
            json.dumps(feedback_data.get('tags', [])),
            json.dumps(feedback_data.get('raw_data', {}))
        ))
        
        feedback_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return feedback_id
    
    def get_feedback_by_status(self, status: str = 'pending') -> List[Dict]:
        """根据状态获取反馈"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM feedback WHERE status = ? 
            ORDER BY priority DESC, created_at DESC
        ''', (status,))
        
        columns = [description[0] for description in cursor.description]
        results = []
        for row in cursor.fetchall():
            feedback = dict(zip(columns, row))
            feedback['tags'] = json.loads(feedback['tags'] or '[]')
            feedback['raw_data'] = json.loads(feedback['raw_data'] or '{}')
            results.append(feedback)
        
        conn.close()
        return results
    
    def update_feedback_status(self, feedback_id: int, status: str):
        """更新反馈状态"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE feedback SET status = ? WHERE id = ?
        ''', (status, feedback_id))
        
        conn.commit()
        conn.close()
    
    def get_connection(self):
        """获取数据库连接"""
        return sqlite3.connect(self.db_path)
    
    def get_statistics(self, days: int = 30) -> Dict:
        """获取统计数据"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 按平台统计
        cursor.execute('''
            SELECT platform, COUNT(*) as count, AVG(sentiment_score) as avg_sentiment
            FROM feedback 
            WHERE created_at >= datetime('now', '-{} days')
            GROUP BY platform
        '''.format(days))
        
        platform_stats = cursor.fetchall()
        
        # 按类别统计
        cursor.execute('''
            SELECT category, COUNT(*) as count
            FROM feedback 
            WHERE created_at >= datetime('now', '-{} days')
            GROUP BY category
        '''.format(days))
        
        category_stats = cursor.fetchall()
        
        conn.close()
        
        return {
            'platform_stats': platform_stats,
            'category_stats': category_stats
        }
