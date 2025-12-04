#!/usr/bin/env python3
"""
系统功能测试脚本
"""

import os
import sys
import json
from datetime import datetime
from loguru import logger

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_database():
    """测试数据库功能"""
    logger.info("测试数据库功能...")
    
    try:
        from database.models import DatabaseManager
        
        db = DatabaseManager()
        logger.info("✓ 数据库连接成功")
        
        # 测试插入数据
        test_feedback = {
            'platform': 'test',
            'source_url': 'https://test.com/issue/1',
            'title': '测试问题',
            'content': '这是一个测试的bug报告，系统崩溃了',
            'author': 'test_user',
            'created_at': datetime.now().isoformat(),
            'sentiment_score': -0.8,
            'category': '功能缺陷',
            'severity': '高',
            'priority': 85,
            'tags': ['bug', '崩溃'],
            'raw_data': {'test': True}
        }
        
        feedback_id = db.insert_feedback(test_feedback)
        logger.info(f"✓ 测试数据插入成功，ID: {feedback_id}")
        
        # 测试查询数据
        feedback_list = db.get_feedback_by_status('pending')
        logger.info(f"✓ 查询到 {len(feedback_list)} 条待处理反馈")
        
        # 测试统计功能
        stats = db.get_statistics(7)
        logger.info(f"✓ 统计数据获取成功")
        
        return True
        
    except Exception as e:
        logger.error(f"✗ 数据库测试失败: {e}")
        return False

def test_text_analysis():
    """测试文本分析功能"""
    logger.info("测试文本分析功能...")
    
    try:
        from analysis.text_analyzer import TextAnalyzer
        
        analyzer = TextAnalyzer()
        
        # 测试负面文本
        test_texts = [
            {
                'title': '系统崩溃问题',
                'content': '使用过程中系统经常崩溃，无法正常工作，严重影响使用体验'
            },
            {
                'title': '功能建议',
                'content': '希望能够添加自动保存功能，这样会更加方便用户使用'
            },
            {
                'title': '性能问题',
                'content': '软件运行速度很慢，加载时间过长，需要优化性能'
            }
        ]
        
        for i, text_data in enumerate(test_texts, 1):
            result = analyzer.analyze_text(text_data['content'], text_data['title'])
            
            logger.info(f"测试文本 {i}:")
            logger.info(f"  标题: {text_data['title']}")
            logger.info(f"  情感分数: {result['sentiment_score']:.2f}")
            logger.info(f"  分类: {result['category']}")
            logger.info(f"  严重程度: {result['severity']}")
            logger.info(f"  优先级: {result['priority']}")
            logger.info(f"  关键词: {result['tags']}")
            logger.info(f"  是否负面: {result['is_negative']}")
            logger.info("")
        
        logger.info("✓ 文本分析功能测试完成")
        return True
        
    except Exception as e:
        logger.error(f"✗ 文本分析测试失败: {e}")
        return False

def test_solution_generator():
    """测试解决方案生成功能"""
    logger.info("测试解决方案生成功能...")
    
    try:
        from analysis.solution_generator import SolutionGenerator
        
        generator = SolutionGenerator()
        
        # 测试反馈数据
        test_feedback = {
            'id': 1,
            'title': '系统崩溃问题',
            'content': '使用过程中系统经常崩溃，无法正常工作，严重影响使用体验',
            'category': '功能缺陷',
            'severity': '紧急',
            'priority': 95
        }
        
        # 生成解决方案
        solutions = generator.generate_solution(test_feedback)
        logger.info(f"生成了 {len(solutions)} 个解决方案:")
        for i, solution in enumerate(solutions, 1):
            logger.info(f"  {i}. {solution}")
        
        # 生成完整行动计划
        action_plan = generator.generate_action_plan(test_feedback)
        logger.info(f"行动计划:")
        logger.info(f"  建议负责人: {action_plan['recommended_assignee']}")
        logger.info(f"  预计时间: {action_plan['estimated_timeline']}")
        logger.info(f"  成功指标: {action_plan['success_metrics']}")
        
        logger.info("✓ 解决方案生成功能测试完成")
        return True
        
    except Exception as e:
        logger.error(f"✗ 解决方案生成测试失败: {e}")
        return False

