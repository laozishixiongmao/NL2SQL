"""
数据库Schema提取器
"""

import sqlite3
import json
from typing import Dict, List, Any
from pathlib import Path


class SchemaExtractor:
    """数据库Schema提取器"""
    
    def __init__(self, db_path: str):
        self.db_path = Path(db_path)
    
    def extract_schema(self) -> Dict[str, Any]:
        """
        提取数据库schema信息
        
        Returns:
            schema信息字典
        """
        if not self.db_path.exists():
            raise FileNotFoundError(f"数据库文件不存在: {self.db_path}")
        
        # 如果是SQLite数据库
        if self.db_path.suffix == '.sqlite':
            return self._extract_sqlite_schema()
        else:
            # 可以扩展支持其他数据库类型
            raise ValueError(f"不支持的数据库类型: {self.db_path.suffix}")
    
    def _extract_sqlite_schema(self) -> Dict[str, Any]:
        """提取SQLite数据库schema"""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        schema_info = {}
        
        try:
            # 获取所有表名
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [row[0] for row in cursor.fetchall()]
            
            for table in tables:
                # 获取表结构
                cursor.execute(f"PRAGMA table_info({table})")
                columns_info = cursor.fetchall()
                
                # 获取主键信息
                cursor.execute(f"PRAGMA table_info({table})")
                primary_keys = [col[1] for col in columns_info if col[5] == 1]
                
                # 获取外键信息
                cursor.execute(f"PRAGMA foreign_key_list({table})")
                foreign_keys = cursor.fetchall()
                
                schema_info[table] = {
                    'columns': [col[1] for col in columns_info],
                    'column_types': {col[1]: col[2] for col in columns_info},
                    'primary_keys': primary_keys,
                    'foreign_keys': self._format_foreign_keys(foreign_keys)
                }
            
            return schema_info
            
        finally:
            conn.close()
    
    def _format_foreign_keys(self, foreign_keys: List) -> List[Dict]:
        """格式化外键信息"""
        formatted = []
        for fk in foreign_keys:
            formatted.append({
                'column': fk[3],  # 外键列名
                'references_table': fk[2],  # 引用表名
                'references_column': fk[4]  # 引用列名
            })
        return formatted
    
    def load_schema_from_json(self, json_path: str) -> Dict[str, Any]:
        """从JSON文件加载schema信息"""
        json_file = Path(json_path)
        if not json_file.exists():
            raise FileNotFoundError(f"JSON文件不存在: {json_path}")
        
        with open(json_file, 'r', encoding='utf-8') as f:
            schema_data = json.load(f)
        
        # 转换格式以匹配extract_schema的输出
        schema_info = {}
        
        # 处理bird数据集格式（可能是列表或单个对象）
        if isinstance(schema_data, list):
            # 列表格式：包含多个数据库
            for db_info in schema_data:
                if db_info.get('db_id') == 'european_football_1':
                    return self._convert_bird_format(db_info)
        elif isinstance(schema_data, dict):
            # 单个数据库对象格式
            if schema_data.get('db_id') == 'european_football_1':
                return self._convert_bird_format(schema_data)
        
        # 如果没有找到匹配的数据库，返回空schema
        return schema_info
    
    def _convert_bird_format(self, db_info: Dict) -> Dict[str, Any]:
        """转换bird数据集格式为标准schema格式"""
        schema_info = {}
        
        table_names = db_info.get('table_names_original', [])
        column_names = db_info.get('column_names_original', [])
        
        for table_idx, table_name in enumerate(table_names):
            table_columns = []
            
            for col_info in column_names:
                if col_info[0] == table_idx:  # 属于当前表的列
                    table_columns.append(col_info[1])
            
            schema_info[table_name] = {
                'columns': table_columns,
                'column_types': {},  # bird格式不包含类型信息
                'primary_keys': [],
                'foreign_keys': []
            }
        
        return schema_info