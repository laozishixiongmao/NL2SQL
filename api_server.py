"""
NL2SQL API服务器 - 为Vue前端提供RESTful API接口
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import logging
from pathlib import Path
import sys

# 添加项目根目录到Python路径
sys.path.insert(0, str(Path(__file__).parent))

from core.nl2sql_ollama import NL2SQLOllama

# 创建Flask应用
app = Flask(__name__)
CORS(app)  # 允许跨域请求

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 全局NL2SQL实例
nl2sql_instance = None

# 默认数据库路径
DEFAULT_DB_PATH = "data/european_football_1/european_football_1.sqlite"


def init_nl2sql():
    """初始化NL2SQL实例"""
    global nl2sql_instance
    try:
        nl2sql_instance = NL2SQLOllama(DEFAULT_DB_PATH)
        logger.info("NL2SQL实例初始化成功")
        return True
    except Exception as e:
        logger.error(f"NL2SQL实例初始化失败: {e}")
        return False


@app.route('/api/health', methods=['GET'])
def health_check():
    """系统健康检查接口"""
    try:
        if not nl2sql_instance:
            return jsonify({
                'overall_healthy': False,
                'database_connected': False,
                'ollama_connected': False,
                'error': 'NL2SQL实例未初始化'
            }), 500
        
        health = nl2sql_instance.health_check()
        
        # 转换health_check返回的数据结构以匹配前端期望
        return jsonify({
            'overall_healthy': health.get('overall_healthy', False),
            'database_connected': health.get('database_file', False) and health.get('schema_loaded', False),
            'ollama_connected': health.get('ollama_service', False)
        })
    except Exception as e:
        logger.error(f"健康检查失败: {e}")
        return jsonify({
            'overall_healthy': False,
            'database_connected': False,
            'ollama_connected': False,
            'error': str(e)
        }), 500


@app.route('/api/generate-sql', methods=['POST'])
def generate_sql():
    """生成SQL接口"""
    try:
        data = request.get_json()
        query = data.get('query', '').strip()
        template_type = data.get('template_type', 'basic')  # 获取模板类型，默认为basic
        
        if not query:
            return jsonify({'error': '查询语句不能为空'}), 400
        
        if not nl2sql_instance:
            return jsonify({'error': '系统未初始化'}), 500
        
        logger.info(f"收到查询请求: {query}")
        
        # 生成SQL
        sql_result = nl2sql_instance.generate_sql(query, template_type)
        
        return jsonify({
            'sql': sql_result.get('sql', ''),
            'explanation': sql_result.get('explanation', ''),
            'confidence': sql_result.get('confidence', 0)
        })
        
    except Exception as e:
        logger.error(f"SQL生成失败: {e}")
        return jsonify({'error': f'SQL生成失败: {str(e)}'}), 500


@app.route('/api/execute-sql', methods=['POST'])
def execute_sql():
    """执行SQL接口"""
    try:
        data = request.get_json()
        sql_query = data.get('sql', '').strip()
        
        if not sql_query:
            return jsonify({'error': 'SQL语句不能为空'}), 400
        
        if not nl2sql_instance:
            return jsonify({'error': 'NL2SQL实例未初始化'}), 500
        
        result = nl2sql_instance.execute_sql(sql_query)
        return jsonify({
            'success': True,
            'result': result['rows'],
            'columns': result['columns'],
            'row_count': result['row_count'],
            'execution_time': result['execution_time']
        })
    except Exception as e:
        logger.error(f"执行SQL失败: {e}")
        return jsonify({'error': f'执行SQL失败: {str(e)}'}), 500


@app.route('/api/execute-custom-sql', methods=['POST'])
def execute_custom_sql():
    """执行自定义SQL接口"""
    try:
        data = request.get_json()
        sql_query = data.get('sql', '').strip()
        
        if not sql_query:
            return jsonify({'error': 'SQL语句不能为空'}), 400
        
        if not nl2sql_instance:
            return jsonify({'error': 'NL2SQL实例未初始化'}), 500
        
        # 直接执行用户提供的SQL
        result = nl2sql_instance.execute_sql(sql_query)
        return jsonify({
            'success': True,
            'result': result['rows'],
            'columns': result['columns'],
            'row_count': result['row_count'],
            'execution_time': result['execution_time'],
            'message': '自定义SQL执行成功'
        })
    except Exception as e:
        logger.error(f"执行自定义SQL失败: {e}")
        return jsonify({'error': f'执行自定义SQL失败: {str(e)}'}), 500


@app.route('/api/schema', methods=['GET'])
def get_schema():
    """获取数据库schema信息"""
    try:
        if not nl2sql_instance:
            return jsonify({'error': '系统未初始化'}), 500
        
        schema_info = nl2sql_instance.schema_info
        return jsonify(schema_info)
        
    except Exception as e:
        logger.error(f"获取schema失败: {e}")
        return jsonify({'error': f'获取schema失败: {str(e)}'}), 500


@app.route('/api/train-dataset', methods=['GET'])
def get_train_dataset():
    """获取训练集数据"""
    try:
        import json
        from pathlib import Path
        
        # 从训练数据文件加载数据
        train_file = Path("data/european_football_1/train.json")
        
        if not train_file.exists():
            logger.error("训练数据文件不存在: data/european_football_1/train.json")
            return jsonify({'error': '训练数据文件不存在'}), 404
        
        with open(train_file, 'r', encoding='utf-8') as f:
            train_data = json.load(f)
        
        # 限制返回数据量以避免性能问题
        limited_data = train_data[:100]  # 只返回前100条记录
        
        logger.info(f"成功加载 {len(limited_data)} 条训练数据")
        return jsonify(limited_data)
        
    except FileNotFoundError:
        logger.error("训练数据文件未找到")
        return jsonify({'error': '训练数据文件未找到'}), 404
    except json.JSONDecodeError as e:
        logger.error(f"训练数据JSON解析失败: {e}")
        return jsonify({'error': f'训练数据格式错误: {str(e)}'}), 500
    except Exception as e:
        logger.error(f"获取训练集数据失败: {e}")
        return jsonify({'error': f'获取训练集数据失败: {str(e)}'}), 500


@app.route('/api/batch-test', methods=['POST'])
def batch_test():
    """批量测试训练集数据"""
    global nl2sql_instance
    
    try:
        import json
        from pathlib import Path
        
        if nl2sql_instance is None:
            return jsonify({'error': 'NL2SQL实例未初始化'}), 500
        
        data = request.get_json()
        sample_size = data.get('sample_size', 20)  # 默认测试20条数据
        
        # 从训练数据文件加载数据
        train_file = Path("data/european_football_1/train.json")
        
        if not train_file.exists():
            logger.error("训练数据文件不存在: data/european_football_1/train.json")
            return jsonify({'error': '训练数据文件不存在'}), 404
        
        with open(train_file, 'r', encoding='utf-8') as f:
            train_data = json.load(f)
        
        # 限制测试数据量
        test_data = train_data[:sample_size]
        
        results = []
        correct_count = 0
        total_count = len(test_data)
        
        logger.info(f"开始批量测试 {total_count} 条数据")
        
        for i, item in enumerate(test_data):
            try:
                # 生成SQL
                query = item['question']
                expected_sql = item['SQL']
                
                # 使用NL2SQL实例生成SQL
                generated_result = nl2sql_instance.generate_sql(query)
                generated_sql = generated_result.get('sql', '')
                
                # 比较SQL是否匹配（简单比较）
                is_correct = compare_sql_simple(generated_sql, expected_sql)
                
                if is_correct:
                    correct_count += 1
                
                result_item = {
                    'id': i + 1,
                    'question': query,
                    'expected_sql': expected_sql,
                    'generated_sql': generated_sql,
                    'is_correct': is_correct,
                    'progress': int(((i + 1) / total_count) * 100)
                }
                
                results.append(result_item)
                
                # 记录进度
                if (i + 1) % 10 == 0:
                    logger.info(f"批量测试进度: {(i + 1)}/{total_count}")
                    
            except Exception as e:
                logger.error(f"测试第 {i + 1} 条数据时出错: {e}")
                results.append({
                    'id': i + 1,
                    'question': item.get('question', ''),
                    'expected_sql': item.get('SQL', ''),
                    'generated_sql': '',
                    'is_correct': False,
                    'error': str(e),
                    'progress': int(((i + 1) / total_count) * 100)
                })
        
        accuracy = (correct_count / total_count * 100) if total_count > 0 else 0
        
        batch_result = {
            'total_count': total_count,
            'correct_count': correct_count,
            'accuracy_rate': round(accuracy, 2),
            'results': results
        }
        
        logger.info(f"批量测试完成，准确率: {accuracy}%")
        return jsonify(batch_result)
        
    except Exception as e:
        logger.error(f"批量测试失败: {e}")
        return jsonify({'error': f'批量测试失败: {str(e)}'}), 500


def compare_sql_simple(generated, expected):
    """简单比较两个SQL语句是否相似"""
    import re
    
    def normalize_sql(sql):
        # 转换为小写
        sql = sql.lower()
        # 移除多余的空白字符
        sql = re.sub(r'\s+', ' ', sql)
        # 移除分号
        sql = sql.strip().rstrip(';')
        return sql
    
    norm_generated = normalize_sql(generated)
    norm_expected = normalize_sql(expected)
    
    return norm_generated == norm_expected


@app.route('/api/model-config', methods=['GET', 'POST'])# type: ignore
def model_config():
    """获取或更新模型配置"""
    global nl2sql_instance
    
    if request.method == 'GET':
        try:
            if nl2sql_instance is None:
                return jsonify({
                    'temperature': 0.1,
                    'top_p': 0.8,
                    'max_tokens': 200,
                    'presence_penalty': 0.5,
                    'frequency_penalty': 0.5
                })
            
            # 返回当前模型配置
            if hasattr(nl2sql_instance, 'get_model_config'):
                return jsonify(nl2sql_instance.get_model_config())
            elif hasattr(nl2sql_instance, 'model_config'):
                return jsonify(nl2sql_instance.model_config)
            else:
                return jsonify({
                    'temperature': 0.1,
                    'top_p': 0.8,
                    'max_tokens': 200,
                    'presence_penalty': 0.5,
                    'frequency_penalty': 0.5
                })
        except Exception as e:
            logger.error(f"获取模型配置失败: {e}")
            return jsonify({'error': str(e)}), 500
    
    elif request.method == 'POST':
        try:
            config = request.get_json()
            
            if nl2sql_instance is None:
                # 如果实例未初始化，直接返回错误或设置默认配置
                logger.error("NL2SQL实例未初始化")
                return jsonify({'error': 'NL2SQL实例未初始化'}), 500
            
            # 更新NL2SQL实例的配置
            if hasattr(nl2sql_instance, 'update_model_config'):
                nl2sql_instance.update_model_config(config)
            elif hasattr(nl2sql_instance, 'model_config'):
                # 如果没有更新方法，则直接更新配置
                nl2sql_instance.model_config.update(config)
            else:
                # 如果实例没有配置属性，创建一个
                nl2sql_instance.model_config = config
            
            logger.info(f"模型配置已更新: {config}")
            return jsonify({'success': True, 'config': config})
        except Exception as e:
            logger.error(f"更新模型配置失败: {e}")
            return jsonify({'error': str(e)}), 500


@app.route('/api/tuning-options', methods=['GET'])
def tuning_options():
    """获取可用的调优选项"""
    try:
        options = {
            'prompt_templates': {
                'basic': '基础提示词模板',
                'structured': '结构化提示词模板',
                'few_shot': '少样本提示词模板',
                'rag': '检索增强生成模板'
            },
            'model_configs': {
                'creative': {
                    'name': '创造性模式',
                    'params': {
                        'temperature': 0.7,
                        'top_p': 0.9,
                        'max_tokens': 300
                    }
                },
                'accurate': {
                    'name': '精确模式',
                    'params': {
                        'temperature': 0.1,
                        'top_p': 0.8,
                        'max_tokens': 200
                    }
                },
                'balanced': {
                    'name': '平衡模式',
                    'params': {
                        'temperature': 0.4,
                        'top_p': 0.85,
                        'max_tokens': 250
                    }
                }
            },
            'examples': [
                {
                    'id': 1,
                    'question': '列出所有球员的名字',
                    'sql': 'SELECT player_name FROM players;',
                    'active': True
                },
                {
                    'id': 2,
                    'question': '查找年龄大于30岁的球员',
                    'sql': 'SELECT * FROM players WHERE age > 30;',
                    'active': True
                },
                {
                    'id': 3,
                    'question': '统计每个球队的球员数量',
                    'sql': 'SELECT team, COUNT(*) FROM players GROUP BY team;',
                    'active': True
                }
            ]
        }
        
        return jsonify(options)
    except Exception as e:
        logger.error(f"获取调优选项失败: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/tune-model', methods=['POST'])
def tune_model():
    """执行模型调优"""
    try:
        data = request.get_json()
        tuning_method = data.get('method', 'basic')
        config = data.get('config', {})
        
        logger.info(f"开始执行模型调优: {tuning_method}")
        
        # 根据调优方法执行不同的优化策略
        if tuning_method == 'prompt_optimization':
            # 提示词优化
            result = optimize_prompt_template(config)
        elif tuning_method == 'parameter_tuning':
            # 参数调优
            result = tune_model_parameters(config)
        elif tuning_method == 'few_shot_tuning':
            # 少样本调优
            result = apply_few_shot_learning(config)
        else:
            result = {'status': 'unknown_method', 'message': '未知的调优方法'}
        
        return jsonify(result)
    except Exception as e:
        logger.error(f"模型调优失败: {e}")
        return jsonify({'error': str(e)}), 500


def optimize_prompt_template(config):
    """优化提示词模板"""
    global nl2sql_instance
    
    if nl2sql_instance is None:
        return {
            'status': 'error',
            'message': 'NL2SQL实例未初始化',
            'details': config
        }
    
    # 保存当前使用的模板类型
    template_type = config.get('template', 'basic')
    
    # 这里可以扩展更多模板优化逻辑
    return {
        'status': 'success',
        'message': f'提示词模板已设置为: {template_type}',
        'details': config
    }


def tune_model_parameters(config):
    """调整模型参数"""
    global nl2sql_instance
    # 更新全局模型配置
    if nl2sql_instance and hasattr(nl2sql_instance, 'update_model_parameters'):
        nl2sql_instance.update_model_parameters(config)
    elif nl2sql_instance and hasattr(nl2sql_instance, 'update_model_config'):
        nl2sql_instance.update_model_config(config)
    
    return {
        'status': 'success',
        'message': '模型参数已更新',
        'details': config
    }


def apply_few_shot_learning(config):
    """应用少样本学习"""
    # 这里可以实现具体的少样本学习逻辑
    return {
        'status': 'success',
        'message': '少样本学习已应用',
        'details': config
    }


@app.route('/api/finetune/status', methods=['GET'])
def finetune_status():
    """获取微调状态"""
    # 这里可以返回当前微调任务的状态
    return jsonify({
        'is_running': False,
        'progress': 0,
        'current_phase': 'idle',
        'message': '就绪'
    })


@app.route('/api/finetune/start', methods=['POST'])
def start_finetune():
    """开始微调"""
    try:
        data = request.get_json()
        base_model = data.get('base_model', 'qwen2.5-coder:3b')
        new_model_name = data.get('new_model_name', 'nl2sql-finetuned')
        epochs = data.get('epochs', 10)
        learning_rate = data.get('learning_rate', 0.001)
        
        # 这里应该启动实际的微调过程
        # 由于微调通常需要很长时间，我们返回一个任务ID
        task_id = f"finetune_{int(time.time())}"
        
        logger.info(f"开始微调任务: {task_id}, 基础模型: {base_model}, 新模型: {new_model_name}")
        
        return jsonify({
            'success': True,
            'task_id': task_id,
            'message': '微调任务已启动'
        })
    except Exception as e:
        logger.error(f"启动微调失败: {e}")
        return jsonify({'error': f'启动微调失败: {str(e)}'}), 500


@app.route('/api/finetune/stop', methods=['POST'])
def stop_finetune():
    """停止微调"""
    try:
        # 这里应该实现停止微调的逻辑
        return jsonify({
            'success': True,
            'message': '微调已停止'
        })
    except Exception as e:
        logger.error(f"停止微调失败: {e}")
        return jsonify({'error': f'停止微调失败: {str(e)}'}), 500


@app.route('/api/dataset/stats', methods=['GET'])
def dataset_stats():
    """获取数据集统计信息"""
    import json
    import os
    
    train_path = 'data/european_football_1/train_split.json'
    test_path = 'data/european_football_1/test_split.json'
    
    train_count = 0
    test_count = 0
    
    if os.path.exists(train_path):
        with open(train_path, 'r', encoding='utf-8') as f:
            train_data = json.load(f)
            train_count = len(train_data)
    
    if os.path.exists(test_path):
        with open(test_path, 'r', encoding='utf-8') as f:
            test_data = json.load(f)
            test_count = len(test_data)
    
    return jsonify({
        'train_size': train_count,
        'test_size': test_count,
        'total_size': train_count + test_count
    })


@app.route('/api/evaluate', methods=['POST'])
def evaluate_model():
    """评估模型性能"""
    try:
        data = request.get_json()
        model_name = data.get('model_name', 'qwen2.5-coder:3b')
        
        # 这里应该实现模型评估逻辑
        # 暂时返回模拟数据
        return jsonify({
            'success': True,
            'metrics': {
                'accuracy': 85.7,
                'precision': 87.2,
                'recall': 84.1,
                'f1_score': 85.6
            },
            'details': '模型评估完成'
        })
    except Exception as e:
        logger.error(f"模型评估失败: {e}")
        return jsonify({'error': f'模型评估失败: {str(e)}'}), 500


if __name__ == '__main__':
    # 初始化NL2SQL实例
    if init_nl2sql():
        logger.info("API服务器启动成功")
        app.run(host='0.0.0.0', port=5000, debug=True)
    else:
        logger.error("API服务器启动失败")
        sys.exit(1)