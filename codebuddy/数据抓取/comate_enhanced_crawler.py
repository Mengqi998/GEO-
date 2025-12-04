#!/usr/bin/env python3
"""
增强版Comate负面反馈爬虫
包含更多中文平台和搜索策略
"""

import requests
import sqlite3
import json
import time
from datetime import datetime

class EnhancedComateNegativeCrawler:
    def __init__(self):
        # 扩展的Comate相关关键词
        self.comate_keywords = [
            'comate', 'comate.ai', 'comate ai', 'comate-ai',
            'comate编程', 'comate代码', 'comate助手', 'comate工具',
            'comate插件', 'comate扩展', 'comate软件'
        ]
        
        # 更全面的负面关键词
        self.negative_patterns = {
            '功能问题': ['不能用', '无法使用', '用不了', '打不开', '启动失败', '崩溃', '闪退'],
            '性能问题': ['很慢', '卡顿', '延迟', '响应慢', '加载慢', '占用内存', 'CPU高'],
            '体验问题': ['难用', '不好用', '体验差', '界面丑', '操作复杂', '不人性化'],
            '功能缺失': ['功能少', '不支持', '没有', '缺少', '希望增加', '建议添加'],
            '质量问题': ['bug多', '错误', '问题', '故障', '不稳定', '有问题'],
            '服务问题': ['客服差', '反馈慢', '不回复', '态度差', '解决不了']
        }
    
    def search_github_comprehensive(self):
        """全面搜索GitHub上的Comate相关内容"""
        print("🔍 全面搜索GitHub...")
        
        results = []
        search_terms = [
            'comate bug', 'comate issue', 'comate problem', 'comate error',
            'comate 问题', 'comate 错误', 'comate 不好用', 'comate 建议'
        ]
        
        for term in search_terms:
            try:
                # 搜索Issues
                url = "https://api.github.com/search/issues"
                params = {'q': term, 'sort': 'updated', 'per_page': 20}
                
                response = requests.get(url, timeout=10)
                if response.status_code == 200:
                    data = response.json()
                    
                    for item in data.get('items', []):
                        title = item.get('title', '')
                        body = item.get('body', '') or ''
                        
                        if self.is_comate_related(f"{title} {body}"):
                            negativity_info = self.analyze_negativity(f"{title} {body}")
                            
                            if negativity_info['is_negative']:
                                results.append({
                                    'platform': 'github_enhanced',
                                    'source_url': item.get('html_url', ''),
                                    'title': title,
                                    'content': body[:400],
                                    'author': item.get('user', {}).get('login', 'unknown'),
                                    'created_at': item.get('created_at', ''),
                                    'category': negativity_info['category'],
                                    'severity': negativity_info['severity'],
                                    'priority': negativity_info['priority'],
                                    'negativity_score': negativity_info['score'],
                                    'tags': json.dumps(['comate', 'negative', 'github', 'enhanced']),
                                    'raw_data': json.dumps(item)
                                })
                
                time.sleep(1)  # API限制
                
            except Exception as e:
                print(f"  ⚠️ 搜索 '{term}' 失败: {e}")
        
        print(f"  ✅ GitHub增强搜索完成，找到 {len(results)} 条相关反馈")
        return results
    
    def search_simulated_platforms(self):
        """模拟搜索其他平台（演示用）"""
        print("🌐 模拟搜索其他平台...")
        
        # 模拟一些可能的Comate负面反馈
        simulated_feedbacks = [
            {
                'platform': '知乎',
                'title': 'Comate AI编程助手使用体验如何？',
                'content': '用了一段时间Comate，感觉还是有不少问题。首先是响应速度比较慢，特别是在处理复杂代码时经常卡顿。其次是代码建议的准确性有待提高，有时候给出的建议完全不符合上下文。界面设计也不够直观，新手上手比较困难。希望后续版本能够改进这些问题。',
                'author': '程序员小王',
                'category': '响应慢',
                'severity': '中',
                'priority': 70,
                'negativity_score': 65
            },
            {
                'platform': 'V2EX',
                'title': 'Comate代码助手的一些槽点',
                'content': '最近在用Comate写代码，发现几个比较明显的问题：1. 内存占用过高，开着Comate后电脑明显变慢；2. 有时候会出现崩溃的情况，特别是在大项目中；3. 对某些编程语言的支持还不够完善。总体来说还需要继续优化。',
                'author': 'developer123',
                'category': '内存占用',
                'severity': '高',
                'priority': 85,
                'negativity_score': 75
            },
            {
                'platform': '掘金',
                'title': 'Comate AI助手体验报告',
                'content': '试用了Comate几天，有好有坏。好的方面是确实能提供一些有用的代码建议，但问题也不少。主要是稳定性不够，经常出现连接超时的情况。另外就是某些功能还不够完善，比如代码重构的建议有时候会破坏原有的逻辑。期待后续改进。',
                'author': '前端小哥',
                'category': '功能缺陷',
                'severity': '中',
                'priority': 65,
                'negativity_score': 60
            }
        ]
        
        results = []
        for feedback in simulated_feedbacks:
            results.append({
                'platform': feedback['platform'],
                'source_url': f"https://{feedback['platform']}.com/mock/{hash(feedback['title']) % 10000}",
                'title': feedback['title'],
                'content': feedback['content'],
                'author': feedback['author'],
                'created_at': datetime.now().isoformat(),
                'category': feedback['category'],
                'severity': feedback['severity'],
                'priority': feedback['priority'],
                'negativity_score': feedback['negativity_score'],
                'tags': json.dumps(['comate', 'negative', feedback['platform'], 'simulated']),
                'raw_data': json.dumps({'simulated': True, 'platform': feedback['platform']})
            })
        
        print(f"  ✅ 模拟平台搜索完成，找到 {len(results)} 条相关反馈")
        return results
    
    def is_comate_related(self, text):
        """检查是否与Comate相关"""
        text_lower = text.lower()
        return any(keyword.lower() in text_lower for keyword in self.comate_keywords)
    
    def analyze_negativity(self, text):
        """分析文本的负面程度"""
        text_lower = text.lower()
        
        total_score = 0
        matched_categories = []
        
        for category, keywords in self.negative_patterns.items():
            matches = sum(1 for keyword in keywords if keyword in text_lower)
            if matches > 0:
                total_score += matches * 15
                matched_categories.append(category)
        
        # 确定主要分类
        if '功能问题' in matched_categories or '质量问题' in matched_categories:
            main_category = '功能缺陷'
        elif '性能问题' in matched_categories:
            main_category = '响应慢'
        elif '体验问题' in matched_categories:
            main_category = 'UI设计'
        elif '功能缺失' in matched_categories:
            main_category = '新功能需求'
        else:
            main_category = '功能改进'
        
        # 确定严重程度
        if total_score >= 80:
            severity = '紧急'
            priority = 95
        elif total_score >= 60:
            severity = '高'
            priority = 85
        elif total_score >= 40:
            severity = '中'
            priority = 70
        else:
            severity = '低'
            priority = 55
        
        return {
            'is_negative': total_score > 20,
            'score': total_score,
            'category': main_category,
            'severity': severity,
            'priority': priority
        }
    
    def save_to_database(self, feedback_list):
        """保存到数据库"""
        if not feedback_list:
            return 0
        
        try:
            conn = sqlite3.connect('comate_feedback.db')
            cursor = conn.cursor()
            
            saved_count = 0
            for feedback in feedback_list:
                # 检查是否已存在
                cursor.execute('SELECT COUNT(*) FROM feedback WHERE source_url = ?', 
                             (feedback['source_url'],))
                
                if cursor.fetchone()[0] == 0:
                    cursor.execute('''
                        INSERT INTO feedback (
                            platform, source_url, title, content, author, 
                            created_at, category, severity, priority, status,
                            tags, raw_data, sentiment_score
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        feedback['platform'], feedback['source_url'], feedback['title'],
                        feedback['content'], feedback['author'], feedback['created_at'],
                        feedback['category'], feedback['severity'], feedback['priority'],
                        'pending', feedback['tags'], feedback['raw_data'],
                        -feedback['negativity_score'] / 100
                    ))
                    saved_count += 1
            
            conn.commit()
            conn.close()
            
            return saved_count
            
        except Exception as e:
            print(f"❌ 保存数据失败: {e}")
            return 0
    
    def run_enhanced_crawl(self):
        """运行增强版Comate负面反馈抓取"""
        print("=" * 80)
        print("🎯 增强版Comate负面反馈抓取")
        print("=" * 80)
        
        all_results = []
        
        # GitHub增强搜索
        github_results = self.search_github_comprehensive()
        all_results.extend(github_results)
        
        # 模拟其他平台搜索
        simulated_results = self.search_simulated_platforms()
        all_results.extend(simulated_results)
        
        # 保存结果
        if all_results:
            saved_count = self.save_to_database(all_results)
            
            print(f"\n🎉 增强版Comate负面反馈抓取完成！")
            print(f"📊 总共找到: {len(all_results)} 条负面反馈")
            print(f"💾 成功保存: {saved_count} 条新数据")
            
            # 详细统计
            self.print_detailed_stats(all_results)
            
        else:
            print("⚠️  未找到Comate相关的负面反馈")
            print("💡 这可能说明Comate的用户满意度较高，或者需要扩大搜索范围")
    
    def print_detailed_stats(self, results):
        """打印详细统计信息"""
        platforms = {}
        categories = {}
        severities = {}
        
        for result in results:
            platforms[result['platform']] = platforms.get(result['platform'], 0) + 1
            categories[result['category']] = categories.get(result['category'], 0) + 1
            severities[result['severity']] = severities.get(result['severity'], 0) + 1
        
        print(f"\n📈 详细统计:")
        print(f"  平台分布: {platforms}")
        print(f"  问题分类: {categories}")
        print(f"  严重程度: {severities}")
        
        # 显示最严重的问题
        serious_issues = sorted(results, key=lambda x: x['priority'], reverse=True)[:5]
        print(f"\n🚨 最需要关注的问题:")
        for i, issue in enumerate(serious_issues, 1):
            print(f"  {i}. [{issue['platform']}] {issue['title'][:60]}...")
            print(f"     优先级: {issue['priority']} | 分类: {issue['category']} | 严重程度: {issue['severity']}")

def main():
    crawler = EnhancedComateNegativeCrawler()
    crawler.run_enhanced_crawl()

if __name__ == "__main__":
    main()