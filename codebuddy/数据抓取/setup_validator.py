#!/usr/bin/env python3
"""
系统配置验证脚本
验证所有组件是否正确配置并提供配置建议
"""

import os
import sys
import importlib
from typing import Dict, List, Tuple
from loguru import logger

def check_python_version() -> Tuple[bool, str]:
    """检查Python版本"""
    version = sys.version_info
    if version.major == 3 and version.minor >= 8:
        return True, f"✓ Python版本: {version.major}.{version.minor}.{version.micro}"
    else:
        return False, f"✗ Python版本过低: {version.major}.{version.minor}.{version.micro}，需要3.8+"

def check_dependencies() -> Tuple[bool, List[str]]:
    """检查依赖包安装情况"""
    required_packages = [
        'requests', 'beautifulsoup4', 'pandas', 'numpy', 'jieba',
        'scikit-learn', 'snownlp', 'flask', 'flask_cors', 'schedule',
        'loguru', 'python-dotenv'
    ]
    
    optional_packages = [
        'discord', 'praw', 'tweepy', 'aiohttp', 'lxml', 'fake_useragent'
    ]
    
    results = []
    missing_required = []
    missing_optional = []
    
    for package in required_packages:
        try:
            importlib.import_module(package.replace('-', '_'))
            results.append(f"✓ {package}")
        except ImportError:
            results.append(f"✗ {package} (必需)")
            missing_required.append(package)
    
    for package in optional_packages:
        try:
            importlib.import_module(package.replace('-', '_'))
            results.append(f"✓ {package}")
        except ImportError:
            results.append(f"⚠ {package} (可选)")
            missing_optional.append(package)
    
    success = len(missing_required) == 0
    return success, results

def check_environment_config() -> Tuple[bool, List[str]]:
    """检查环境配置"""
    results = []
    
    # 检查.env文件
    if os.path.exists('.env'):
        results.append("✓ .env配置文件存在")
        
        # 检查各种API配置
        api_configs = {
            'GITHUB_TOKEN': '可选，用于GitHub Issues抓取',
            'DISCORD_TOKEN': '可选，用于Discord消息监控',
            'REDDIT_CLIENT_ID': '可选，用于Reddit内容抓取',
            'REDDIT_CLIENT_SECRET': '可选，用于Reddit内容抓取',
            'TWITTER_BEARER_TOKEN': '可选，用于Twitter内容监控',
            'STACKOVERFLOW_API_KEY': '可选，提高StackOverflow请求限制',
            'WEIBO_ACCESS_TOKEN': '可选，用于微博内容抓取'
        }
        
        configured_apis = 0
        for key, description in api_configs.items():
            value = os.getenv(key, '')
            if value and value != f'your_{key.lower()}_here':
                results.append(f"✓ {key}: 已配置")
                configured_apis += 1
            else:
                results.append(f"⚠ {key}: 未配置 - {description}")
        
        if configured_apis == 0:
            results.append("⚠ 建议至少配置一个API密钥以启用相应的爬虫功能")
        
    else:
        results.append("✗ .env配置文件不存在，请复制.env.example并配置")
        return False, results
    
    return True, results

def check_database_setup() -> Tuple[bool, str]:
    """检查数据库设置"""
    try:
        from database.models import DatabaseManager
        db = DatabaseManager()
        return True, "✓ 数据库初始化成功"
    except Exception as e:
        return False, f"✗ 数据库初始化失败: {e}"

def check_crawlers_config() -> Tuple[bool, List[str]]:
    """检查爬虫配置"""
    results = []
    
    try:
        from config import Config
        config = Config()
        
        enabled_crawlers = []
        disabled_crawlers = []
        
        for platform, settings in config.PLATFORMS.items():
            if settings.get('enabled', False):
                enabled_crawlers.append(platform)
                results.append(f"✓ {platform}爬虫: 已启用")
            else:
                disabled_crawlers.append(platform)
                results.append(f"⚠ {platform}爬虫: 已禁用")
        
        if len(enabled_crawlers) == 0:
            results.append("⚠ 没有启用任何爬虫，系统将无法抓取数据")
            return False, results
        else:
            results.append(f"✓ 共启用 {len(enabled_crawlers)} 个爬虫模块")
        
        return True, results
        
    except Exception as e:
        return False, [f"✗ 爬虫配置检查失败: {e}"]

