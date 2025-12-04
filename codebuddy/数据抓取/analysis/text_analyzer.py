import jieba
import re
from typing import Dict, List, Tuple
from snownlp import SnowNLP
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
import pickle
import os
from loguru import logger

class TextAnalyzer:
    """文本分析器 - 负责情感分析和问题分类"""
    
    def __init__(self):
        self.sentiment_analyzer = SnowNLP
        self.category_classifier = None
        self.severity_classifier = None
        self.vectorizer = TfidfVectorizer(max_features=1000)
        
        # 优化的分类关键词系统
        self.category_keywords = {
            # 功能类
            '新功能需求': [
                '希望', '建议', '需要', '想要', '能否', '支持', '添加', '增加', 
                '新功能', '功能请求', 'feature request', 'enhancement', '改进建议',
                '扩展', '完善', '升级', '优化建议'
            ],
            '功能改进': [
                '改进', '优化', '完善', '增强', '提升', '更新', '修改',
                '调整', '改善', '美化', 'improve', 'enhance', '用户体验改进'
            ],
            '功能缺陷': [
                'bug', '错误', '异常', '失败', '不工作', '崩溃', '无响应', 
                '死机', '卡死', '报错', '故障', '缺陷', 'crash', 'error',
                '不正常', '有问题', '出错', '失效'
            ],
            
            # 性能类
            '响应慢': [
                '慢', '响应慢', '加载慢', '运行慢', '反应慢', '延迟', 
                'slow', 'lag', '卡顿', '等待时间长', '响应时间'
            ],
            '内存占用': [
                '内存', '占用', '内存泄漏', '内存不足', 'memory', 'RAM',
                '内存溢出', '内存消耗', '占用过多', '内存问题'
            ],
            'CPU占用': [
                'CPU', '处理器', '占用率', 'cpu使用率', '计算资源',
                '处理速度', '运算', '高CPU', 'processor'
            ],
            '网络问题': [
                '网络', '连接', '超时', '断线', '网速', '带宽', 'network',
                '连接失败', '网络延迟', '下载', '上传', '同步问题'
            ],
            
            # 界面类
            'UI设计': [
                '界面', '设计', '布局', '样式', '颜色', '字体', 'UI', 'UX',
                '视觉', '外观', '美观', '界面设计', '视觉设计'
            ],
            '交互体验': [
                '交互', '操作', '体验', '易用性', '用户体验', '操作流程',
                '交互设计', '使用体验', '操作体验', 'usability'
            ],
            '可访问性': [
                '可访问性', '无障碍', '辅助功能', 'accessibility', '盲人',
                '残障', '键盘导航', '屏幕阅读器', '对比度'
            ],
            
            # 兼容性类
            '浏览器兼容': [
                '浏览器', 'chrome', 'firefox', 'safari', 'edge', 'ie',
                '浏览器兼容', '跨浏览器', '浏览器问题'
            ],
            '设备兼容': [
                '设备', '手机', '平板', '电脑', '移动端', '桌面端',
                'mobile', 'desktop', 'tablet', '设备适配'
            ],
            '系统兼容': [
                '系统', 'windows', 'mac', 'linux', 'ios', 'android',
                '操作系统', '系统兼容', '平台兼容'
            ],
            
            # 安全类
            '数据泄露': [
                '数据泄露', '隐私', '数据安全', '信息泄露', '敏感数据',
                '数据保护', '隐私保护', 'privacy', 'data leak'
            ],
            '权限问题': [
                '权限', '授权', '认证', '登录', '访问控制', 'permission',
                '权限管理', '用户权限', '访问权限'
            ],
            '恶意攻击': [
                '攻击', '安全漏洞', '恶意', '病毒', '木马', 'security',
                '安全问题', '漏洞', 'vulnerability', 'exploit'
            ]
        }
import jieba
import re
from typing import Dict, List, Tuple
from snownlp import SnowNLP
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
import pickle
import os
from loguru import logger

class TextAnalyzer:
    """文本分析器 - 负责情感分析和问题分类"""
    
    def __init__(self):
        self.sentiment_analyzer = SnowNLP
        self.category_classifier = None
        self.severity_classifier = None
        self.vectorizer = TfidfVectorizer(max_features=1000)
        
