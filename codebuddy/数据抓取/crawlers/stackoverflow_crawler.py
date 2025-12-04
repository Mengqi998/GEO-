import requests
from typing import List, Dict
from datetime import datetime, timedelta
from loguru import logger
from .base_crawler import BaseCrawler

class StackOverflowCrawler(BaseCrawler):
    """StackOverflow爬虫"""
    
    def __init__(self, config: Dict):
        super().__init__(config)
        self.tags = config.get('tags', ['comate'])
        self.api_key = config.get('STACKOVERFLOW_API_KEY', '')
        self.base_url = 'https://api.stackexchange.com/2.3'
        
    def crawl(self) -> List[Dict]:
        """抓取StackOverflow问题"""
        try:
            all_questions = []
            
            for tag in self.tags:
                questions = self._search_questions(tag)
                all_questions.extend(questions)
                self.random_delay()
            
            return all_questions
            
        except Exception as e:
            logger.error(f"StackOverflow抓取失败: {e}")
            return []
    
    def _search_questions(self, tag: str) -> List[Dict]:
        """搜索问题"""
        questions = []
        
        # 搜索最近的问题
        url = f'{self.base_url}/questions'
        params = {
            'order': 'desc',
            'sort': 'creation',
            'tagged': tag,
            'site': 'stackoverflow',
            'pagesize': 50,
            'filter': 'withbody'
        }
        
        if self.api_key:
            params['key'] = self.api_key
        
        try:
            response = self.get_page(url, params=params)
            data = response.json()
            
            if 'items' not in data:
                return questions
            
            for question in data['items']:
                # 检查是否包含问题相关内容
                full_text = f"{question['title']} {question.get('body', '')}"
                if self.is_negative_content(full_text) or self._is_problem_question(question):
                    processed_question = self._process_question(question)
                    if processed_question:
                        questions.append(processed_question)
            
            logger.info(f"从StackOverflow标签 '{tag}' 抓取到 {len(questions)} 个问题")
            
        except Exception as e:
            logger.error(f"StackOverflow搜索失败: {e}")
        
        return questions
    
    def _is_problem_question(self, question: Dict) -> bool:
        """判断是否为问题相关的提问"""
        problem_indicators = [
            'error', 'bug', 'issue', 'problem', 'crash', 'fail', 'broken',
            'not working', 'doesnt work', 'help', 'fix', 'solve',
            '错误', '问题', '故障', '崩溃', '失败', '不工作', '求助', '修复'
        ]
        
        title = question['title'].lower()
        body = question.get('body', '').lower()
        tags = [tag.lower() for tag in question.get('tags', [])]
        
        # 检查标题、内容和标签
        text_to_check = f"{title} {body} {' '.join(tags)}"
        return any(indicator in text_to_check for indicator in problem_indicators)
    
    def _process_question(self, question: Dict) -> Dict:
        """处理问题数据"""
        return {
            'platform': 'stackoverflow',
            'source_url': question['link'],
            'title': question['title'],
            'content': self.clean_text(question.get('body', '')),
            'author': question['owner'].get('display_name', 'Unknown'),
            'created_at': datetime.fromtimestamp(question['creation_date']).isoformat(),
            'raw_data': {
                'question_id': question['question_id'],
                'score': question['score'],
                'view_count': question['view_count'],
                'answer_count': question['answer_count'],
                'tags': question.get('tags', []),
                'is_answered': question['is_answered'],
                'accepted_answer_id': question.get('accepted_answer_id'),
                'owner_reputation': question['owner'].get('reputation', 0)
            }
        }