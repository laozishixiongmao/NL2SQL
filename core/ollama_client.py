"""
Ollama客户端模块
"""

import os
import requests
import json
from typing import Dict, List, Any, Optional
from config.ollama_config import ollama_config

class OllamaClient:
    """Ollama客户端类"""
    
    def __init__(self, config=None):
        self.config = config or ollama_config
        self.base_url = self.config.host
    
    def generate(self, prompt: str, system_prompt: Optional[str] = None) -> Dict[str, Any]:
        """
        生成文本
        
        Args:
            prompt: 用户提示词
            system_prompt: 系统提示词
            
        Returns:
            生成结果
        """
        url = f"{self.base_url}/api/generate"
        
        payload = {
            "model": self.config.model,
            "prompt": prompt,
            "system": system_prompt,
            "options": {
                "temperature": self.config.temperature,
                "num_predict": self.config.max_tokens
            },
            "stream": False
        }
        
        try:
            response = requests.post(
                url, 
                json=payload, 
                timeout=self.config.timeout
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            raise Exception(f"Ollama请求失败: {e}")
    
    def chat(self, messages: List[Dict[str, str]]) -> Dict[str, Any]:
        """
        聊天模式生成
        
        Args:
            messages: 消息列表
            
        Returns:
            生成结果
        """
        url = f"{self.base_url}/api/chat"
        
        payload = {
            "model": self.config.model,
            "messages": messages,
            "options": {
                "temperature": self.config.temperature,
                "num_predict": self.config.max_tokens
            },
            "stream": False
        }
        
        try:
            response = requests.post(
                url, 
                json=payload, 
                timeout=self.config.timeout
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            raise Exception(f"Ollama聊天请求失败: {e}")
    
    def list_models(self) -> List[Dict[str, Any]]:
        """获取可用模型列表"""
        url = f"{self.base_url}/api/tags"
        
        try:
            response = requests.get(url, timeout=self.config.timeout)
            response.raise_for_status()
            data = response.json()
            return data.get('models', [])
        except requests.exceptions.RequestException as e:
            raise Exception(f"获取模型列表失败: {e}")
    
    def health_check(self) -> bool:
        """检查Ollama服务健康状态"""
        try:
            self.list_models()
            return True
        except:
            return False


class SQLGeneratorClient(OllamaClient):
    """SQL生成专用客户端"""
    
    def __init__(self, config=None):
        super().__init__(config)
        # 使用环境变量配置的模型，如果没有则使用默认模型
        # 如果SQL_MODEL未设置，则使用主配置中的模型
        sql_model = os.getenv('SQL_MODEL')
        if sql_model:
            self.config.model = sql_model
    
    def generate_sql(self, user_query: str, schema_info: Dict, template_type: str = 'basic') -> str:
        """
        生成SQL查询
        
        Args:
            user_query: 用户查询
            schema_info: 数据库schema信息
            template_type: 提示词模板类型 ('basic', 'structured', 'few_shot', 'rag')
            
        Returns:
            生成的SQL语句
        """
        prompt = self._build_sql_prompt(user_query, schema_info, template_type)
        
        # 使用chat端点替代generate端点，避免404错误
        messages = [
            {
                "role": "system",
                "content": "你是一个专业的SQL生成助手。根据用户的问题和数据库schema生成准确的SQL查询。要求：1. 只生成SQL语句，不要解释；2. 使用正确的表名和字段名；3. 包含适当的WHERE条件；4. 考虑性能优化"
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
        
        response = self.chat(messages)
        return response.get('message', {}).get('content', '').strip()
    
    def _build_sql_prompt(self, user_query: str, schema_info: Dict, template_type: str = 'basic') -> str:
        """构建SQL生成提示词"""
        schema_text = self._format_schema(schema_info)
        
        # 根据模板类型构建不同的提示词
        templates = {
            'basic': f"""数据库Schema:
{schema_text}

用户问题: {user_query}

请生成SQL查询语句:
""",
            'structured': f"""你是专业的SQL生成助手。
请严格按照以下步骤生成SQL查询语句：

1. 分析用户问题的需求
2. 根据数据库Schema确定涉及的表和字段
3. 构建正确的SQL语句
4. 确保语法正确

数据库Schema:
{schema_text}

用户问题: {user_query}

SQL查询语句（仅输出SQL，不要解释）:
""",
            'few_shot': f"""你是专业的SQL生成助手。
以下是几个示例，按照相同的格式回答：

示例1:
问题: 列出所有球员的名字
SQL: SELECT player_name FROM players;

示例2:
问题: 查找年龄大于30岁的球员
SQL: SELECT * FROM players WHERE age > 30;

示例3:
问题: 统计每个球队的球员数量
SQL: SELECT team, COUNT(*) FROM players GROUP BY team;

现在请根据以下Schema回答问题：

数据库Schema:
{schema_text}

用户问题: {user_query}

SQL查询语句（仅输出SQL，不要解释）:
""",
            'rag': f"""你是专业的SQL生成助手。
请根据提供的数据库Schema和相关信息，生成准确的SQL查询语句。

重要要求：
1. 严格使用Schema中存在的表名和字段名
2. 只输出SQL语句，不要任何解释
3. 确保语法正确
4. 考虑查询性能

数据库Schema:
{schema_text}

用户问题: {user_query}

请生成相应的SQL查询语句:
"""
        }
        
        return templates.get(template_type, templates['basic'])
    
    def _format_schema(self, schema_info: Dict) -> str:
        """格式化schema信息"""
        schema_text = ""
        for table_name, table_info in schema_info.items():
            schema_text += f"表: {table_name}\n"
            if 'columns' in table_info:
                schema_text += "  字段: " + ", ".join(table_info['columns']) + "\n"
            if 'primary_keys' in table_info:
                schema_text += f"  主键: {table_info['primary_keys']}\n"
            schema_text += "\n"
        
        return schema_text.strip()
    
    def update_config(self, config: Dict[str, Any]):
        """更新客户端配置"""
        if hasattr(self, 'config'):
            for key, value in config.items():
                if hasattr(self.config, key):
                    setattr(self.config, key, value)
                else:
                    # 如果配置项不存在于config对象中，尝试直接设置
                    pass