#!/usr/bin/env python3
"""
SQL查询脚本 - 直接查询数据库
"""

import sqlite3
import json
from datetime import datetime

def run_sql_queries():
    """运行各种SQL查询"""
    print("🗄️ SQL查询脚本")
    print("=" * 80)
    
    try:
        conn = sqlite3.connect('comate_feedback.db')
        cursor = conn.cursor()
        
        # 1. 查看表结构
        print("📋 数据表结构:")
        cursor.execute("PRAGMA table_info(feedback)")
        columns = cursor.fetchall()
        for col in columns:
            print(f"  {col[1]} ({col[2]}) - {'NOT NULL' if col[3] else 'NULL'}")
        
        print("\n" + "="*80)
        
        # 2. 总体统计
        print("📊 总体统计:")
        cursor.execute("SELECT COUNT(*) FROM feedback")
        total_count = cursor.fetchone()[0]
        print(f"  总记录数: {total_count}")
        
        cursor.execute("SELECT COUNT(DISTINCT platform) FROM feedback")
        platform_count = cursor.fetchone()[0]
        print(f"  平台数量: {platform_count}")
        
        cursor.execute("SELECT COUNT(DISTINCT category) FROM feedback")
        category_count = cursor.fetchone()[0]
        print(f"  分类数量: {category_count}")
        
        print("\n" + "="*80)
        
        # 3. 按平台统计
        print("🌐 平台统计:")
        cursor.execute("""
            SELECT platform, COUNT(*) as count, 
                   AVG(priority) as avg_priority,
                   MAX(priority) as max_priority
            FROM feedback 
            GROUP BY platform 
            ORDER BY count DESC
        """)
        
        platform_stats = cursor.fetchall()
        for platform, count, avg_priority, max_priority in platform_stats:
            print(f"  {platform:<15} {count:>3}条 | 平均优先级:{avg_priority:>5.1f} | 最高:{max_priority:>3}")
        
        print("\n" + "="*80)
        
        # 4. 按分类统计
        print("🏷️ 分类统计:")
        cursor.execute("""
            SELECT category, COUNT(*) as count,
                   AVG(priority) as avg_priority,
                   severity
            FROM feedback 
            GROUP BY category, severity
            ORDER BY count DESC, avg_priority DESC
        """)
        
        category_stats = cursor.fetchall()
        for category, count, avg_priority, severity in category_stats:
            print(f"  {category:<12} | {severity:<4} | {count:>2}条 | 平均优先级:{avg_priority:>5.1f}")
        
        print("\n" + "="*80)
        
        # 5. 高优先级问题详情
        print("🔴 高优先级问题 (≥80):")
        cursor.execute("""
            SELECT platform, title, category, priority, severity, author, created_at
            FROM feedback 
            WHERE priority >= 80
            ORDER BY priority DESC
        """)
        
        high_priority = cursor.fetchall()
        for i, (platform, title, category, priority, severity, author, created_at) in enumerate(high_priority, 1):
            print(f"  {i}. [{platform}] {title[:50]}...")
            print(f"     分类:{category} | 优先级:{priority} | 严重程度:{severity} | 作者:{author}")
            print(f"     时间:{created_at[:19]}")
            print()
        
        print("="*80)
        
        # 6. Comate专项查询
        print("🎯 Comate专项数据:")
        cursor.execute("""
            SELECT platform, title, content, category, priority, severity, created_at, source_url
            FROM feedback 
            WHERE tags LIKE '%comate%' OR title LIKE '%comate%' OR content LIKE '%comate%'
            ORDER BY priority DESC
        """)
        
        comate_data = cursor.fetchall()
        if comate_data:
            print(f"  找到 {len(comate_data)} 条Comate相关反馈:")
            for i, (platform, title, content, category, priority, severity, created_at, source_url) in enumerate(comate_data, 1):
                priority_icon = "🔴" if priority >= 80 else "🟡" if priority >= 60 else "🟢"
                print(f"  {i}. {priority_icon} [{platform}] {title}")
                print(f"     内容: {content[:80]}...")
                print(f"     分类:{category} | 优先级:{priority} | 严重程度:{severity}")
                print(f"     时间:{created_at[:19]} | 链接:{source_url}")
                print()
        else:
            print("  未找到Comate相关数据")
        
        print("="*80)
        
        # 7. 最新数据
        print("📅 最新5条反馈:")
        cursor.execute("""
            SELECT platform, title, category, priority, created_at
            FROM feedback 
            ORDER BY created_at DESC
            LIMIT 5
        """)
        
        latest_data = cursor.fetchall()
        for i, (platform, title, category, priority, created_at) in enumerate(latest_data, 1):
            priority_icon = "🔴" if priority >= 80 else "🟡" if priority >= 60 else "🟢"
            print(f"  {i}. {priority_icon} [{platform}] {title[:50]}...")
            print(f"     分类:{category} | 优先级:{priority} | 时间:{created_at[:19]}")
        
        print("\n" + "="*80)
        
        # 8. 优先级分布
        print("📊 优先级分布:")
        cursor.execute("""
            SELECT 
                CASE 
                    WHEN priority >= 90 THEN '极高 (90-100)'
                    WHEN priority >= 80 THEN '高 (80-89)'
                    WHEN priority >= 60 THEN '中 (60-79)'
                    WHEN priority >= 40 THEN '低 (40-59)'
                    ELSE '极低 (<40)'
                END as priority_range,
                COUNT(*) as count
            FROM feedback 
            GROUP BY priority_range
            ORDER BY MIN(priority) DESC
        """)
        
        priority_dist = cursor.fetchall()
        for priority_range, count in priority_dist:
            print(f"  {priority_range:<12} {count:>3}条")
        
        print("\n" + "="*80)
        
        # 9. 状态统计
        print("📋 处理状态:")
        cursor.execute("""
            SELECT status, COUNT(*) as count
            FROM feedback 
            GROUP BY status
            ORDER BY count DESC
        """)
        
        status_stats = cursor.fetchall()
        status_icons = {
            'pending': '⏳ 待处理',
            'processing': '🔄 处理中',
            'resolved': '✅ 已解决',
            'closed': '🔒 已关闭'
        }
        
        for status, count in status_stats:
            status_display = status_icons.get(status, f'❓ {status}')
            print(f"  {status_display:<12} {count:>3}条")
        
        conn.close()
        
        print("\n🎉 SQL查询完成！")
        print("💡 提示: 可以修改此脚本添加自定义查询")
        
    except Exception as e:
        print(f"❌ SQL查询失败: {e}")

if __name__ == "__main__":
    run_sql_queries()