import jieba
import re
from typing import Dict, List, Tuple
from snownlp import SnowNLP
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
import pickle
import os
from loguru import logger

class TextAnalyzer:
    """文本分析器 - 负责情感分析和问题分类"""
    
    def __init__(self):
        self.sentiment_analyzer = SnowNLP
        self.category_classifier = None
        self.severity_classifier = None
        self.vectorizer = TfidfVectorizer(max_features=1000)
        
        # 预定义的分类关键词
        self.category_keywords = {
            '功能缺陷': [
                'bug', '错误', '异常', '失败', '不工作', '崩溃', 
                '无响应', '死机', '卡死', '报错', '故障'
            ],
            '性能问题': [
                '慢', '卡顿', '延迟', '超时', '内存', '占用', 
                '性能', '速度', '响应慢', '加载慢', '运行慢'
            ],
            '用户体验': [
                '难用', '不好用', '复杂', '困惑', '界面', 
                '交互', '操作', '体验差', '不友好', '设计'
            ],
            '功能请求': [
                '希望', '建议', '需要', '想要', '能否', 
                '支持', '添加', '增加', '改进', '优化'
            ],
            '文档问题': [
                '文档', '说明', '教程', '帮助', '示例', 
                '不清楚', '看不懂', '缺少', '错误'
            ],
            '安装部署': [
                '安装', '部署', '配置', '环境', '依赖', 
                '版本', '兼容', '启动', '运行'
            ],
            '兼容性问题': [
                '兼容', '版本', '系统', '浏览器', '设备', 
                '平台', '不支持', '无法运行'
            ]
        }
        
        self.severity_keywords = {
            '紧急': [
                '崩溃', '无法使用', '数据丢失', '安全漏洞', '严重', '紧急', 
                '阻塞', '关键', '重大', '致命', '完全无法', '系统瘫痪',
                'critical', 'urgent', 'blocker', '生产环境', '用户无法访问'
            ],
            '高': [
                '影响大', '重要', '主要功能', '核心功能', '频繁出现', 
                '多用户反馈', '普遍问题', '功能异常', '性能严重下降',
                'high priority', '影响业务', '用户体验差'
            ],
            '中': [
                '一般问题', '偶尔出现', '部分用户', '某些情况', '轻微影响',
                '功能不完善', '小范围影响', 'medium', '需要改进'
            ],
            '低': [
                '建议', '优化建议', '改进', '美化', '细节问题', '小问题',
                '增强功能', '用户建议', 'low priority', '非紧急',
                '后续考虑', '锦上添花'
            ]
        }
    
    def analyze_sentiment(self, text: str) -> float:
        """分析文本情感倾向
        
        Returns:
            float: 情感分数，-1到1之间，负数表示负面情感
        """
        if not text:
            return 0.0
        
        try:
            # 使用SnowNLP进行情感分析
            s = SnowNLP(text)
            sentiment_score = s.sentiments
            
            # 转换为-1到1的范围，0.5以下为负面
            normalized_score = (sentiment_score - 0.5) * 2
            
            return normalized_score
            
        except Exception as e:
            logger.error(f"情感分析失败: {e}")
            return 0.0
    
    def classify_category(self, text: str) -> str:
        """分类问题类型"""
        if not text:
            return '其他'
        
        text_lower = text.lower()
        
        # 分词处理
        words = list(jieba.cut(text_lower))
        text_processed = ' '.join(words)
        
        # 基于关键词的分类
        category_scores = {}
        
        for category, keywords in self.category_keywords.items():
            score = 0
            for keyword in keywords:
                if keyword in text_processed:
                    score += 1
            category_scores[category] = score
        
        # 返回得分最高的分类
        if category_scores:
            best_category = max(category_scores, key=category_scores.get)
            if category_scores[best_category] > 0:
                return best_category
        
        return '其他'
    
    def assess_severity(self, text: str, category: str) -> str:
        """评估问题严重程度"""
        if not text:
            return '低'
        
        text_lower = text.lower()
        
        # 基于关键词评估严重程度
        severity_scores = {}
        
        for severity, keywords in self.severity_keywords.items():
            score = 0
            for keyword in keywords:
                if keyword in text_lower:
                    score += 1
            severity_scores[severity] = score
        
        # 根据分类调整严重程度
        if category == '功能缺陷':
            severity_scores['高'] = severity_scores.get('高', 0) + 1
        elif category == '性能问题':
            severity_scores['中'] = severity_scores.get('中', 0) + 1
        
        # 返回得分最高的严重程度
        if severity_scores:
            best_severity = max(severity_scores, key=severity_scores.get)
            if severity_scores[best_severity] > 0:
                return best_severity
        
        return '低'
    
    def calculate_priority(self, sentiment_score: float, severity: str, category: str, 
                         platform: str = '', author_influence: int = 1) -> int:
        """
        专业优先级计算算法
        基于影响范围、业务重要性、技术复杂度、紧急程度四个维度
        """
        
        # 1. 影响范围评估 (40% 权重)
        user_impact_score = self._assess_user_impact(sentiment_score, platform, author_influence)
        
        # 2. 业务重要性评估 (30% 权重)  
        business_impact_score = self._assess_business_impact(category, severity)
        
        # 3. 技术复杂度评估 (20% 权重)
        technical_complexity_score = self._assess_technical_complexity(category)
        
        # 4. 紧急程度评估 (10% 权重)
        urgency_score = self._assess_urgency(severity, category)
        
        # 加权计算最终优先级
        final_score = (
            user_impact_score * 0.4 +
            business_impact_score * 0.3 + 
            technical_complexity_score * 0.2 +
            urgency_score * 0.1
        )
        
        return min(100, max(1, int(final_score)))
    
    def _assess_user_impact(self, sentiment_score: float, platform: str, author_influence: int) -> int:
        """评估用户影响范围"""
        base_score = 5
        
        # 情感强度影响
        sentiment_factor = abs(sentiment_score) * 10
        
        # 平台影响力权重
        platform_weights = {
            'github': 1.2,      # 开发者社区，影响力较高
            'stackoverflow': 1.3, # 技术问题，传播性强
            'twitter': 1.1,     # 社交媒体，传播快
            'reddit': 1.0,      # 社区讨论
            'zhihu': 0.9,       # 中文社区
            'weibo': 0.8,       # 微博传播
            'discord': 0.7,     # 即时聊天
            'forum': 0.8        # 官方论坛
        }
        
        platform_factor = platform_weights.get(platform, 1.0)
        
        # 作者影响力（粉丝数、声誉等）
        author_factor = min(author_influence / 1000, 2.0)  # 最大2倍影响
        
        score = base_score + sentiment_factor * platform_factor * (1 + author_factor)
        return min(10, max(1, int(score)))
    
    def _assess_business_impact(self, category: str, severity: str) -> int:
        """评估业务重要性"""
        # 分类业务影响权重
        category_weights = {
            # 功能类
            '功能缺陷': 10,        # 核心功能问题
            '新功能需求': 6,       # 功能扩展
            '功能改进': 7,         # 功能优化
            
            # 性能类  
            '响应慢': 8,           # 直接影响用户体验
            'CPU占用': 7,          # 资源消耗问题
            '内存占用': 7,         # 资源消耗问题
            '网络问题': 6,         # 网络相关
            
            # 界面类
            'UI设计': 5,           # 视觉问题
            '交互体验': 8,         # 用户体验核心
            '可访问性': 4,         # 特殊需求
            
            # 兼容性类
            '浏览器兼容': 6,       # 兼容性问题
            '设备兼容': 7,         # 设备适配
            '系统兼容': 6,         # 系统支持
            
            # 安全类
            '数据泄露': 10,        # 安全最高优先级
            '权限问题': 9,         # 权限安全
            '恶意攻击': 10,        # 安全威胁
        }
        
        # 严重程度调整
        severity_multiplier = {
            '紧急': 1.0,
            '高': 0.8,
            '中': 0.6,
            '低': 0.4
        }
        
        base_score = category_weights.get(category, 5)
        multiplier = severity_multiplier.get(severity, 0.6)
        
        return int(base_score * multiplier)
    
    def _assess_technical_complexity(self, category: str) -> int:
        """评估技术复杂度（复杂度越低，优先级越高）"""
        complexity_scores = {
            # 功能类
            '功能缺陷': 6,         # 通常需要调试定位
            '新功能需求': 3,       # 需要完整开发周期
            '功能改进': 5,         # 基于现有功能改进
            
            # 性能类
            '响应慢': 4,           # 需要性能分析
            'CPU占用': 5,          # 需要优化算法
            '内存占用': 5,         # 需要内存分析
            '网络问题': 6,         # 网络调试相对简单
            
            # 界面类
            'UI设计': 8,           # 设计调整相对简单
            '交互体验': 6,         # 交互逻辑调整
            '可访问性': 7,         # 标准化改进
            
            # 兼容性类
            '浏览器兼容': 7,       # 兼容性测试和修复
            '设备兼容': 6,         # 响应式调整
            '系统兼容': 5,         # 可能需要底层调整
            
            # 安全类
            '数据泄露': 4,         # 安全修复复杂
            '权限问题': 6,         # 权限逻辑调整
            '恶意攻击': 3,         # 安全防护复杂
        }
        
        return complexity_scores.get(category, 5)
    
    def _assess_urgency(self, severity: str, category: str) -> int:
        """评估紧急程度"""
        base_urgency = {
            '紧急': 10,
            '高': 7,
            '中': 4,
            '低': 1
        }
        
        # 安全问题紧急程度提升
        if category in ['数据泄露', '权限问题', '恶意攻击']:
            return min(10, base_urgency.get(severity, 4) + 2)
        
        # 功能缺陷紧急程度提升
        if category == '功能缺陷':
            return min(10, base_urgency.get(severity, 4) + 1)
        
        return base_urgency.get(severity, 4)
    
    def extract_keywords(self, text: str, top_k: int = 5) -> List[str]:
        """提取关键词"""
        if not text:
            return []
        
        try:
            # 分词
            words = jieba.cut(text)
            
            # 过滤停用词和短词
            stopwords = {'的', '了', '在', '是', '我', '有', '和', '就', 
                        '不', '人', '都', '一', '一个', '上', '也', '很', 
                        '到', '说', '要', '去', '你', '会', '着', '没有', 
                        '看', '好', '自己', '这'}
            
            filtered_words = [
                word for word in words 
                if len(word) > 1 and word not in stopwords
            ]
            
            # 统计词频
            word_freq = {}
            for word in filtered_words:
                word_freq[word] = word_freq.get(word, 0) + 1
            
            # 返回频率最高的关键词
            sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
            return [word for word, freq in sorted_words[:top_k]]
            
        except Exception as e:
            logger.error(f"关键词提取失败: {e}")
            return []
    
    def analyze_text(self, text: str, title: str = "") -> Dict:
        """综合分析文本"""
        full_text = f"{title} {text}".strip()
        
        # 情感分析
        sentiment_score = self.analyze_sentiment(full_text)
        
        # 问题分类
        category = self.classify_category(full_text)
        
        # 严重程度评估
        severity = self.assess_severity(full_text, category)
        
        # 优先级计算
        priority = self.calculate_priority(sentiment_score, severity, category)
        
        # 关键词提取
        keywords = self.extract_keywords(full_text)
        
        return {
            'sentiment_score': sentiment_score,
            'category': category,
            'severity': severity,
            'priority': priority,
            'tags': keywords,
            'is_negative': sentiment_score < -0.3  # 负面阈值
        }
    
    def batch_analyze(self, texts: List[Dict]) -> List[Dict]:
        """批量分析文本"""
        results = []
        
        for item in texts:
            try:
                analysis = self.analyze_text(
                    item.get('content', ''), 
                    item.get('title', '')
                )
                
                # 合并分析结果
                item.update(analysis)
                results.append(item)
                
            except Exception as e:
                logger.error(f"批量分析失败: {e}")
                results.append(item)
        
        return results