def check_analysis_system() -> Tuple[bool, str]:
    """检查分析系统"""
    try:
        from analysis.text_analyzer import TextAnalyzer
        from analysis.solution_generator import SolutionGenerator
        
        analyzer = TextAnalyzer()
        generator = SolutionGenerator()
        
        # 简单测试
        test_result = analyzer.analyze_text("测试文本", "测试标题")
        if 'category' in test_result and 'priority' in test_result:
            return True, "✓ 文本分析系统正常"
        else:
            return False, "✗ 文本分析系统返回结果异常"
            
    except Exception as e:
        return False, f"✗ 文本分析系统初始化失败: {e}"

def check_web_interface() -> Tuple[bool, str]:
    """检查Web界面"""
    try:
        from api.app import app
        
        # 检查模板文件
        if os.path.exists('templates/dashboard.html'):
            return True, "✓ Web界面配置正常"
        else:
            return False, "✗ 缺少Web界面模板文件"
            
    except Exception as e:
        return False, f"✗ Web界面初始化失败: {e}"

def generate_recommendations(results: Dict) -> List[str]:
    """生成配置建议"""
    recommendations = []
    
    # 基于检查结果生成建议
    if not results['dependencies'][0]:
        recommendations.append("🔧 运行 'pip install -r requirements.txt' 安装缺失的依赖包")
    
    if not results['environment'][0]:
        recommendations.append("🔧 复制 .env.example 为 .env 并配置相应的API密钥")
    
    if not results['crawlers'][0]:
        recommendations.append("🔧 在 config.py 中启用至少一个爬虫模块")
    
    # 性能优化建议
    recommendations.extend([
        "💡 建议配置GitHub Token以获得更好的Issues抓取体验",
        "💡 配置多个平台API可以获得更全面的反馈数据",
        "💡 定期运行 'python test_crawlers.py' 验证爬虫功能",
        "💡 使用 'python start.py --test' 测试完整数据处理流程"
    ])
    
    return recommendations

def main():
    """主验证函数"""
    logger.remove()
    logger.add(sys.stdout, format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | {message}")
    
    print("=" * 80)
    print("🔍 Comate负向反馈管理系统 - 配置验证")
    print("=" * 80)
    
    # 执行各项检查
    checks = [
        ("Python版本", check_python_version),
        ("依赖包", check_dependencies),
        ("环境配置", check_environment_config),
        ("数据库", check_database_setup),
        ("爬虫配置", check_crawlers_config),
        ("分析系统", check_analysis_system),
        ("Web界面", check_web_interface)
    ]
    
    results = {}
    all_passed = True
    
    for check_name, check_func in checks:
        logger.info(f"检查 {check_name}...")
        try:
            success, details = check_func()
            results[check_name.lower().replace(' ', '_')] = (success, details)
            
            if success:
                if isinstance(details, list):
                    for detail in details:
                        print(f"  {detail}")
                else:
                    print(f"  {details}")
            else:
                all_passed = False
                if isinstance(details, list):
                    for detail in details:
                        print(f"  {detail}")
                else:
                    print(f"  {details}")
                    
        except Exception as e:
            logger.error(f"检查 {check_name} 时出错: {e}")
            results[check_name.lower().replace(' ', '_')] = (False, str(e))
            all_passed = False
        
        print()
    
    # 生成总结报告
    print("=" * 80)
    print("📊 验证结果总结")
    print("=" * 80)
    
    passed_checks = sum(1 for success, _ in results.values() if success)
    total_checks = len(results)
    
    print(f"通过检查: {passed_checks}/{total_checks}")
    
    if all_passed:
        print("🎉 所有检查通过！系统配置正确，可以正常使用。")
        print("\n🚀 快速启动命令:")
        print("  python start.py          # 启动完整系统")
        print("  python start.py --test   # 测试模式")
        print("  python start.py --web-only  # 仅启动Web界面")
    else:
        print("⚠️  部分检查未通过，请根据以下建议进行配置:")
        
        recommendations = generate_recommendations(results)
        for i, rec in enumerate(recommendations, 1):
            print(f"  {i}. {rec}")
    
    print("\n📚 更多信息:")
    print("  详细文档: README.md")
    print("  快速指南: QUICKSTART.md")
    print("  测试脚本: python test_system.py")
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())