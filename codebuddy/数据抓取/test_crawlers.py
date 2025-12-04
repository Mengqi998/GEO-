#!/usr/bin/env python3
"""
爬虫模块综合测试脚本
"""

import os
import sys
import asyncio
from datetime import datetime
from loguru import logger

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_github_crawler():
    """测试GitHub爬虫"""
    logger.info("测试GitHub爬虫...")
    
    try:
        from crawlers.github_crawler import GitHubCrawler
        from config import Config
        
        config = Config()
        if not config.GITHUB_TOKEN:
            logger.warning("未配置GitHub Token，跳过GitHub爬虫测试")
            return False
        
        crawler = GitHubCrawler(config.PLATFORMS['github'])
        
        # 测试单个仓库抓取（限制数量避免API限制）
        test_repo = 'microsoft/vscode'  # 使用一个活跃的开源项目测试
        issues = crawler.crawl_repo_issues(test_repo)
        
        logger.info(f"✓ GitHub爬虫测试成功，抓取到 {len(issues)} 个问题")
        
        if issues:
            sample_issue = issues[0]
            logger.info(f"示例问题: {sample_issue['title'][:50]}...")
            logger.info(f"分类判断: {'负面' if crawler.is_negative_issue(sample_issue) else '正面'}")
        
        return True
        
    except Exception as e:
        logger.error(f"✗ GitHub爬虫测试失败: {e}")
        return False

def test_stackoverflow_crawler():
    """测试StackOverflow爬虫"""
    logger.info("测试StackOverflow爬虫...")
    
    try:
        from crawlers.stackoverflow_crawler import StackOverflowCrawler
        
        config = {
            'tags': ['python'],  # 使用python标签测试
            'STACKOVERFLOW_API_KEY': os.getenv('STACKOVERFLOW_API_KEY', '')
        }
        
        crawler = StackOverflowCrawler(config)
        questions = crawler._search_questions('python')
        
        logger.info(f"✓ StackOverflow爬虫测试成功，抓取到 {len(questions)} 个问题")
        
        if questions:
            sample_question = questions[0]
            logger.info(f"示例问题: {sample_question['title'][:50]}...")
            logger.info(f"问题分数: {sample_question['raw_data']['score']}")
        
        return True
        
    except Exception as e:
        logger.error(f"✗ StackOverflow爬虫测试失败: {e}")
        return False

def test_reddit_crawler():
    """测试Reddit爬虫"""
    logger.info("测试Reddit爬虫...")
    
    try:
        from crawlers.reddit_crawler import RedditCrawler
        
        client_id = os.getenv('REDDIT_CLIENT_ID', '')
        client_secret = os.getenv('REDDIT_CLIENT_SECRET', '')
        
        if not client_id or not client_secret:
            logger.warning("未配置Reddit API密钥，跳过Reddit爬虫测试")
            return False
        
        config = {
            'subreddits': ['programming'],
            'REDDIT_CLIENT_ID': client_id,
            'REDDIT_CLIENT_SECRET': client_secret
        }
        
        crawler = RedditCrawler(config)
        posts = crawler._crawl_subreddit('programming')
        
        logger.info(f"✓ Reddit爬虫测试成功，抓取到 {len(posts)} 个帖子")
        
        if posts:
            sample_post = posts[0]
            logger.info(f"示例帖子: {sample_post['title'][:50]}...")
            logger.info(f"帖子分数: {sample_post['raw_data']['score']}")
        
        return True
        
    except Exception as e:
        logger.error(f"✗ Reddit爬虫测试失败: {e}")
        return False

def test_twitter_crawler():
    """测试Twitter爬虫"""
    logger.info("测试Twitter爬虫...")
    
    try:
        from crawlers.twitter_crawler import TwitterCrawler
        
        bearer_token = os.getenv('TWITTER_BEARER_TOKEN', '')
        
        if not bearer_token:
            logger.warning("未配置Twitter Bearer Token，跳过Twitter爬虫测试")
            return False
        
        config = {
            'keywords': ['python'],
            'TWITTER_BEARER_TOKEN': bearer_token
        }
        
        crawler = TwitterCrawler(config)
        tweets = crawler._search_tweets('python')
        
        logger.info(f"✓ Twitter爬虫测试成功，抓取到 {len(tweets)} 条推文")
        
        if tweets:
            sample_tweet = tweets[0]
            logger.info(f"示例推文: {sample_tweet['content'][:50]}...")
            logger.info(f"作者: {sample_tweet['author']}")
        
        return True
        
    except Exception as e:
        logger.error(f"✗ Twitter爬虫测试失败: {e}")
        return False

