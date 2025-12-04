#!/usr/bin/env python3
"""
Comate负向反馈管理系统启动脚本
"""

import os
import sys
import subprocess
import threading
import time
from loguru import logger

def check_dependencies():
    """检查依赖是否安装"""
    try:
        import requests
        import beautifulsoup4
        import pandas
        import flask
        import jieba
        import snownlp
        import sklearn
        logger.info("✓ 所有依赖已安装")
        return True
    except ImportError as e:
        logger.error(f"✗ 缺少依赖: {e}")
        logger.info("请运行: pip install -r requirements.txt")
        return False

def setup_environment():
    """设置环境"""
    # 创建必要的目录
    directories = ['logs', 'data', 'static', 'templates']
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        logger.info(f"✓ 创建目录: {directory}")
    
    # 检查环境变量文件
    if not os.path.exists('.env'):
        if os.path.exists('.env.example'):
            logger.warning("未找到.env文件，请复制.env.example并配置相关参数")
            logger.info("cp .env.example .env")
        else:
            logger.error("未找到环境配置文件")
    
    return True

def init_database():
    """初始化数据库"""
    try:
        from database.models import DatabaseManager
        db = DatabaseManager()
        logger.info("✓ 数据库初始化完成")
        return True
    except Exception as e:
        logger.error(f"✗ 数据库初始化失败: {e}")
        return False

def start_web_server():
    """启动Web服务器"""
    try:
        logger.info("启动Web服务器...")
        from api.app import app
        app.run(host='0.0.0.0', port=5000, debug=False, use_reloader=False)
    except Exception as e:
        logger.error(f"Web服务器启动失败: {e}")

def start_pipeline():
    """启动数据处理管道"""
    try:
        logger.info("启动数据处理管道...")
        from main_pipeline import FeedbackPipeline
        pipeline = FeedbackPipeline()
        pipeline.start_scheduler()
    except Exception as e:
        logger.error(f"数据处理管道启动失败: {e}")

def main():
    """主函数"""
    print("=" * 60)
    print("🚀 Comate负向反馈管理系统")
    print("=" * 60)
    
    # 检查依赖
    if not check_dependencies():
        sys.exit(1)
    
    # 设置环境
    if not setup_environment():
        sys.exit(1)
    
    # 初始化数据库
    if not init_database():
        sys.exit(1)
    
    # 检查启动模式
    if len(sys.argv) > 1:
        mode = sys.argv[1]
        
        if mode == "--web-only":
            logger.info("仅启动Web服务器模式")
            start_web_server()
        
        elif mode == "--pipeline-only":
            logger.info("仅启动数据管道模式")
            start_pipeline()
        
        elif mode == "--test":
            logger.info("测试模式 - 执行一次数据抓取")
            from main_pipeline import FeedbackPipeline
            pipeline = FeedbackPipeline()
            pipeline.run_once()
        
        else:
            logger.error(f"未知参数: {mode}")
            print("支持的参数:")
            print("  --web-only     仅启动Web服务器")
            print("  --pipeline-only 仅启动数据处理管道")
            print("  --test         测试模式")
            sys.exit(1)
    
    else:
        # 默认模式：同时启动Web服务器和数据管道
        logger.info("启动完整系统...")
        
        # 在单独线程中启动Web服务器
        web_thread = threading.Thread(target=start_web_server, daemon=True)
        web_thread.start()
        
        # 等待Web服务器启动
        time.sleep(3)
        
        logger.info("🌐 Web界面: http://localhost:5000")
        logger.info("📊 系统监控面板已启动")
        
        # 启动数据处理管道（主线程）
        start_pipeline()

if __name__ == "__main__":
    main()