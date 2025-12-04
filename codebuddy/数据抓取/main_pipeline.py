import schedule
import time
import os
from datetime import datetime
from typing import List, Dict
from loguru import logger
import sys

from config import Config
from database.models import DatabaseManager
from crawlers.github_crawler import GitHubCrawler
from crawlers.forum_crawler import ForumCrawler
from crawlers.discord_crawler import DiscordCrawler
from crawlers.reddit_crawler import RedditCrawler
from crawlers.twitter_crawler import TwitterCrawler
from crawlers.stackoverflow_crawler import StackOverflowCrawler
from crawlers.zhihu_crawler import ZhihuCrawler
from crawlers.weibo_crawler import WeiboCrawler
from analysis.text_analyzer import TextAnalyzer
from analysis.solution_generator import SolutionGenerator

class FeedbackPipeline:
    """负向反馈处理主管道"""
    
    def __init__(self):
        self.config = Config()
        self.db = DatabaseManager()
        self.text_analyzer = TextAnalyzer()
        self.solution_generator = SolutionGenerator()
        
        # 初始化所有爬虫
        self.crawlers = {}
        self._init_crawlers()
        
        logger.info(f"反馈处理管道初始化完成，已启用 {len(self.crawlers)} 个爬虫模块")
    
    def _init_crawlers(self):
        """初始化所有爬虫模块"""
        crawler_classes = {
            'github': GitHubCrawler,
            'forum': ForumCrawler,
            'discord': DiscordCrawler,
            'reddit': RedditCrawler,
            'twitter': TwitterCrawler,
            'stackoverflow': StackOverflowCrawler,
            'zhihu': ZhihuCrawler,
            'weibo': WeiboCrawler
        }
        
        for platform_name, crawler_class in crawler_classes.items():
            if self.config.PLATFORMS.get(platform_name, {}).get('enabled', False):
                try:
                    platform_config = self.config.PLATFORMS[platform_name].copy()
                    # 添加全局配置
                    platform_config.update({
                        'GITHUB_TOKEN': self.config.GITHUB_TOKEN,
                        'DISCORD_TOKEN': self.config.DISCORD_TOKEN,
                        'REDDIT_CLIENT_ID': os.getenv('REDDIT_CLIENT_ID', ''),
                        'REDDIT_CLIENT_SECRET': os.getenv('REDDIT_CLIENT_SECRET', ''),
                        'TWITTER_BEARER_TOKEN': os.getenv('TWITTER_BEARER_TOKEN', ''),
                        'STACKOVERFLOW_API_KEY': os.getenv('STACKOVERFLOW_API_KEY', ''),
                        'WEIBO_ACCESS_TOKEN': os.getenv('WEIBO_ACCESS_TOKEN', ''),
                        'MAX_PAGES': self.config.MAX_PAGES
                    })
                    
                    self.crawlers[platform_name] = crawler_class(platform_config)
                    logger.info(f"✓ {platform_name} 爬虫初始化成功")
                    
                except Exception as e:
                    logger.error(f"✗ {platform_name} 爬虫初始化失败: {e}")
    
    def run_crawling_cycle(self):
        """执行一次完整的抓取周期"""
        logger.info("开始执行抓取周期")
        
        all_feedback = []
        
        # 执行各平台数据抓取
        for platform_name, crawler in self.crawlers.items():
            try:
                logger.info(f"开始抓取 {platform_name} 平台数据")
                platform_data = crawler.crawl()
                
                if platform_data:
                    logger.info(f"从 {platform_name} 抓取到 {len(platform_data)} 条数据")
                    all_feedback.extend(platform_data)
                else:
                    logger.warning(f"{platform_name} 平台未抓取到数据")
                    
            except Exception as e:
                logger.error(f"抓取 {platform_name} 平台数据失败: {e}")
        
        if not all_feedback:
            logger.warning("本次抓取周期未获取到任何数据")
            return
        
        # 文本分析和分类
        logger.info(f"开始分析 {len(all_feedback)} 条反馈数据")
        analyzed_feedback = self.text_analyzer.batch_analyze(all_feedback)
        
        # 过滤负面反馈
        negative_feedback = [
            item for item in analyzed_feedback 
            if item.get('is_negative', False)
        ]
        
        logger.info(f"识别出 {len(negative_feedback)} 条负面反馈")
        
        # 存储到数据库
        stored_count = 0
        for feedback in negative_feedback:
            try:
                feedback_id = self.db.insert_feedback(feedback)
                
                # 生成解决方案
                action_plan = self.solution_generator.generate_action_plan(feedback)
                
                # 存储主要解决方案
                if action_plan['solutions']:
                    main_solution = action_plan['solutions'][0]['solution']
                    conn = self.db.get_connection()
                    cursor = conn.cursor()
                    cursor.execute('''
                        INSERT INTO solutions (feedback_id, solution_text, assignee)
                        VALUES (?, ?, ?)
                    ''', (feedback_id, main_solution, action_plan['recommended_assignee']))
                    conn.commit()
                    conn.close()
                
                stored_count += 1
                
            except Exception as e:
                logger.error(f"存储反馈数据失败: {e}")
        
        logger.info(f"成功存储 {stored_count} 条负面反馈到数据库")
        
        # 生成统计报告
        self.generate_summary_report()
    
    def generate_summary_report(self):
        """生成摘要报告"""
        try:
            stats = self.db.get_statistics(days=7)
            
            logger.info("=== 7天反馈统计报告 ===")
            
            # 平台统计
            logger.info("按平台统计:")
            for platform, count, avg_sentiment in stats['platform_stats']:
                logger.info(f"  {platform}: {count}条反馈, 平均情感分数: {avg_sentiment:.2f}")
            
            # 分类统计
            logger.info("按问题类型统计:")
            for category, count in stats['category_stats']:
                logger.info(f"  {category}: {count}条")
            
            # 获取高优先级待处理问题
            pending_feedback = self.db.get_feedback_by_status('pending')
            high_priority = [f for f in pending_feedback if f['priority'] >= 80]
            
            if high_priority:
                logger.info(f"高优先级待处理问题: {len(high_priority)}条")
                for feedback in high_priority[:5]:  # 显示前5条
                    logger.info(f"  - [{feedback['category']}] {feedback['title'][:50]}...")
            
        except Exception as e:
            logger.error(f"生成统计报告失败: {e}")
    
    def process_pending_feedback(self):
        """处理待处理的反馈"""
        logger.info("开始处理待处理反馈")
        
        try:
            pending_feedback = self.db.get_feedback_by_status('pending')
            
            for feedback in pending_feedback:
                # 重新分析和生成解决方案
                action_plan = self.solution_generator.generate_action_plan(feedback)
                
                logger.info(f"处理反馈 ID {feedback['id']}: {feedback['title'][:50]}...")
                logger.info(f"  分类: {feedback['category']}")
                logger.info(f"  严重程度: {feedback['severity']}")
                logger.info(f"  优先级: {feedback['priority']}")
                logger.info(f"  建议负责人: {action_plan['recommended_assignee']}")
                logger.info(f"  预计时间: {action_plan['estimated_timeline']}")
                
                # 显示解决方案
                for i, solution in enumerate(action_plan['solutions'][:3], 1):
                    logger.info(f"  解决方案{i}: {solution['solution']}")
                
                # 这里可以添加自动分配逻辑或通知机制
                
        except Exception as e:
            logger.error(f"处理待处理反馈失败: {e}")
    
    def start_scheduler(self):
        """启动定时任务调度器"""
        logger.info("启动定时任务调度器")
        
        # 每小时执行一次抓取
        schedule.every().hour.do(self.run_crawling_cycle)
        
        # 每天早上9点处理待处理反馈
        schedule.every().day.at("09:00").do(self.process_pending_feedback)
        
        # 每天晚上生成统计报告
        schedule.every().day.at("18:00").do(self.generate_summary_report)
        
        logger.info("定时任务已设置:")
        logger.info("  - 每小时执行数据抓取")
        logger.info("  - 每天09:00处理待处理反馈")
        logger.info("  - 每天18:00生成统计报告")
        
        try:
            while True:
                schedule.run_pending()
                time.sleep(60)  # 每分钟检查一次
        except KeyboardInterrupt:
            logger.info("收到停止信号，正在关闭...")
        except Exception as e:
            logger.error(f"调度器运行错误: {e}")
    
    def run_once(self):
        """执行一次完整的处理流程（用于测试）"""
        logger.info("执行一次性处理流程")
        self.run_crawling_cycle()
        self.process_pending_feedback()

def main():
    """主函数"""
    # 配置日志
    logger.remove()
    logger.add(
        sys.stdout,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        level="INFO"
    )
    logger.add(
        "logs/feedback_pipeline.log",
        rotation="1 day",
        retention="30 days",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
        level="INFO"
    )
    
    # 创建日志目录
    import os
    os.makedirs("logs", exist_ok=True)
    
    pipeline = FeedbackPipeline()
    
    # 检查命令行参数
    if len(sys.argv) > 1:
        if sys.argv[1] == "--once":
            # 执行一次性处理
            pipeline.run_once()
        elif sys.argv[1] == "--crawl":
            # 只执行抓取
            pipeline.run_crawling_cycle()
        elif sys.argv[1] == "--process":
            # 只处理待处理反馈
            pipeline.process_pending_feedback()
        elif sys.argv[1] == "--report":
            # 只生成报告
            pipeline.generate_summary_report()
        else:
            logger.error("未知参数，支持的参数: --once, --crawl, --process, --report")
    else:
        # 启动定时调度器
        pipeline.start_scheduler()

if __name__ == "__main__":
    main()