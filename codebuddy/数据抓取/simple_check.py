#!/usr/bin/env python3
"""
简化的系统配置检查脚本
"""

import os
import sys

def check_files():
    """检查必要文件是否存在"""
    required_files = [
        'config.py',
        'database/models.py',
        'analysis/text_analyzer.py',
        'analysis/solution_generator.py',
        'main_pipeline.py',
        'api/app.py',
        'templates/dashboard.html',
        'requirements.txt'
    ]
    
    print("📁 检查必要文件:")
    missing_files = []
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"  ✓ {file_path}")
        else:
            print(f"  ✗ {file_path} (缺失)")
            missing_files.append(file_path)
    
    return len(missing_files) == 0

def check_crawlers():
    """检查爬虫文件"""
    crawler_files = [
        'crawlers/base_crawler.py',
        'crawlers/github_crawler.py',
        'crawlers/forum_crawler.py',
        'crawlers/discord_crawler.py',
        'crawlers/reddit_crawler.py',
        'crawlers/twitter_crawler.py',
        'crawlers/stackoverflow_crawler.py',
        'crawlers/zhihu_crawler.py',
        'crawlers/weibo_crawler.py'
    ]
    
    print("\n🕷️  检查爬虫模块:")
    for file_path in crawler_files:
        if os.path.exists(file_path):
            print(f"  ✓ {file_path}")
        else:
            print(f"  ✗ {file_path} (缺失)")
    
    return True

def check_env_config():
    """检查环境配置"""
    print("\n⚙️  检查环境配置:")
    
    if os.path.exists('.env'):
        print("  ✓ .env 文件存在")
        
        # 读取配置
        with open('.env', 'r') as f:
            content = f.read()
            
        api_keys = [
            'GITHUB_TOKEN',
            'DISCORD_TOKEN', 
            'REDDIT_CLIENT_ID',
            'TWITTER_BEARER_TOKEN'
        ]
        
        configured_count = 0
        for key in api_keys:
            if key in content and f'{key}=your_' not in content:
                print(f"  ✓ {key} 已配置")
                configured_count += 1
            else:
                print(f"  ⚠ {key} 未配置")
        
        if configured_count == 0:
            print("  💡 建议: 至少配置一个API密钥以启用爬虫功能")
        
    else:
        print("  ✗ .env 文件不存在")
        print("  💡 建议: 复制 .env.example 为 .env 并配置API密钥")
        return False
    
    return True

def main():
    print("=" * 60)
    print("🔍 Comate负向反馈管理系统 - 快速配置检查")
    print("=" * 60)
    
    # 检查Python版本
    version = sys.version_info
    print(f"🐍 Python版本: {version.major}.{version.minor}.{version.micro}")
    if version.major == 3 and version.minor >= 8:
        print("  ✓ Python版本符合要求")
    else:
        print("  ✗ Python版本过低，需要3.8+")
        return 1
    
    # 检查文件
    files_ok = check_files()
    
    # 检查爬虫
    check_crawlers()
    
    # 检查环境配置
    env_ok = check_env_config()
    
    print("\n" + "=" * 60)
    print("📊 检查结果:")
    
    if files_ok:
        print("✅ 核心文件完整")
    else:
        print("❌ 部分核心文件缺失")
    
    if env_ok:
        print("✅ 环境配置正常")
    else:
        print("❌ 环境配置需要完善")
    
    print("\n🚀 下一步操作:")
    print("1. 等待依赖包安装完成")
    print("2. 配置 .env 文件中的API密钥")
    print("3. 运行 python3 test_system.py 进行完整测试")
    print("4. 运行 python3 start.py 启动系统")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())