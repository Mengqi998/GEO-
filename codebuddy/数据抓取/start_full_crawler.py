#!/usr/bin/env python3
"""
完整爬虫系统启动脚本
"""

import os
import sys
import time
import threading
from datetime import datetime

def check_dependencies():
    """检查依赖包"""
    required_packages = ['jieba', 'snownlp', 'loguru', 'requests', 'beautifulsoup4']
    missing = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            missing.append(package)
    
    return missing

def init_system():
    """初始化系统"""
    print("🔧 初始化系统...")
    
    try:
        from database.models import DatabaseManager
        db = DatabaseManager()
        print("  ✓ 数据库初始化完成")
        
        from analysis.text_analyzer import TextAnalyzer
        analyzer = TextAnalyzer()
        print("  ✓ 文本分析器初始化完成")
        
        from analysis.solution_generator import SolutionGenerator
        generator = SolutionGenerator()
        print("  ✓ 解决方案生成器初始化完成")
        
        return True
    except Exception as e:
        print(f"  ❌ 系统初始化失败: {e}")
        return False

def test_crawlers():
    """测试爬虫功能"""
    print("🕷️  测试爬虫功能...")
    
    try:
        # 测试GitHub爬虫（不需要API密钥的基础功能）
        from crawlers.github_crawler import GitHubCrawler
        github_config = {'repos': ['microsoft/vscode'], 'enabled': True}
        github_crawler = GitHubCrawler(github_config)
        print("  ✓ GitHub爬虫初始化成功")
        
        # 测试论坛爬虫
        from crawlers.forum_crawler import ForumCrawler
        forum_config = {'urls': ['https://stackoverflow.com'], 'enabled': True}
        forum_crawler = ForumCrawler(forum_config)
        print("  ✓ 论坛爬虫初始化成功")
        
        # 测试StackOverflow爬虫
        from crawlers.stackoverflow_crawler import StackOverflowCrawler
        so_config = {'tags': ['python'], 'enabled': True}
        so_crawler = StackOverflowCrawler(so_config)
        print("  ✓ StackOverflow爬虫初始化成功")
        
        return True
    except Exception as e:
        print(f"  ❌ 爬虫测试失败: {e}")
        return False

def run_single_crawl():
    """运行单次爬取测试"""
    print("🚀 开始单次爬取测试...")
    
    try:
        from main_pipeline import FeedbackPipeline
        from config import Config
        
        config = Config()
        pipeline = FeedbackPipeline(config)
        
        print("  📡 开始数据抓取...")
        
        # 运行单次抓取
        results = pipeline.run_single_crawl()
        
        if results:
            print(f"  ✅ 抓取完成！共获取 {len(results)} 条新反馈")
            
            # 显示抓取结果摘要
            platforms = {}
            categories = {}
            high_priority = 0
            
            for result in results:
                platform = result.get('platform', '未知')
                category = result.get('category', '未分类')
                priority = result.get('priority', 0)
                
                platforms[platform] = platforms.get(platform, 0) + 1
                categories[category] = categories.get(category, 0) + 1
                
                if priority >= 80:
                    high_priority += 1
            
            print("  📊 抓取摘要:")
            print(f"    平台分布: {dict(platforms)}")
            print(f"    分类分布: {dict(categories)}")
            print(f"    高优先级: {high_priority} 条")
            
        else:
            print("  ⚠️  本次抓取未获取到新数据")
            
        return True
        
    except Exception as e:
        print(f"  ❌ 爬取失败: {e}")
        return False

def start_continuous_crawling():
    """启动持续爬取"""
    print("🔄 启动持续爬取模式...")
    
    try:
        from main_pipeline import FeedbackPipeline
        from config import Config
        import schedule
        
        config = Config()
        pipeline = FeedbackPipeline(config)
        
        def crawl_job():
            print(f"\n⏰ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - 开始定时爬取")
            try:
                results = pipeline.run_single_crawl()
                if results:
                    print(f"✅ 定时爬取完成，获取 {len(results)} 条新反馈")
                else:
                    print("ℹ️  定时爬取完成，无新数据")
            except Exception as e:
                print(f"❌ 定时爬取失败: {e}")
        
        # 设置定时任务（每30分钟执行一次）
        schedule.every(30).minutes.do(crawl_job)
        
        print("  ✓ 定时任务已设置（每30分钟执行一次）")
        print("  💡 按 Ctrl+C 停止持续爬取")
        
        # 立即执行一次
        crawl_job()
        
        # 持续运行
        while True:
            schedule.run_pending()
            time.sleep(60)  # 每分钟检查一次
            
    except KeyboardInterrupt:
        print("\n⏹️  持续爬取已停止")
    except Exception as e:
        print(f"❌ 持续爬取启动失败: {e}")

def start_web_interface():
    """启动Web界面"""
    print("🌐 启动Web界面...")
    
    try:
        from api.app import app
        
        def run_flask():
            app.run(host='0.0.0.0', port=5000, debug=False)
        
        # 在后台线程中运行Flask
        web_thread = threading.Thread(target=run_flask, daemon=True)
        web_thread.start()
        
        print("  ✅ Web界面启动成功: http://localhost:5000")
        return True
        
    except Exception as e:
        print(f"  ❌ Web界面启动失败: {e}")
        return False

def main():
    print("=" * 80)
    print("🚀 Comate负向反馈管理系统 - 完整爬虫启动")
    print("=" * 80)
    
    # 检查依赖
    missing_deps = check_dependencies()
    if missing_deps:
        print(f"❌ 缺少依赖包: {', '.join(missing_deps)}")
        print("💡 请运行: pip3 install " + " ".join(missing_deps))
        return 1
    
    print("✅ 所有依赖包已安装")
    
    # 初始化系统
    if not init_system():
        return 1
    
    # 测试爬虫
    if not test_crawlers():
        return 1
    
    print("\n📋 请选择运行模式:")
    print("1. 单次爬取测试")
    print("2. 启动持续爬取")
    print("3. 启动Web界面 + 持续爬取")
    print("4. 仅启动Web界面")
    print("0. 退出")
    
    try:
        choice = input("\n请选择 (0-4): ").strip()
        
        if choice == '0':
            print("👋 再见！")
            return 0
        elif choice == '1':
            run_single_crawl()
        elif choice == '2':
            start_continuous_crawling()
        elif choice == '3':
            if start_web_interface():
                time.sleep(2)  # 等待Web服务启动
                start_continuous_crawling()
        elif choice == '4':
            if start_web_interface():
                print("🌐 Web界面正在运行...")
                print("💡 按 Ctrl+C 停止服务")
                try:
                    while True:
                        time.sleep(1)
                except KeyboardInterrupt:
                    print("\n⏹️  Web服务已停止")
        else:
            print("❌ 无效选择")
            return 1
            
    except KeyboardInterrupt:
        print("\n👋 程序已退出")
    except Exception as e:
        print(f"❌ 运行失败: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())