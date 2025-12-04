import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # 数据库配置
    DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///comate_feedback.db')
    
    # API密钥配置
    GITHUB_TOKEN = os.getenv('GITHUB_TOKEN', '')
    DISCORD_TOKEN = os.getenv('DISCORD_TOKEN', '')
    
    # 爬虫配置
    CRAWL_INTERVAL = int(os.getenv('CRAWL_INTERVAL', 3600))  # 1小时
    MAX_PAGES = int(os.getenv('MAX_PAGES', 10))
    
    # 目标平台配置
    PLATFORMS = {
        'github': {
            'repos': ['comate-ai/comate', 'comate-ai/comate-community'],
            'enabled': True
        },
        'discord': {
            'guild_ids': [],  # 需要配置具体的Discord服务器ID
            'channels': [],   # 需要监控的频道
            'enabled': False
        },
        'forum': {
            'urls': [
                'https://forum.comate.ai',
                'https://community.comate.ai'
            ],
            'enabled': True
        },
        'reddit': {
            'subreddits': ['comate', 'programming', 'webdev'],
            'enabled': False  # 需要配置API密钥后启用
        },
        'twitter': {
            'keywords': ['comate', '@comate', '#comate'],
            'enabled': False  # 需要配置Bearer Token后启用
        },
        'stackoverflow': {
            'tags': ['comate'],
            'enabled': True   # 无需API密钥即可使用
        },
        'zhihu': {
            'keywords': ['comate'],
            'enabled': True   # 基础功能无需API密钥
        },
        'weibo': {
            'keywords': ['comate'],
            'enabled': False  # 需要处理反爬虫机制
        }
    }
    
    # 分析配置
    SENTIMENT_THRESHOLD = -0.3  # 负面情感阈值
    KEYWORDS_BLACKLIST = ['spam', 'advertisement', '广告']
    
    # 分类标签
    ISSUE_CATEGORIES = [
        '功能缺陷',
        '性能问题', 
        '用户体验',
        '功能请求',
        '文档问题',
        '安装部署',
        '兼容性问题',
        '其他'
    ]
    
    SEVERITY_LEVELS = [
        '紧急',
        '高',
        '中',
        '低'
    ]