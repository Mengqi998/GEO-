from flask import Flask, jsonify, request, render_template
from flask_cors import CORS
from datetime import datetime, timedelta
import json
from loguru import logger

from database.models import DatabaseManager
from analysis.text_analyzer import TextAnalyzer
from analysis.solution_generator import SolutionGenerator

app = Flask(__name__)
CORS(app)

# 初始化组件
db = DatabaseManager()
text_analyzer = TextAnalyzer()
solution_generator = SolutionGenerator()

@app.route('/')
def index():
    """主页面"""
    return render_template('dashboard.html')

@app.route('/api/feedback', methods=['GET'])
def get_feedback():
    """获取反馈列表"""
    try:
        status = request.args.get('status', 'pending')
        category = request.args.get('category')
        severity = request.args.get('severity')
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 20))
        
        # 构建查询条件
        conditions = ['status = ?']
        params = [status]
        
        if category:
            conditions.append('category = ?')
            params.append(category)
        
        if severity:
            conditions.append('severity = ?')
            params.append(severity)
        
        # 分页查询
        offset = (page - 1) * per_page
        where_clause = ' AND '.join(conditions)
        
        conn = db.get_connection()
        cursor = conn.cursor()
        
        # 获取总数
        cursor.execute(f'''
            SELECT COUNT(*) FROM feedback WHERE {where_clause}
        ''', params)
        total = cursor.fetchone()[0]
        
        # 获取数据
        cursor.execute(f'''
            SELECT * FROM feedback WHERE {where_clause}
            ORDER BY priority DESC, created_at DESC
            LIMIT ? OFFSET ?
        ''', params + [per_page, offset])
        
        columns = [description[0] for description in cursor.description]
        feedback_list = []
        
        for row in cursor.fetchall():
            feedback = dict(zip(columns, row))
            feedback['tags'] = json.loads(feedback['tags'] or '[]')
            feedback['raw_data'] = json.loads(feedback['raw_data'] or '{}')
            feedback_list.append(feedback)
        
        conn.close()
        
        return jsonify({
            'success': True,
            'data': feedback_list,
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': total,
                'pages': (total + per_page - 1) // per_page
            }
        })
        
    except Exception as e:
        logger.error(f"获取反馈列表失败: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/feedback/<int:feedback_id>', methods=['GET'])
def get_feedback_detail(feedback_id):
    """获取反馈详情"""
    try:
        conn = db.get_connection()
        cursor = conn.cursor()
        
        # 获取反馈详情
        cursor.execute('SELECT * FROM feedback WHERE id = ?', (feedback_id,))
        row = cursor.fetchone()
        
        if not row:
            return jsonify({'success': False, 'error': '反馈不存在'}), 404
        
        columns = [description[0] for description in cursor.description]
        feedback = dict(zip(columns, row))
        feedback['tags'] = json.loads(feedback['tags'] or '[]')
        feedback['raw_data'] = json.loads(feedback['raw_data'] or '{}')
        
        # 获取解决方案
        cursor.execute('''
            SELECT * FROM solutions WHERE feedback_id = ?
            ORDER BY created_at DESC
        ''', (feedback_id,))
        
        solution_columns = [description[0] for description in cursor.description]
        solutions = []
        for solution_row in cursor.fetchall():
            solution = dict(zip(solution_columns, solution_row))
            solutions.append(solution)
        
        feedback['solutions'] = solutions
        conn.close()
        
        return jsonify({
            'success': True,
            'data': feedback
        })
        
    except Exception as e:
        logger.error(f"获取反馈详情失败: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/feedback/<int:feedback_id>/status', methods=['PUT'])
def update_feedback_status(feedback_id):
    """更新反馈状态"""
    try:
        data = request.get_json()
        new_status = data.get('status')
        
        if new_status not in ['pending', 'in_progress', 'resolved', 'closed']:
            return jsonify({'success': False, 'error': '无效的状态'}), 400
        
        db.update_feedback_status(feedback_id, new_status)
        
        return jsonify({
            'success': True,
            'message': '状态更新成功'
        })
        
    except Exception as e:
        logger.error(f"更新反馈状态失败: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/feedback/<int:feedback_id>/solution', methods=['POST'])
def add_solution(feedback_id):
    """添加解决方案"""
    try:
        data = request.get_json()
        solution_text = data.get('solution_text')
        assignee = data.get('assignee', '')
        
        if not solution_text:
            return jsonify({'success': False, 'error': '解决方案内容不能为空'}), 400
        
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO solutions (feedback_id, solution_text, assignee)
            VALUES (?, ?, ?)
        ''', (feedback_id, solution_text, assignee))
        
        solution_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return jsonify({
            'success': True,
            'data': {'id': solution_id},
            'message': '解决方案添加成功'
        })
        
    except Exception as e:
        logger.error(f"添加解决方案失败: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/statistics', methods=['GET'])
def get_statistics():
    """获取统计数据"""
    try:
        days = int(request.args.get('days', 30))
        stats = db.get_statistics(days)
        
        # 获取趋势数据
        conn = db.get_connection()
        cursor = conn.cursor()
        
        # 按日期统计
        cursor.execute('''
            SELECT DATE(created_at) as date, COUNT(*) as count
            FROM feedback 
            WHERE created_at >= datetime('now', '-{} days')
            GROUP BY DATE(created_at)
            ORDER BY date
        '''.format(days))
        
        daily_stats = cursor.fetchall()
        
        # 按状态统计
        cursor.execute('''
            SELECT status, COUNT(*) as count
            FROM feedback 
            WHERE created_at >= datetime('now', '-{} days')
            GROUP BY status
        '''.format(days))
        
        status_stats = cursor.fetchall()
        
        # 按严重程度统计
        cursor.execute('''
            SELECT severity, COUNT(*) as count
            FROM feedback 
            WHERE created_at >= datetime('now', '-{} days')
            GROUP BY severity
        '''.format(days))
        
        severity_stats = cursor.fetchall()
        
        conn.close()
        
        return jsonify({
            'success': True,
            'data': {
                'platform_stats': stats['platform_stats'],
                'category_stats': stats['category_stats'],
                'daily_stats': daily_stats,
                'status_stats': status_stats,
                'severity_stats': severity_stats
            }
        })
        
    except Exception as e:
        logger.error(f"获取统计数据失败: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/analyze', methods=['POST'])
def analyze_text():
    """分析文本接口"""
    try:
        data = request.get_json()
        text = data.get('text', '')
        title = data.get('title', '')
        
        if not text:
            return jsonify({'success': False, 'error': '文本内容不能为空'}), 400
        
        # 执行文本分析
        analysis = text_analyzer.analyze_text(text, title)
        
        # 生成解决方案建议
        mock_feedback = {
            'content': text,
            'title': title,
            'category': analysis['category'],
            'severity': analysis['severity'],
            'priority': analysis['priority']
        }
        
        solutions = solution_generator.generate_solution(mock_feedback)
        
        return jsonify({
            'success': True,
            'data': {
                'analysis': analysis,
                'solutions': solutions
            }
        })
        
    except Exception as e:
        logger.error(f"文本分析失败: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/dashboard', methods=['GET'])
def get_dashboard_data():
    """获取仪表板数据"""
    try:
        conn = db.get_connection()
        cursor = conn.cursor()
        
        # 总体统计
        cursor.execute('SELECT COUNT(*) FROM feedback')
        total_feedback = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM feedback WHERE status = "pending"')
        pending_count = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM feedback WHERE severity = "紧急"')
        urgent_count = cursor.fetchone()[0]
        
        cursor.execute('''
            SELECT AVG(sentiment_score) FROM feedback 
            WHERE created_at >= datetime('now', '-7 days')
        ''')
        avg_sentiment = cursor.fetchone()[0] or 0
        
        # 最近活动
        cursor.execute('''
            SELECT title, category, severity, created_at
            FROM feedback 
            ORDER BY created_at DESC 
            LIMIT 10
        ''')
        
        recent_feedback = []
        for row in cursor.fetchall():
            recent_feedback.append({
                'title': row[0],
                'category': row[1],
                'severity': row[2],
                'created_at': row[3]
            })
        
        conn.close()
        
        return jsonify({
            'success': True,
            'data': {
                'summary': {
                    'total_feedback': total_feedback,
                    'pending_count': pending_count,
                    'urgent_count': urgent_count,
                    'avg_sentiment': round(avg_sentiment, 2)
                },
                'recent_feedback': recent_feedback
            }
        })
        
    except Exception as e:
        logger.error(f"获取仪表板数据失败: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)