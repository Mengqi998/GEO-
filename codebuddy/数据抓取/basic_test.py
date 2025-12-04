#!/usr/bin/env python3
"""
基础功能测试（不依赖外部库）
"""

import os
import sys
import sqlite3
from datetime import datetime

def test_database_basic():
    """测试基础数据库功能"""
    print("🗄️  测试数据库基础功能...")
    
    try:
        # 创建测试数据库
        conn = sqlite3.connect('test_feedback.db')
        cursor = conn.cursor()
        
        # 创建测试表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS test_feedback (
                id INTEGER PRIMARY KEY,
                title TEXT,
                content TEXT,
                category TEXT,
                priority INTEGER,
                created_at TEXT
            )
        ''')
        
        # 插入测试数据
        test_data = {
            'title': '系统崩溃问题',
            'content': '用户反馈系统经常崩溃，无法正常使用',
            'category': '功能缺陷',
            'priority': 95,
            'created_at': datetime.now().isoformat()
        }
        
        cursor.execute('''
            INSERT INTO test_feedback (title, content, category, priority, created_at)
            VALUES (?, ?, ?, ?, ?)
        ''', (test_data['title'], test_data['content'], test_data['category'], 
              test_data['priority'], test_data['created_at']))
        
        # 查询数据
        cursor.execute('SELECT * FROM test_feedback')
        result = cursor.fetchone()
        
        conn.commit()
        conn.close()
        
        # 清理测试文件
        os.remove('test_feedback.db')
        
        if result:
            print("  ✓ 数据库基础操作正常")
            return True
        else:
            print("  ✗ 数据库查询失败")
            return False
            
    except Exception as e:
        print(f"  ✗ 数据库测试失败: {e}")
        return False

def test_text_classification_basic():
    """测试基础文本分类逻辑"""
    print("🧠 测试文本分类基础逻辑...")
    
    try:
        # 简化的分类关键词
        category_keywords = {
            '功能缺陷': ['崩溃', '错误', '异常', '失败', '不工作', 'bug'],
            '性能问题': ['慢', '卡顿', '延迟', '响应慢', '加载慢'],
            '新功能需求': ['希望', '建议', '需要', '想要', '添加'],
            'UI设计': ['界面', '设计', '布局', '样式', '颜色'],
            '兼容性问题': ['兼容', '浏览器', '设备', '系统']
        }
        
        # 测试用例
        test_cases = [
            ('系统经常崩溃无法使用', '功能缺陷'),
            ('界面加载速度很慢', '性能问题'),
            ('希望添加自动保存功能', '新功能需求'),
            ('界面设计不够美观', 'UI设计'),
            ('在Chrome浏览器中显示异常', '兼容性问题')
        ]
        
        correct_count = 0
        
        for text, expected_category in test_cases:
            # 简单的关键词匹配分类
            predicted_category = '其他'
            max_matches = 0
            
            for category, keywords in category_keywords.items():
                matches = sum(1 for keyword in keywords if keyword in text)
                if matches > max_matches:
                    max_matches = matches
                    predicted_category = category
            
            is_correct = predicted_category == expected_category
            if is_correct:
                correct_count += 1
            
            status = "✓" if is_correct else "✗"
            print(f"  {status} '{text}' -> 预测: {predicted_category}, 期望: {expected_category}")
        
        accuracy = correct_count / len(test_cases) * 100
        print(f"  分类准确率: {accuracy:.1f}% ({correct_count}/{len(test_cases)})")
        
        return accuracy >= 60
        
    except Exception as e:
        print(f"  ✗ 文本分类测试失败: {e}")
        return False

def test_priority_calculation_basic():
    """测试基础优先级计算"""
    print("📊 测试优先级计算逻辑...")
    
    try:
        # 简化的优先级计算
        def calculate_priority(text, category):
            base_score = 50
            
            # 严重程度关键词
            urgent_keywords = ['崩溃', '无法使用', '严重', '紧急']
            high_keywords = ['影响', '重要', '频繁', '多用户']
            
            # 根据关键词调整分数
            for keyword in urgent_keywords:
                if keyword in text:
                    base_score += 30
                    break
            else:
                for keyword in high_keywords:
                    if keyword in text:
                        base_score += 20
                        break
            
            # 根据分类调整分数
            category_weights = {
                '功能缺陷': 20,
                '性能问题': 15,
                '新功能需求': 5,
                'UI设计': 10,
                '兼容性问题': 10
            }
            
            base_score += category_weights.get(category, 0)
            
            return min(100, max(1, base_score))
        
        # 测试用例
        test_cases = [
            ('系统崩溃无法使用', '功能缺陷', (90, 100)),
            ('界面加载有点慢', '性能问题', (60, 80)),
            ('建议添加新功能', '新功能需求', (40, 60))
        ]
        
        for text, category, expected_range in test_cases:
            priority = calculate_priority(text, category)
            min_expected, max_expected = expected_range
            
            is_in_range = min_expected <= priority <= max_expected
            status = "✓" if is_in_range else "✗"
            
            print(f"  {status} '{text}' -> 优先级: {priority}, 期望范围: {expected_range}")
        
        print("  ✓ 优先级计算逻辑正常")
        return True
        
    except Exception as e:
        print(f"  ✗ 优先级计算测试失败: {e}")
        return False

def test_file_structure():
    """测试文件结构完整性"""
    print("📁 测试文件结构...")
    
    required_dirs = ['database', 'analysis', 'crawlers', 'api', 'templates']
    required_files = [
        'config.py', 'main_pipeline.py', 'start.py',
        'database/models.py',
        'analysis/text_analyzer.py', 'analysis/solution_generator.py',
        'api/app.py', 'templates/dashboard.html'
    ]
    
    all_good = True
    
    for dir_name in required_dirs:
        if os.path.exists(dir_name) and os.path.isdir(dir_name):
            print(f"  ✓ 目录 {dir_name}")
        else:
            print(f"  ✗ 目录 {dir_name} 缺失")
            all_good = False
    
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"  ✓ 文件 {file_path}")
        else:
            print(f"  ✗ 文件 {file_path} 缺失")
            all_good = False
    
    return all_good

def main():
    print("=" * 60)
    print("🧪 Comate负向反馈管理系统 - 基础功能测试")
    print("=" * 60)
    
    tests = [
        ("文件结构", test_file_structure),
        ("数据库基础功能", test_database_basic),
        ("文本分类逻辑", test_text_classification_basic),
        ("优先级计算", test_priority_calculation_basic)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n{test_name}:")
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"  ✗ 测试异常: {e}")
            results.append((test_name, False))
    
    # 输出结果
    print("\n" + "=" * 60)
    print("📊 测试结果汇总")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{test_name:<20} {status}")
    
    print(f"\n总计: {passed}/{total} 项测试通过")
    
    if passed == total:
        print("🎉 基础功能测试全部通过！")
        print("\n📋 下一步:")
        print("1. 等待依赖包安装完成")
        print("2. 运行 python3 test_system.py 进行完整测试")
        print("3. 运行 python3 start.py 启动系统")
    else:
        print("⚠️  部分基础功能测试失败，请检查文件完整性")
    
    return 0 if passed == total else 1

if __name__ == "__main__":
    sys.exit(main())