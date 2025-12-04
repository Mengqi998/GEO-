from typing import Dict, List
import json
from loguru import logger

class SolutionGenerator:
    """解决方案生成器"""
    
    def __init__(self):
        # 优化的解决方案模板
        self.solution_templates = {
            # 功能类解决方案
            '功能缺陷': {
                '紧急': [
                    "立即启动紧急响应流程，核心开发团队优先处理",
                    "创建热修复补丁，准备紧急发布版本",
                    "向所有用户发送问题通知和预计修复时间",
                    "建立临时解决方案或功能降级策略",
                    "增加监控告警，防止问题扩散"
                ],
                '高': [
                    "分配给相关模块负责人，制定详细修复计划",
                    "进行根因分析，编写详细的bug复现步骤",
                    "在下个迭代中优先修复此问题",
                    "增加自动化测试用例防止回归",
                    "评估是否需要向用户提供临时解决方案"
                ],
                '中': [
                    "添加到产品backlog中，安排在未来版本修复",
                    "进行问题影响范围和用户群体分析",
                    "评估修复复杂度和所需资源",
                    "考虑是否有简单的规避方法"
                ],
                '低': [
                    "记录到问题跟踪系统中，定期评估优先级",
                    "分析修复成本效益比",
                    "在主要功能开发完成后考虑修复"
                ]
            },
            '新功能需求': {
                '紧急': [
                    "评估功能需求的业务紧急性和技术可行性",
                    "如果是关键业务需求，考虑快速实现MVP版本",
                    "与产品团队确认需求优先级和实现范围"
                ],
                '高': [
                    "进行详细的需求分析和用户调研",
                    "制定功能设计方案和开发计划",
                    "评估对现有系统的影响和兼容性",
                    "安排在下个主要版本中实现",
                    "准备功能原型和用户测试"
                ],
                '中': [
                    "添加到功能需求池中，定期评估优先级",
                    "收集更多用户反馈验证需求价值",
                    "进行初步的技术方案调研",
                    "评估开发成本和维护复杂度"
                ],
                '低': [
                    "记录功能建议，在产品规划时考虑",
                    "分析功能的长期价值和战略意义",
                    "考虑是否可以通过现有功能组合实现"
                ]
            },
            '功能改进': {
                '紧急': [
                    "立即评估改进需求的紧急性",
                    "如果影响核心用户体验，优先处理"
                ],
                '高': [
                    "制定功能改进方案和实施计划",
                    "进行A/B测试验证改进效果",
                    "与UX团队协作优化用户体验",
                    "收集用户反馈指导改进方向"
                ],
                '中': [
                    "分析当前功能的痛点和改进空间",
                    "制定渐进式改进计划",
                    "评估改进对用户学习成本的影响"
                ],
                '低': [
                    "记录改进建议，在功能迭代时考虑",
                    "分析改进的投入产出比"
                ]
            },
            
            # 性能类解决方案
            '响应慢': {
                '紧急': [
                    "立即进行性能瓶颈分析和定位",
                    "检查服务器资源使用情况和网络状态",
                    "考虑临时扩容或CDN加速",
                    "启用性能监控和实时告警",
                    "向用户通报性能问题和预计恢复时间"
                ],
                '高': [
                    "进行详细的性能分析和代码审查",
                    "优化数据库查询和缓存策略",
                    "考虑前端资源优化和懒加载",
                    "制定性能优化roadmap",
                    "建立性能基准测试"
                ],
                '中': [
                    "分析响应慢的具体场景和触发条件",
                    "评估不同优化方案的成本效益",
                    "考虑分阶段优化策略"
                ],
                '低': [
                    "记录性能问题，在系统优化时统一处理",
                    "收集更多性能数据和用户反馈"
                ]
            },
            '内存占用': {
                '紧急': [
                    "立即检查内存泄漏和异常占用",
                    "重启相关服务释放内存",
                    "临时增加服务器内存资源",
                    "监控内存使用趋势"
                ],
                '高': [
                    "进行内存使用分析和代码审查",
                    "优化数据结构和算法",
                    "实现内存池和对象复用",
                    "增加内存监控和告警"
                ],
                '中': [
                    "分析内存占用的主要来源",
                    "制定内存优化计划",
                    "评估是否需要架构调整"
                ],
                '低': [
                    "定期监控内存使用情况",
                    "在系统重构时考虑内存优化"
                ]
            },
            'CPU占用': {
                '紧急': [
                    "立即分析CPU高占用的原因",
                    "优化或暂停高CPU消耗的任务",
                    "考虑负载均衡和任务分散",
                    "监控CPU使用率变化"
                ],
                '高': [
                    "进行CPU性能分析和代码优化",
                    "优化算法和数据处理逻辑",
                    "考虑异步处理和任务队列",
                    "实现CPU使用率监控"
                ],
                '中': [
                    "分析CPU占用的具体场景",
                    "评估优化方案的技术可行性",
                    "制定分阶段优化计划"
                ],
                '低': [
                    "记录CPU使用情况，定期评估",
                    "在性能优化时统一处理"
                ]
            },
            '网络问题': {
                '紧急': [
                    "立即检查网络连接和服务状态",
                    "切换到备用网络或CDN",
                    "通知用户网络问题和预计恢复时间",
                    "启用网络监控和故障转移"
                ],
                '高': [
                    "分析网络问题的根本原因",
                    "优化网络请求和数据传输",
                    "实现网络重试和容错机制",
                    "建立网络质量监控"
                ],
                '中': [
                    "评估网络架构的稳定性",
                    "考虑网络优化和冗余方案",
                    "制定网络问题应急预案"
                ],
                '低': [
                    "记录网络问题模式，定期分析",
                    "在基础设施升级时考虑网络优化"
                ]
            },
            
            # 界面类解决方案
            'UI设计': {
                '紧急': [
                    "立即评估UI问题对用户的影响程度",
                    "如果影响核心功能使用，优先修复"
                ],
                '高': [
                    "与设计团队协作改进UI设计",
                    "进行用户体验测试和反馈收集",
                    "制定UI改进方案和实施计划",
                    "考虑设计系统的一致性"
                ],
                '中': [
                    "分析当前UI设计的问题点",
                    "收集更多用户对UI的反馈",
                    "制定渐进式UI改进计划"
                ],
                '低': [
                    "记录UI改进建议，在设计迭代时考虑",
                    "分析UI改进的优先级"
                ]
            },
            '交互体验': {
                '紧急': [
                    "立即评估交互问题对用户操作的影响",
                    "如果阻碍核心功能使用，紧急修复"
                ],
                '高': [
                    "进行用户交互流程分析和优化",
                    "实施用户体验测试和A/B测试",
                    "与UX团队协作改进交互设计",
                    "优化用户操作路径和反馈机制"
                ],
                '中': [
                    "收集用户交互体验反馈",
                    "分析交互流程的痛点",
                    "制定交互优化计划"
                ],
                '低': [
                    "记录交互改进建议",
                    "在产品迭代时考虑交互优化"
                ]
            },
            '可访问性': {
                '紧急': [
                    "立即评估可访问性问题的影响范围",
                    "如果违反法规要求，优先处理"
                ],
                '高': [
                    "进行可访问性审计和改进",
                    "实现键盘导航和屏幕阅读器支持",
                    "优化颜色对比度和字体大小",
                    "建立可访问性测试流程"
                ],
                '中': [
                    "分析可访问性改进的优先级",
                    "制定可访问性改进roadmap",
                    "培训团队可访问性最佳实践"
                ],
                '低': [
                    "记录可访问性改进建议",
                    "在产品设计时考虑可访问性要求"
                ]
            },
            
            # 兼容性类解决方案
            '浏览器兼容': {
                '紧急': [
                    "立即测试和修复主流浏览器的兼容性问题",
                    "发布浏览器兼容性说明和解决方案"
                ],
                '高': [
                    "进行全面的浏览器兼容性测试",
                    "修复主要浏览器的兼容性问题",
                    "建立浏览器兼容性测试流程",
                    "更新浏览器支持说明"
                ],
                '中': [
                    "分析兼容性问题的影响范围",
                    "制定兼容性改进计划",
                    "评估是否需要polyfill或降级方案"
                ],
                '低': [
                    "记录兼容性问题，在技术升级时处理",
                    "定期评估浏览器支持策略"
                ]
            },
            '设备兼容': {
                '紧急': [
                    "立即测试主要设备的兼容性",
                    "修复影响核心功能的设备兼容问题"
                ],
                '高': [
                    "进行多设备适配测试和优化",
                    "实现响应式设计和设备适配",
                    "优化移动端和桌面端体验",
                    "建立设备兼容性测试矩阵"
                ],
                '中': [
                    "分析设备兼容性问题的优先级",
                    "制定设备适配改进计划",
                    "评估是否需要专门的移动端方案"
                ],
                '低': [
                    "记录设备兼容性问题",
                    "在产品迭代时考虑设备适配"
                ]
            },
            '系统兼容': {
                '紧急': [
                    "立即测试主要操作系统的兼容性",
                    "修复影响系统运行的兼容性问题"
                ],
                '高': [
                    "进行多系统兼容性测试",
                    "修复主要操作系统的兼容性问题",
                    "建立系统兼容性测试流程",
                    "更新系统要求说明"
                ],
                '中': [
                    "分析系统兼容性问题的影响",
                    "制定系统兼容性改进计划",
                    "评估是否需要系统特定的解决方案"
                ],
                '低': [
                    "记录系统兼容性问题",
                    "在技术架构升级时考虑"
                ]
            },
            
            # 安全类解决方案
            '数据泄露': {
                '紧急': [
                    "立即启动安全事件响应流程",
                    "隔离受影响的系统和数据",
                    "通知相关用户和监管机构",
                    "进行安全漏洞修复和系统加固",
                    "实施数据泄露影响评估"
                ],
                '高': [
                    "进行全面的安全审计和漏洞扫描",
                    "加强数据加密和访问控制",
                    "实施数据备份和恢复机制",
                    "建立安全监控和告警系统",
                    "制定数据安全管理制度"
                ],
                '中': [
                    "评估数据安全风险和防护措施",
                    "制定数据安全改进计划",
                    "培训团队数据安全意识"
                ],
                '低': [
                    "定期进行数据安全评估",
                    "持续改进数据安全措施"
                ]
            },
            '权限问题': {
                '紧急': [
                    "立即检查和修复权限配置问题",
                    "暂停可能存在风险的权限操作",
                    "通知相关用户权限变更情况"
                ],
                '高': [
                    "进行权限系统审计和优化",
                    "实施最小权限原则",
                    "建立权限管理和审批流程",
                    "加强权限监控和日志记录"
                ],
                '中': [
                    "分析权限问题的根本原因",
                    "制定权限管理改进计划",
                    "评估权限系统的安全性"
                ],
                '低': [
                    "定期审查权限配置",
                    "持续优化权限管理机制"
                ]
            },
            '恶意攻击': {
                '紧急': [
                    "立即启动安全应急响应",
                    "阻断攻击源和加固防护",
                    "评估攻击影响和数据完整性",
                    "通知相关部门和用户",
                    "实施系统恢复和业务连续性计划"
                ],
                '高': [
                    "进行安全漏洞修复和系统加固",
                    "加强网络安全防护和监控",
                    "实施入侵检测和防护系统",
                    "建立安全事件响应机制",
                    "制定安全培训和意识提升计划"
                ],
                '中': [
                    "评估安全威胁和防护能力",
                    "制定安全改进和加固计划",
                    "建立安全风险评估机制"
                ],
                '低': [
                    "定期进行安全评估和演练",
                    "持续改进安全防护措施"
                ]
            }
            '用户体验': {
                '紧急': [
                    "立即评估用户体验问题的影响范围",
                    "考虑紧急UI/UX调整",
                    "收集用户详细反馈"
                ],
                '高': [
                    "进行用户体验分析和改进设计",
                    "考虑A/B测试验证改进方案",
                    "与设计团队协作优化界面",
                    "更新用户指南和帮助文档"
                ],
                '中': [
                    "收集更多用户体验反馈",
                    "分析当前设计的问题点",
                    "制定渐进式改进计划"
                ],
                '低': [
                    "记录用户体验建议",
                    "在下次UI改版时考虑"
                ]
            },
            '功能请求': {
                '紧急': [
                    "评估功能请求的紧急性和必要性",
                    "如果是关键功能，考虑快速实现MVP版本"
                ],
                '高': [
                    "进行需求分析和技术可行性评估",
                    "制定功能开发计划和时间表",
                    "与产品团队讨论功能优先级",
                    "考虑用户调研验证需求"
                ],
                '中': [
                    "添加到功能需求池中",
                    "收集更多用户对此功能的反馈",
                    "评估开发成本和用户价值"
                ],
                '低': [
                    "记录功能建议",
                    "在产品规划时考虑"
                ]
            },
            '文档问题': {
                '紧急': [
                    "立即更新错误或缺失的关键文档",
                    "通知用户文档更新情况"
                ],
                '高': [
                    "完善相关文档内容",
                    "增加示例和使用说明",
                    "考虑制作视频教程",
                    "建立文档反馈机制"
                ],
                '中': [
                    "计划文档改进工作",
                    "收集用户对文档的具体需求"
                ],
                '低': [
                    "记录文档改进建议",
                    "在文档更新时考虑"
                ]
            },
            '安装部署': {
                '紧急': [
                    "立即提供安装部署问题的解决方案",
                    "更新安装文档和常见问题解答",
                    "考虑提供一键安装脚本"
                ],
                '高': [
                    "优化安装部署流程",
                    "提供多种部署方式选择",
                    "完善环境兼容性测试",
                    "制作详细的部署指南"
                ],
                '中': [
                    "收集安装部署问题的详细信息",
                    "分析常见安装问题",
                    "考虑简化安装流程"
                ],
                '低': [
                    "记录安装问题",
                    "在下次版本发布时改进"
                ]
            },
            '兼容性问题': {
                '紧急': [
                    "立即测试和修复关键兼容性问题",
                    "发布兼容性说明和解决方案"
                ],
                '高': [
                    "进行全面的兼容性测试",
                    "修复主要平台的兼容性问题",
                    "更新系统要求说明",
                    "建立兼容性测试流程"
                ],
                '中': [
                    "分析兼容性问题的影响范围",
                    "制定兼容性改进计划"
                ],
                '低': [
                    "记录兼容性问题",
                    "在技术升级时考虑"
                ]
            }
        }
        
        # 通用解决方案
        self.generic_solutions = [
            "与用户进一步沟通了解详细情况",
            "创建详细的问题复现步骤",
            "分配给相关技术团队进行分析",
            "建立问题跟踪和进度更新机制",
            "考虑在FAQ中添加相关说明"
        ]
    
    def generate_solution(self, feedback: Dict) -> List[str]:
        """为反馈生成解决方案建议"""
        category = feedback.get('category', '其他')
        severity = feedback.get('severity', '低')
        content = feedback.get('content', '')
        title = feedback.get('title', '')
        
        solutions = []
        
        # 获取基于分类和严重程度的解决方案
        if category in self.solution_templates:
            category_solutions = self.solution_templates[category]
            if severity in category_solutions:
                solutions.extend(category_solutions[severity])
            else:
                # 如果没有对应严重程度的方案，使用中等严重程度的方案
                solutions.extend(category_solutions.get('中', []))
        
        # 基于内容生成特定解决方案
        specific_solutions = self._generate_specific_solutions(content, title, category)
        solutions.extend(specific_solutions)
        
        # 如果没有生成任何解决方案，使用通用方案
        if not solutions:
            solutions.extend(self.generic_solutions[:3])
        
        # 去重并限制数量
        unique_solutions = list(dict.fromkeys(solutions))
        return unique_solutions[:5]  # 最多返回5个解决方案
    
    def _generate_specific_solutions(self, content: str, title: str, category: str) -> List[str]:
        """基于具体内容生成特定解决方案"""
        solutions = []
        text = f"{title} {content}".lower()
        
        # 基于关键词生成特定解决方案
        if '崩溃' in text or 'crash' in text:
            solutions.append("进行崩溃日志分析，定位崩溃原因")
            solutions.append("增加异常处理和错误恢复机制")
        
        if '慢' in text or 'slow' in text:
            solutions.append("进行性能分析，优化响应速度")
            solutions.append("考虑增加缓存机制或优化算法")
        
        if '无法' in text or 'cannot' in text or '不能' in text:
            solutions.append("检查功能实现逻辑，确保正常工作")
            solutions.append("提供详细的使用说明和示例")
        
        if '界面' in text or 'ui' in text or '设计' in text:
            solutions.append("与UI/UX团队协作改进界面设计")
            solutions.append("收集更多用户界面使用反馈")
        
        if '文档' in text or 'document' in text:
            solutions.append("完善相关功能的文档说明")
            solutions.append("增加使用示例和最佳实践")
        
        if '安装' in text or 'install' in text:
            solutions.append("简化安装流程，提供自动化安装脚本")
            solutions.append("完善安装文档和故障排除指南")
        
        if '版本' in text or 'version' in text:
            solutions.append("检查版本兼容性，提供升级指南")
            solutions.append("建立版本管理和回滚机制")
        
        return solutions
    
    def prioritize_solutions(self, solutions: List[str], feedback: Dict) -> List[Dict]:
        """为解决方案排序并添加优先级"""
        prioritized = []
        
        for i, solution in enumerate(solutions):
            priority_score = self._calculate_solution_priority(solution, feedback)
            
            prioritized.append({
                'solution': solution,
                'priority_score': priority_score,
                'estimated_effort': self._estimate_effort(solution),
                'impact': self._estimate_impact(solution, feedback)
            })
        
        # 按优先级分数排序
        prioritized.sort(key=lambda x: x['priority_score'], reverse=True)
        return prioritized
    
    def _calculate_solution_priority(self, solution: str, feedback: Dict) -> int:
        """计算解决方案优先级分数"""
        score = 50  # 基础分数
        
        # 基于反馈严重程度调整
        severity = feedback.get('severity', '低')
        severity_bonus = {'紧急': 30, '高': 20, '中': 10, '低': 0}
        score += severity_bonus.get(severity, 0)
        
        # 基于解决方案类型调整
        if '立即' in solution or '紧急' in solution:
            score += 20
        elif '优先' in solution or '重要' in solution:
            score += 15
        elif '考虑' in solution or '建议' in solution:
            score += 5
        
        return min(100, score)
    
    def _estimate_effort(self, solution: str) -> str:
        """估算解决方案所需工作量"""
        if any(word in solution for word in ['立即', '紧急', '热修复']):
            return '高'
        elif any(word in solution for word in ['开发', '重构', '设计']):
            return '高'
        elif any(word in solution for word in ['分析', '评估', '测试']):
            return '中'
        elif any(word in solution for word in ['文档', '说明', '记录']):
            return '低'
        else:
            return '中'
    
    def _estimate_impact(self, solution: str, feedback: Dict) -> str:
        """估算解决方案的影响程度"""
        category = feedback.get('category', '其他')
        
        if category in ['功能缺陷', '性能问题']:
            return '高'
        elif category in ['用户体验', '功能请求']:
            return '中'
        else:
            return '低'
    
    def generate_action_plan(self, feedback: Dict) -> Dict:
        """生成完整的行动计划"""
        solutions = self.generate_solution(feedback)
        prioritized_solutions = self.prioritize_solutions(solutions, feedback)
        
        return {
            'feedback_id': feedback.get('id'),
            'category': feedback.get('category'),
            'severity': feedback.get('severity'),
            'priority': feedback.get('priority'),
            'solutions': prioritized_solutions,
            'recommended_assignee': self._suggest_assignee(feedback),
            'estimated_timeline': self._estimate_timeline(feedback),
            'success_metrics': self._define_success_metrics(feedback)
        }
    
    def _suggest_assignee(self, feedback: Dict) -> str:
        """建议负责人"""
        category = feedback.get('category', '其他')
        
        assignee_map = {
            # 功能类
            '功能缺陷': '开发团队',
            '新功能需求': '产品团队',
            '功能改进': '产品团队',
            
            # 性能类
            '响应慢': '技术团队',
            '内存占用': '技术团队',
            'CPU占用': '技术团队',
            '网络问题': '运维团队',
            
            # 界面类
            'UI设计': 'UI/UX团队',
            '交互体验': 'UI/UX团队',
            '可访问性': 'UI/UX团队',
            
            # 兼容性类
            '浏览器兼容': '前端团队',
            '设备兼容': '前端团队',
            '系统兼容': '技术团队',
            
            # 安全类
            '数据泄露': '安全团队',
            '权限问题': '安全团队',
            '恶意攻击': '安全团队'
        }
        
        return assignee_map.get(category, '产品团队')
    
    def _estimate_timeline(self, feedback: Dict) -> str:
        """估算解决时间"""
        severity = feedback.get('severity', '低')
        category = feedback.get('category', '其他')
        
        if severity == '紧急':
            if category in ['数据泄露', '恶意攻击', '权限问题']:
                return '立即处理'
            elif category in ['功能缺陷', '响应慢']:
                return '24小时内'
            else:
                return '48小时内'
        elif severity == '高':
            if category in ['功能缺陷', '响应慢', '内存占用', 'CPU占用']:
                return '1周内'
            elif category in ['新功能需求', '功能改进']:
                return '2-3周内'
            else:
                return '2周内'
        elif severity == '中':
            if category in ['新功能需求']:
                return '1-2个月内'
            else:
                return '1个月内'
        else:
            if category in ['新功能需求']:
                return '下个季度'
            else:
                return '下个版本'
    
    def _define_success_metrics(self, feedback: Dict) -> List[str]:
        """定义成功指标"""
        category = feedback.get('category', '其他')
        
        metrics_map = {
            # 功能类
            '功能缺陷': ['问题复现率为0', '用户投诉减少', '相关测试用例通过', '系统稳定性提升'],
            '新功能需求': ['功能使用率达到预期', '用户满意度提升', '功能稳定性良好', '用户采用率提升'],
            '功能改进': ['用户操作效率提升', '功能使用体验改善', '用户反馈积极', '操作成功率提升'],
            
            # 性能类
            '响应慢': ['响应时间改善50%以上', '用户等待时间减少', '页面加载速度提升', '用户体验评分改善'],
            '内存占用': ['内存使用率降低30%以上', '系统稳定性提升', '内存泄漏问题解决', '长时间运行稳定'],
            'CPU占用': ['CPU使用率降低40%以上', '系统响应性能提升', '资源利用效率改善', '并发处理能力增强'],
            '网络问题': ['网络连接成功率提升', '数据传输稳定性改善', '网络超时问题减少', '用户访问体验提升'],
            
            # 界面类
            'UI设计': ['界面美观度评分提升', '用户视觉体验改善', '设计一致性增强', '品牌形象提升'],
            '交互体验': ['用户操作成功率提升', '交互流程优化', '用户学习成本降低', '操作效率提升'],
            '可访问性': ['可访问性测试通过', '残障用户体验改善', '键盘导航功能完善', '屏幕阅读器兼容'],
            
            # 兼容性类
            '浏览器兼容': ['主流浏览器兼容性测试通过', '跨浏览器问题减少', '用户访问成功率提升', '浏览器覆盖率增加'],
            '设备兼容': ['多设备适配测试通过', '移动端体验改善', '响应式设计完善', '设备覆盖率提升'],
            '系统兼容': ['多系统兼容性测试通过', '系统特定问题解决', '平台支持范围扩大', '用户系统覆盖率提升'],
            
            # 安全类
            '数据泄露': ['安全漏洞修复验证', '数据保护措施完善', '安全审计通过', '用户数据安全保障'],
            '权限问题': ['权限控制机制完善', '访问控制测试通过', '权限管理流程优化', '安全合规性提升'],
            '恶意攻击': ['安全防护能力增强', '攻击检测机制完善', '系统安全性提升', '安全事件响应能力改善']
        }
        
        return metrics_map.get(category, ['问题解决确认', '用户满意度提升', '相关反馈减少', '系统稳定性改善'])