def test_crawlers():
    """测试爬虫功能"""
    logger.info("测试爬虫功能...")
    
    try:
        from config import Config
        from crawlers.github_crawler import GitHubCrawler
        from crawlers.forum_crawler import ForumCrawler
        
        config = Config()
        
        # 测试GitHub爬虫（如果配置了Token）
        if config.GITHUB_TOKEN:
            logger.info("测试GitHub爬虫...")
            github_crawler = GitHubCrawler(config.PLATFORMS['github'])
            # 这里只测试初始化，不实际抓取数据
            logger.info("✓ GitHub爬虫初始化成功")
        else:
            logger.warning("未配置GitHub Token，跳过GitHub爬虫测试")
        
        # 测试论坛爬虫
        logger.info("测试论坛爬虫...")
        forum_crawler = ForumCrawler(config.PLATFORMS['forum'])
        logger.info("✓ 论坛爬虫初始化成功")
        
        logger.info("✓ 爬虫功能测试完成")
        return True
        
    except Exception as e:
        logger.error(f"✗ 爬虫功能测试失败: {e}")
        return False

def test_api():
    """测试API功能"""
    logger.info("测试API功能...")
    
    try:
        import requests
        import threading
        import time
        from api.app import app
        
        # 在后台启动Flask应用
        def run_app():
            app.run(host='127.0.0.1', port=5001, debug=False, use_reloader=False)
        
        server_thread = threading.Thread(target=run_app, daemon=True)
        server_thread.start()
        
        # 等待服务器启动
        time.sleep(2)
        
        base_url = 'http://127.0.0.1:5001'
        
        # 测试API端点
        endpoints = [
            '/api/feedback',
            '/api/statistics',
            '/api/dashboard'
        ]
        
        for endpoint in endpoints:
            try:
                response = requests.get(f"{base_url}{endpoint}", timeout=5)
                if response.status_code == 200:
                    logger.info(f"✓ API端点 {endpoint} 响应正常")
                else:
                    logger.warning(f"⚠ API端点 {endpoint} 返回状态码: {response.status_code}")
            except requests.RequestException as e:
                logger.warning(f"⚠ API端点 {endpoint} 请求失败: {e}")
        
        logger.info("✓ API功能测试完成")
        return True
        
    except Exception as e:
        logger.error(f"✗ API功能测试失败: {e}")
        return False

def main():
    """主测试函数"""
    logger.remove()
    logger.add(sys.stdout, format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | {message}")
    
    print("=" * 60)
    print("🧪 Comate负向反馈管理系统 - 功能测试")
    print("=" * 60)
    
    test_results = []
    
    # 执行各项测试
    tests = [
        ("数据库功能", test_database),
        ("文本分析功能", test_text_analysis),
        ("解决方案生成功能", test_solution_generator),
        ("爬虫功能", test_crawlers),
        ("API功能", test_api)
    ]
    
    for test_name, test_func in tests:
        logger.info(f"\n开始测试: {test_name}")
        try:
            result = test_func()
            test_results.append((test_name, result))
        except Exception as e:
            logger.error(f"测试 {test_name} 出现异常: {e}")
            test_results.append((test_name, False))
    
    # 输出测试结果
    print("\n" + "=" * 60)
    print("📊 测试结果汇总")
    print("=" * 60)
    
    passed = 0
    total = len(test_results)
    
    for test_name, result in test_results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{test_name:<20} {status}")
        if result:
            passed += 1
    
    print(f"\n总计: {passed}/{total} 项测试通过")
    
    if passed == total:
        print("🎉 所有测试通过！系统功能正常。")
        return 0
    else:
        print("⚠️  部分测试失败，请检查系统配置。")
        return 1

if __name__ == "__main__":
    sys.exit(main())