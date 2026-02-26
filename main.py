"""
NL2SQL主程序 - 基于Ollama的自然语言转SQL系统
"""

import argparse
import sys
from pathlib import Path

# 添加项目根目录到Python路径
sys.path.insert(0, str(Path(__file__).parent))

from core.nl2sql_ollama import NL2SQLOllama


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='基于Ollama的NL2SQL系统')
    
    # 设置默认数据库路径
    default_db_path = "data/european_football_1/european_football_1.sqlite"
    
    parser.add_argument('--db-path', default=default_db_path, help=f'数据库文件路径 (默认: {default_db_path})')
    parser.add_argument('--query', help='自然语言查询语句')
    parser.add_argument('--interactive', action='store_true', help='交互模式')
    parser.add_argument('--health-check', action='store_true', help='系统健康检查')
    
    args = parser.parse_args()
    
    # 初始化NL2SQL系统
    try:
        nl2sql = NL2SQLOllama(args.db_path)
    except Exception as e:
        print(f"初始化失败: {e}")
        sys.exit(1)
    
    # 健康检查
    if args.health_check:
        health = nl2sql.health_check()
        print("=== 系统健康检查 ===")
        for key, value in health.items():
            status = "✅" if value else "❌"
            print(f"{status} {key}: {value}")
        
        if health["overall_healthy"]:
            print("\n系统状态正常，可以开始使用！")
        else:
            print("\n系统存在异常，请检查配置！")
        return
    
    # 单次查询模式
    if args.query:
        result = nl2sql.execute(args.query)
        _print_result(result)
        return
    
    # 交互模式
    if args.interactive:
        _interactive_mode(nl2sql)
        return
    
    # 默认显示帮助
    parser.print_help()


def _print_result(result: dict):
    """打印查询结果"""
    if result["success"]:
        print("✅ 查询成功！")
        print(f"📋 生成的SQL: {result['generated_sql']}")
        print(f"📊 查询结果:\n{result['result']}")
    else:
        print("❌ 查询失败！")
        print(f"错误信息: {result.get('error', '未知错误')}")


def _interactive_mode(nl2sql):
    """交互模式"""
    print("=== NL2SQL交互模式 ===")
    print("输入自然语言查询，输入'quit'退出")
    print("=" * 40)
    
    while True:
        try:
            user_query = input("\n🔍 请输入查询: ").strip()
            
            if user_query.lower() in ['quit', 'exit', 'q']:
                print("再见！")
                break
            
            if not user_query:
                continue
            
            # 执行查询
            result = nl2sql.execute(user_query)
            
            if result["success"]:
                print(f"\n✅ SQL: {result['generated_sql']}")
                print(f"📊 结果:\n{result['result']}")
            else:
                print(f"\n❌ 错误: {result.get('error', '未知错误')}")
                
        except KeyboardInterrupt:
            print("\n\n再见！")
            break
        except Exception as e:
            print(f"\n❌ 系统错误: {e}")


if __name__ == "__main__":
    main()