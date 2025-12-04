#!/usr/bin/env python3
"""
Comate负面反馈数据查看器
"""

import sqlite3
import json

def view_comate_feedback():
    print('🎯 Comate负面反馈数据详情')
    print('=' * 80)
    
    try:
        conn = sqlite3.connect('comate_feedback.db')
        cursor = conn.cursor()
        
        # 查询所有包含Comate相关的反馈
        cursor.execute('''
            SELECT platform, title, content, author, category, severity, priority, 
                   created_at, source_url, tags
            FROM feedback 
            WHERE tags LIKE '%comate%' OR title LIKE '%comate%' OR content LIKE '%comate%'
            ORDER BY priority DESC, created_at DESC
        ''')
        
        comate_feedbacks = cursor.fetchall()
        conn.close()
        
        if comate_feedbacks:
            print(f'📊 找到 {len(comate_feedbacks)} 条Comate相关负面反馈\n')
            
            for i, feedback in enumerate(comate_feedbacks, 1):
                platform, title, content, author, category, severity, priority, created_at, source_url, tags = feedback
                
                # 优先级颜色标识
                if priority >= 80:
                    priority_icon = '🔴'
                elif priority >= 60:
                    priority_icon = '🟡'
                else:
                    priority_icon = '🟢'
                
                print(f'{i}. {priority_icon} 【{platform}】{title}')
                print(f'   📝 内容: {content[:100]}...')
                print(f'   👤 作者: {author}')
                print(f'   🏷️  分类: {category} | ⚠️  严重程度: {severity}')
                print(f'   📊 优先级: {priority} | 📅 时间: {created_at[:10]}')
                print(f'   🔗 来源: {source_url}')
                print('-' * 80)
            
            # 统计分析
            print('\n📈 Comate负面反馈分析:')
            
            platforms = {}
            categories = {}
            severities = {}
            
            for feedback in comate_feedbacks:
                platform = feedback[0]
                category = feedback[4]
                severity = feedback[5]
                
                platforms[platform] = platforms.get(platform, 0) + 1
                categories[category] = categories.get(category, 0) + 1
                severities[severity] = severities.get(severity, 0) + 1
            
            print(f'  📱 平台分布: {platforms}')
            print(f'  🏷️  问题分类: {categories}')
            print(f'  ⚠️  严重程度: {severities}')
            
            # 主要问题总结
            print('\n🎯 主要问题总结:')
            high_priority = [f for f in comate_feedbacks if f[6] >= 80]
            if high_priority:
                print(f'  🚨 高优先级问题 ({len(high_priority)} 个):')
                for f in high_priority:
                    print(f'    • {f[4]}: {f[1][:50]}...')
            
            medium_priority = [f for f in comate_feedbacks if 60 <= f[6] < 80]
            if medium_priority:
                print(f'  🟡 中等优先级问题 ({len(medium_priority)} 个):')
                for f in medium_priority:
                    print(f'    • {f[4]}: {f[1][:50]}...')
            
            # 改进建议
            print('\n💡 改进建议:')
            if '内存占用' in [f[4] for f in comate_feedbacks]:
                print('  • 优化内存使用，减少资源占用')
            if '响应慢' in [f[4] for f in comate_feedbacks]:
                print('  • 提升响应速度，优化算法性能')
            if '功能缺陷' in [f[4] for f in comate_feedbacks]:
                print('  • 修复已知bug，提升稳定性')
            
        else:
            print('📭 未找到Comate相关的负面反馈')
            print('💡 这可能表明:')
            print('  1. Comate产品质量较好，用户满意度高')
            print('  2. 产品还比较新，讨论度不高')
            print('  3. 需要扩大搜索范围或关键词')
            
    except Exception as e:
        print(f'❌ 查询失败: {e}')

if __name__ == "__main__":
    view_comate_feedback()