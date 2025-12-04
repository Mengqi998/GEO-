#!/usr/bin/env python3
"""
数据查看工具 - 查看所有抓取到的反馈数据
"""

import sqlite3
import json
from datetime import datetime

def view_all_feedback():
    """查看所有反馈数据"""
    try:
        conn = sqlite3.connect('comate_feedback.db')
        cursor = conn.cursor()
        
        # 获取所有反馈数据
        cursor.execute('''
            SELECT id, platform, title, content, author, category, 
                   severity, priority, status, created_at, source_url
            FROM feedback 
            ORDER BY priority DESC, created_at DESC
        ''')
        
        feedbacks = cursor.fetchall()
        conn.close()
        
        if not feedbacks:
            print("📭 暂无反馈数据")
            return
        
        print("=" * 100)
        print(f"📊 所有反馈数据 (共 {len(feedbacks)} 条)")
        print("=" * 100)
        
        for i, feedback in enumerate(feedbacks, 1):
            id, platform, title, content, author, category, severity, priority, status, created_at, source_url = feedback
            
            # 根据优先级设置颜色标识
            if priority >= 80:
                priority_icon = "🔴"
            elif priority >= 60:
                priority_icon = "🟡"
            else:
                priority_icon = "🟢"
            
            # 根据状态设置图标
            status_icons = {
                'pending': '⏳',
                'processing': '🔄',
                'resolved': '✅',
                'closed': '🔒'
            }
            status_icon = status_icons.get(status, '❓')
            
            print(f"\n{i}. {priority_icon} 【{platform.upper()}】{title}")
            print(f"   📝 内容: {content[:80]}{'...' if len(content) > 80 else ''}")
            print(f"   👤 作者: {author}")
            print(f"   🏷️  分类: {category} | ⚠️  严重程度: {severity}")
            print(f"   📊 优先级: {priority} | {status_icon} 状态: {status}")
            print(f"   📅 时间: {created_at[:19]} | 🔗 链接: {source_url}")
            print("-" * 100)
        
    except Exception as e:
        print(f"❌ 查看数据失败: {e}")

def view_statistics():
    """查看统计信息"""
    try:
        conn = sqlite3.connect('comate_feedback.db')
        cursor = conn.cursor()
        
        print("\n" + "=" * 60)
        print("📈 数据统计")
        print("=" * 60)
        
        # 总体统计
        cursor.execute('SELECT COUNT(*) FROM feedback')
        total = cursor.fetchone()[0]
        print(f"📊 总反馈数: {total}")
        
        # 按平台统计
        cursor.execute('SELECT platform, COUNT(*) FROM feedback GROUP BY platform ORDER BY COUNT(*) DESC')
        platform_stats = cursor.fetchall()
        print(f"\n🌐 平台分布:")
        for platform, count in platform_stats:
            percentage = (count / total * 100) if total > 0 else 0
            print(f"   {platform:<15} {count:>3} 条 ({percentage:.1f}%)")
        
        # 按分类统计
        cursor.execute('SELECT category, COUNT(*) FROM feedback GROUP BY category ORDER BY COUNT(*) DESC')
        category_stats = cursor.fetchall()
        print(f"\n🏷️  分类分布:")
        for category, count in category_stats:
            percentage = (count / total * 100) if total > 0 else 0
            print(f"   {category:<15} {count:>3} 条 ({percentage:.1f}%)")
        
        # 按严重程度统计
        cursor.execute('SELECT severity, COUNT(*) FROM feedback GROUP BY severity ORDER BY COUNT(*) DESC')
        severity_stats = cursor.fetchall()
        print(f"\n⚠️  严重程度分布:")
        for severity, count in severity_stats:
            percentage = (count / total * 100) if total > 0 else 0
            print(f"   {severity:<15} {count:>3} 条 ({percentage:.1f}%)")
        
        # 按状态统计
        cursor.execute('SELECT status, COUNT(*) FROM feedback GROUP BY status ORDER BY COUNT(*) DESC')
        status_stats = cursor.fetchall()
        print(f"\n📋 状态分布:")
        for status, count in status_stats:
            percentage = (count / total * 100) if total > 0 else 0
            print(f"   {status:<15} {count:>3} 条 ({percentage:.1f}%)")
        
        # 优先级分布
        cursor.execute('SELECT AVG(priority), MIN(priority), MAX(priority) FROM feedback')
        avg_priority, min_priority, max_priority = cursor.fetchone()
        print(f"\n📊 优先级统计:")
        print(f"   平均优先级: {avg_priority:.1f}")
        print(f"   最低优先级: {min_priority}")
        print(f"   最高优先级: {max_priority}")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ 统计数据失败: {e}")

