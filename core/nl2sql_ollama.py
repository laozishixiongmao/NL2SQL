"""
基于Ollama的NL2SQL主类
"""

import logging
import sqlite3
from typing import Dict, List, Any, Optional
from pathlib import Path

from core.ollama_client import SQLGeneratorClient
from core.schema_extractor import SchemaExtractor
from utils.sql_executor import execute_sql_query


class NL2SQLOllama:
    """基于Ollama的NL2SQL转换器"""
    
    def __init__(self, db_path: str, ollama_config=None):
        """
        初始化NL2SQL转换器
        
        Args:
            db_path: 数据库文件路径
            ollama_config: Ollama配置
        """
        self.db_path = Path(db_path)
        
        # 初始化默认模型配置
        self.model_config = {
            'temperature': 0.1,
            'top_p': 0.8,
            'max_tokens': 200,
            'presence_penalty': 0.5,
            'frequency_penalty': 0.5
        }
        
        # 初始化组件
        self.schema_extractor = SchemaExtractor(db_path)
        self.ollama_client = SQLGeneratorClient(ollama_config)
        
        # 加载schema信息
        self.schema_info = self._load_schema()
        
        # 配置日志
        self.logger = logging.getLogger(__name__)
    
    def _load_schema(self) -> Dict[str, Any]:
        """加载数据库schema信息"""
        try:
            # 首先尝试从JSON文件加载（bird数据集格式）
            json_path = self.db_path.parent / 'table.json'
            if json_path.exists():
                print(f"[DEBUG] 找到JSON文件: {json_path}")
                schema = self.schema_extractor.load_schema_from_json(str(json_path))
                print(f"[DEBUG] 从JSON加载schema: {len(schema)} 个表")
                return schema
            else:
                print(f"[DEBUG] JSON文件不存在: {json_path}")
            
            # 如果JSON文件不存在，直接从数据库提取
            print("[DEBUG] 从数据库提取schema...")
            schema = self.schema_extractor.extract_schema()
            print(f"[DEBUG] 从数据库提取schema: {len(schema)} 个表")
            return schema
            
        except Exception as e:
            self.logger.error(f"加载schema信息失败: {e}")
            print(f"[ERROR] Schema加载失败: {e}")
            return {}
    
    def convert(self, user_query: str, template_type: str = 'basic') -> Dict[str, Any]:
        """
        将自然语言查询转换为SQL语句
        
        Args:
            user_query: 自然语言查询语句
            template_type: 提示词模板类型 ('basic', 'structured', 'few_shot', 'rag')
            
        Returns:
            包含转换结果的字典
        """
        try:
            # 检查Ollama服务状态
            if not self.ollama_client.health_check():
                return {
                    "success": False,
                    "error": "Ollama服务不可用，请确保Ollama服务正在运行"
                }
            
            # 使用Ollama生成SQL
            generated_sql = self.ollama_client.generate_sql(user_query, self.schema_info, template_type)
            
            # 清理SQL语句（移除可能的代码块标记）
            cleaned_sql = self._clean_sql(generated_sql)
            
            self.logger.info(f"转换成功: '{user_query}' -> {cleaned_sql}")
            
            return {
                "success": True,
                "original_query": user_query,
                "generated_sql": cleaned_sql,
                "schema_info": self.schema_info
            }
            
        except Exception as e:
            self.logger.error(f"转换失败: {e}")
            return {
                "success": False,
                "error": f"转换失败: {str(e)}",
                "original_query": user_query
            }
    
    def generate_sql(self, user_query: str, template_type: str = 'basic') -> Dict[str, Any]:
        """
        生成SQL语句（前端API专用）
        
        Args:
            user_query: 自然语言查询语句
            template_type: 提示词模板类型 ('basic', 'structured', 'few_shot', 'rag')
            
        Returns:
            包含SQL和解释的字典
        """
        result = self.convert(user_query, template_type)
        
        if result["success"]:
            return {
                "sql": result["generated_sql"],
                "explanation": "SQL语句已生成",
                "confidence": 0.8  # 可以基于实际逻辑计算置信度
            }
        else:
            raise Exception(result.get("error", "生成SQL失败"))
    
    def execute_sql(self, sql: str) -> Dict[str, Any]:
        """
        执行SQL语句（前端API专用）
        
        Args:
            sql: SQL语句
            
        Returns:
            包含执行结果的字典
        """
        try:
            import time
            start_time = time.time()
            
            # 执行SQL查询
            result = execute_sql_query("", sql, str(self.db_path))
            
            execution_time = time.time() - start_time
            
            # 从execute_sql_query返回的数据中提取rows
            # execute_sql_query返回的是sample_data字段，我们需要的是完整的rows
            if result.get("success", False):
                # 如果查询成功，获取完整的rows数据
                # 重新执行查询以获取全部数据（而不是sample_data）
                conn = sqlite3.connect(str(self.db_path))
                cursor = conn.cursor()
                cursor.execute(sql)
                all_rows = cursor.fetchall()
                columns = [desc[0] for desc in cursor.description]
                conn.close()
                
                # 将元组列表转换为对象数组，以便前端表格正确显示
                rows_as_objects = []
                for row in all_rows:
                    row_dict = {}
                    for i, col_name in enumerate(columns):
                        row_dict[col_name] = row[i]
                    rows_as_objects.append(row_dict)
                
                return {
                    "columns": columns,
                    "rows": rows_as_objects,
                    "row_count": len(all_rows),
                    "execution_time": execution_time
                }
            else:
                # 如果查询失败，返回错误信息
                raise Exception(result.get("error", "未知错误"))
            
        except Exception as e:
            self.logger.error(f"SQL执行失败: {e}")
            raise Exception(f"SQL执行失败: {str(e)}")
    

    
    def execute(self, user_query: str) -> Dict[str, Any]:
        """
        执行自然语言查询并返回结果
        
        Args:
            user_query: 自然语言查询语句
            
        Returns:
            包含查询结果的字典
        """
        try:
            # 先生成SQL
            conversion_result = self.convert(user_query)
            
            if not conversion_result["success"]:
                return conversion_result
            
            generated_sql = conversion_result["generated_sql"]
            
            # 执行SQL查询
            execution_result = execute_sql_query(user_query, generated_sql, str(self.db_path))
            
            # 合并结果
            result = {
                "success": execution_result["success"],
                "original_query": user_query,
                "generated_sql": generated_sql,
                "schema_info": self.schema_info
            }
            
            if execution_result["success"]:
                result.update({
                    "result": execution_result["result"],
                    "row_count": execution_result["row_count"],
                    "columns": execution_result["columns"],
                    "sample_data": execution_result["sample_data"]
                })
            else:
                result["error"] = execution_result["error"]
            
            return result
            
        except Exception as e:
            self.logger.error(f"查询执行失败: {e}")
            return {
                "success": False,
                "error": f"查询执行失败: {str(e)}",
                "original_query": user_query
            }
    
    def _clean_sql(self, sql: str) -> str:
        """清理生成的SQL语句"""
        # 移除可能的代码块标记
        sql = sql.replace('```sql', '').replace('```', '')
        
        # 移除首尾空白
        sql = sql.strip()
        
        # 确保以分号结尾
        if not sql.endswith(';'):
            sql += ';'
        
        return sql
    
    def get_schema_info(self) -> Dict[str, Any]:
        """获取数据库schema信息"""
        return self.schema_info
    
    def health_check(self) -> Dict[str, Any]:
        """系统健康检查"""
        ollama_healthy = self.ollama_client.health_check()
        db_exists = self.db_path.exists()
        
        return {
            "ollama_service": ollama_healthy,
            "database_file": db_exists,
            "schema_loaded": len(self.schema_info) > 0,
            "overall_healthy": ollama_healthy and db_exists
        }
    
    def update_model_config(self, config: Dict[str, Any]):
        """更新模型配置"""
        self.model_config.update(config)
        # 如果Ollama客户端支持配置更新，则也更新它
        if hasattr(self.ollama_client, 'update_config'):
            self.ollama_client.update_config(config)
    
    def get_model_config(self) -> Dict[str, Any]:
        """获取当前模型配置"""
        return self.model_config
    
    def update_model_parameters(self, params: Dict[str, float]):
        """更新模型参数"""
        for key, value in params.items():
            if key in self.model_config:
                self.model_config[key] = value
    
    def update_config(self, config: Dict[str, Any]):
        """更新Ollama客户端配置（如果需要）"""
        # 这里可以添加更新Ollama客户端配置的逻辑
        pass