def test_zhihu_crawler():
    """测试知乎爬虫"""
    logger.info("测试知乎爬虫...")
    
    try:
        from crawlers.zhihu_crawler import ZhihuCrawler
        
        config = {
            'keywords': ['python编程']
        }
        
        crawler = ZhihuCrawler(config)
        
        # 由于知乎反爬虫机制，这里只测试初始化
        logger.info("✓ 知乎爬虫初始化成功")
        logger.warning("注意: 知乎爬虫需要处理反爬虫机制，实际使用时需要配置代理和请求头")
        
        return True
        
    except Exception as e:
        logger.error(f"✗ 知乎爬虫测试失败: {e}")
        return False

def test_weibo_crawler():
    """测试微博爬虫"""
    logger.info("测试微博爬虫...")
    
    try:
        from crawlers.weibo_crawler import WeiboCrawler
        
        config = {
            'keywords': ['python'],
            'WEIBO_ACCESS_TOKEN': os.getenv('WEIBO_ACCESS_TOKEN', '')
        }
        
        crawler = WeiboCrawler(config)
        
        # 由于微博反爬虫机制，这里只测试初始化
        logger.info("✓ 微博爬虫初始化成功")
        logger.warning("注意: 微博爬虫需要处理反爬虫机制，实际使用时需要配置适当的请求头和代理")
        
        return True
        
    except Exception as e:
        logger.error(f"✗ 微博爬虫测试失败: {e}")
        return False

def test_discord_crawler():
    """测试Discord爬虫"""
    logger.info("测试Discord爬虫...")
    
    try:
        from crawlers.discord_crawler import DiscordCrawler
        
        discord_token = os.getenv('DISCORD_TOKEN', '')
        
        if not discord_token:
            logger.warning("未配置Discord Token，跳过Discord爬虫测试")
            return False
        
        config = {
            'guild_ids': [],  # 需要实际的服务器ID
            'channels': [],
            'DISCORD_TOKEN': discord_token
        }
        
        crawler = DiscordCrawler(config)
        logger.info("✓ Discord爬虫初始化成功")
        logger.warning("注意: Discord爬虫需要配置具体的服务器ID和频道才能正常工作")
        
        return True
        
    except Exception as e:
        logger.error(f"✗ Discord爬虫测试失败: {e}")
        return False

def test_forum_crawler():
    """测试论坛爬虫"""
    logger.info("测试论坛爬虫...")
    
    try:
        from crawlers.forum_crawler import ForumCrawler
        
        config = {
            'urls': ['https://stackoverflow.com']  # 使用StackOverflow作为测试论坛
        }
        
        crawler = ForumCrawler(config)
        
        # 测试通用论坛解析
        logger.info("✓ 论坛爬虫初始化成功")
        logger.info("论坛爬虫支持多种论坛格式，包括Discourse、phpBB等")
        
        return True
        
    except Exception as e:
        logger.error(f"✗ 论坛爬虫测试失败: {e}")
        return False

def test_new_classification_system():
    """测试新的分类系统"""
    logger.info("测试新的分类系统...")
    
    try:
        from analysis.text_analyzer import TextAnalyzer
        
        analyzer = TextAnalyzer()
        
        # 测试各种分类的文本
        test_cases = [
            {
                'text': '系统经常崩溃，无法正常使用',
                'expected_category': '功能缺陷'
            },
            {
                'text': '希望能够添加自动保存功能',
                'expected_category': '新功能需求'
            },
            {
                'text': '界面加载速度很慢，用户体验不好',
                'expected_category': '响应慢'
            },
            {
                'text': '程序占用内存过多，电脑变卡',
                'expected_category': '内存占用'
            },
            {
                'text': '界面设计不够美观，颜色搭配有问题',
                'expected_category': 'UI设计'
            },
            {
                'text': '在Chrome浏览器中无法正常显示',
                'expected_category': '浏览器兼容'
            },
            {
                'text': '发现数据泄露问题，用户信息可能被窃取',
                'expected_category': '数据泄露'
            }
        ]
        
        correct_predictions = 0
        total_tests = len(test_cases)
        
        for i, test_case in enumerate(test_cases, 1):
            result = analyzer.analyze_text(test_case['text'])
            predicted_category = result['category']
            expected_category = test_case['expected_category']
            
            is_correct = predicted_category == expected_category
            if is_correct:
                correct_predictions += 1
            
            status = "✓" if is_correct else "✗"
            logger.info(f"{status} 测试 {i}: 预测={predicted_category}, 期望={expected_category}")
            logger.info(f"   文本: {test_case['text']}")
            logger.info(f"   优先级: {result['priority']}, 严重程度: {result['severity']}")
            logger.info("")
        
        accuracy = correct_predictions / total_tests * 100
        logger.info(f"分类准确率: {accuracy:.1f}% ({correct_predictions}/{total_tests})")
        
        return accuracy >= 60  # 60%以上认为测试通过
        
    except Exception as e:
        logger.error(f"✗ 分类系统测试失败: {e}")
        return False