def view_by_category(category=None):
    """按分类查看数据"""
    try:
        conn = sqlite3.connect('comate_feedback.db')
        cursor = conn.cursor()
        
        if category:
            cursor.execute('''
                SELECT id, platform, title, content, author, severity, priority, created_at
                FROM feedback 
                WHERE category = ?
                ORDER BY priority DESC, created_at DESC
            ''', (category,))
            print(f"\n🏷️  分类【{category}】的反馈数据:")
        else:
            # 显示所有分类
            cursor.execute('SELECT DISTINCT category FROM feedback ORDER BY category')
            categories = [row[0] for row in cursor.fetchall()]
            print(f"\n🏷️  所有分类:")
            for i, cat in enumerate(categories, 1):
                print(f"   {i}. {cat}")
            conn.close()
            return categories
        
        feedbacks = cursor.fetchall()
        conn.close()
        
        if not feedbacks:
            print(f"   📭 该分类暂无数据")
            return
        
        for i, feedback in enumerate(feedbacks, 1):
            id, platform, title, content, author, severity, priority, created_at = feedback
            print(f"\n   {i}. 【{platform}】{title}")
            print(f"      📝 {content[:60]}{'...' if len(content) > 60 else ''}")
            print(f"      👤 {author} | ⚠️  {severity} | 📊 {priority} | 📅 {created_at[:10]}")
        
    except Exception as e:
        print(f"❌ 查看分类数据失败: {e}")

def view_high_priority():
    """查看高优先级反馈"""
    try:
        conn = sqlite3.connect('comate_feedback.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, platform, title, content, author, category, severity, priority, created_at
            FROM feedback 
            WHERE priority >= 80
            ORDER BY priority DESC, created_at DESC
        ''')
        
        feedbacks = cursor.fetchall()
        conn.close()
        
        print(f"\n🔴 高优先级反馈 (优先级 ≥ 80，共 {len(feedbacks)} 条):")
        print("=" * 80)
        
        if not feedbacks:
            print("   📭 暂无高优先级反馈")
            return
        
        for i, feedback in enumerate(feedbacks, 1):
            id, platform, title, content, author, category, severity, priority, created_at = feedback
            print(f"\n🚨 {i}. 【{platform}】{title}")
            print(f"   📝 内容: {content}")
            print(f"   👤 作者: {author} | 🏷️  分类: {category}")
            print(f"   ⚠️  严重程度: {severity} | 📊 优先级: {priority}")
            print(f"   📅 时间: {created_at[:19]}")
            print("-" * 80)
        
    except Exception as e:
        print(f"❌ 查看高优先级数据失败: {e}")

def export_data():
    """导出数据到文件"""
    try:
        conn = sqlite3.connect('comate_feedback.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM feedback 
            ORDER BY priority DESC, created_at DESC
        ''')
        
        feedbacks = cursor.fetchall()
        
        # 获取列名
        cursor.execute("PRAGMA table_info(feedback)")
        columns = [row[1] for row in cursor.fetchall()]
        
        conn.close()
        
        # 导出为CSV格式
        import csv
        filename = f"feedback_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(columns)  # 写入表头
            writer.writerows(feedbacks)  # 写入数据
        
        print(f"✅ 数据已导出到: {filename}")
        print(f"📊 共导出 {len(feedbacks)} 条记录")
        
    except Exception as e:
        print(f"❌ 导出数据失败: {e}")

def main():
    print("=" * 80)
    print("🔍 Comate反馈数据查看工具")
    print("=" * 80)
    
    while True:
        print("\n📋 请选择操作:")
        print("1. 查看所有反馈数据")
        print("2. 查看统计信息")
        print("3. 按分类查看数据")
        print("4. 查看高优先级反馈")
        print("5. 导出数据到文件")
        print("0. 退出")
        
        try:
            choice = input("\n请输入选项 (0-5): ").strip()
            
            if choice == '0':
                print("👋 再见！")
                break
            elif choice == '1':
                view_all_feedback()
            elif choice == '2':
                view_statistics()
            elif choice == '3':
                categories = view_by_category()
                if categories:
                    try:
                        cat_choice = input(f"\n请输入分类编号 (1-{len(categories)}): ").strip()
                        cat_index = int(cat_choice) - 1
                        if 0 <= cat_index < len(categories):
                            view_by_category(categories[cat_index])
                        else:
                            print("❌ 无效的分类编号")
                    except ValueError:
                        print("❌ 请输入有效的数字")
            elif choice == '4':
                view_high_priority()
            elif choice == '5':
                export_data()
            else:
                print("❌ 无效选项，请重新选择")
                
        except KeyboardInterrupt:
            print("\n👋 再见！")
            break
        except Exception as e:
            print(f"❌ 操作失败: {e}")

if __name__ == "__main__":
    main()