"""
SQL执行器工具模块
"""

import sqlite3
from typing import Dict, Any, Optional


def execute_sql_query(userquery: str, generatedsql: str, db_path: Optional[str] = None) -> Dict[str, Any]:
    """
    执行SQL查询并返回结果
    
    Args:
        userquery: 用户原始问题
        generatedsql: 生成的SQL语句
        db_path: 数据库文件路径
        
    Returns:
        包含查询结果的字典
    """
    # 使用默认数据库路径
    if db_path is None:
        db_path = "data/european_football_1/european_football_1.sqlite"
    
    try:
        # 连接到SQLite数据库
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 执行SQL查询
        cursor.execute(generatedsql)
        
        # 获取列名
        columns = [desc[0] for desc in cursor.description]
        # 获取所有数据（限制1000行以避免内存问题）
        all_rows = cursor.fetchall()
        
        # 限制返回行数以避免前端性能问题
        rows = all_rows[:1000]  # 限制为1000行
        
        # 格式化结果为易读文本
        result_text = f"查询成功，找到 {len(all_rows)} 条记录\n"
        result_text += f"列名: {', '.join(columns)}\n"
        
        # 显示前5行数据作为示例
        if rows:
            result_text += "数据示例：\n"
            for i, row in enumerate(rows[:5]):
                result_text += f"第{i+1}行: {row}\n"
            
            if len(rows) > 5:
                result_text += f"... 还有 {len(rows)-5} 条记录\n"
        else:
            result_text += "未找到匹配的数据\n"
        
        # 关闭数据库连接
        conn.close()
        
        return {
            "success": True,
            "result": result_text,
            "row_count": len(rows),
            "columns": columns,
            "rows": rows,  # 返回完整的行数据，供前端使用
            "sample_data": rows[:5] if rows else []
        }
        
    except sqlite3.Error as e:
        # 处理SQL执行错误
        error_msg = f"SQL执行错误: {str(e)}\n"
        error_msg += f"问题SQL: {generatedsql}"
        
        return {
            "success": False,
            "error": error_msg,
            "sql_error": str(e)
        }
        
    except Exception as e:
        # 处理其他错误
        return {
            "success": False,
            "error": f"系统错误: {str(e)}"
        }


# 测试函数
if __name__ == "__main__":
    # 测试数据库连接和查询
    test_sql = "SELECT name FROM divisions LIMIT 3"
    result = execute_sql_query("测试查询", test_sql)
    print(result)