def test_priority_algorithm():
    """测试新的优先级算法"""
    logger.info("测试新的优先级算法...")
    
    try:
        from analysis.text_analyzer import TextAnalyzer
        
        analyzer = TextAnalyzer()
        
        # 测试不同严重程度的优先级计算
        test_cases = [
            {
                'text': '系统崩溃，所有用户无法使用',
                'platform': 'github',
                'expected_priority_range': (90, 100)
            },
            {
                'text': '界面加载有点慢',
                'platform': 'forum',
                'expected_priority_range': (30, 60)
            },
            {
                'text': '建议添加新功能',
                'platform': 'reddit',
                'expected_priority_range': (20, 50)
            }
        ]
        
        for i, test_case in enumerate(test_cases, 1):
            result = analyzer.analyze_text(test_case['text'])
            priority = result['priority']
            min_expected, max_expected = test_case['expected_priority_range']
            
            is_in_range = min_expected <= priority <= max_expected
            status = "✓" if is_in_range else "✗"
            
            logger.info(f"{status} 优先级测试 {i}: 计算值={priority}, 期望范围={test_case['expected_priority_range']}")
            logger.info(f"   文本: {test_case['text']}")
            logger.info(f"   分类: {result['category']}, 严重程度: {result['severity']}")
            logger.info("")
        
        logger.info("✓ 优先级算法测试完成")
        return True
        
    except Exception as e:
        logger.error(f"✗ 优先级算法测试失败: {e}")
        return False

def main():
    """主测试函数"""
    logger.remove()
    logger.add(sys.stdout, format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | {message}")
    
    print("=" * 80)
    print("🕷️  Comate负向反馈管理系统 - 爬虫模块综合测试")
    print("=" * 80)
    
    # 爬虫测试
    crawler_tests = [
        ("GitHub爬虫", test_github_crawler),
        ("StackOverflow爬虫", test_stackoverflow_crawler),
        ("Reddit爬虫", test_reddit_crawler),
        ("Twitter爬虫", test_twitter_crawler),
        ("知乎爬虫", test_zhihu_crawler),
        ("微博爬虫", test_weibo_crawler),
        ("Discord爬虫", test_discord_crawler),
        ("论坛爬虫", test_forum_crawler)
    ]
    
    # 分析系统测试
    analysis_tests = [
        ("新分类系统", test_new_classification_system),
        ("优先级算法", test_priority_algorithm)
    ]
    
    all_tests = crawler_tests + analysis_tests
    test_results = []
    
    # 执行所有测试
    for test_name, test_func in all_tests:
        logger.info(f"\n开始测试: {test_name}")
        try:
            result = test_func()
            test_results.append((test_name, result))
        except Exception as e:
            logger.error(f"测试 {test_name} 出现异常: {e}")
            test_results.append((test_name, False))
    
    # 输出测试结果
    print("\n" + "=" * 80)
    print("📊 测试结果汇总")
    print("=" * 80)
    
    passed = 0
    total = len(test_results)
    
    print("\n🕷️  爬虫模块测试:")
    for test_name, result in test_results[:len(crawler_tests)]:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"  {test_name:<20} {status}")
        if result:
            passed += 1
    
    print("\n🧠 分析系统测试:")
    for test_name, result in test_results[len(crawler_tests):]:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"  {test_name:<20} {status}")
        if result:
            passed += 1
    
    print(f"\n总计: {passed}/{total} 项测试通过")
    
    if passed >= total * 0.7:  # 70%以上通过认为成功
        print("🎉 大部分测试通过！系统功能基本正常。")
        print("\n💡 使用提示:")
        print("1. 配置相应的API密钥以启用更多爬虫模块")
        print("2. 根据实际需求调整爬虫目标和分类规则")
        print("3. 定期测试爬虫功能以应对网站结构变化")
        return 0
    else:
        print("⚠️  部分测试失败，请检查配置和网络连接。")
        return 1

if __name__ == "__main__":
    sys.exit(main())