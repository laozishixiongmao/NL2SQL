import json

def convert_to_training_format(data, output_file):
    """
    将数据转换为Ollama微调格式
    """
    training_data = []
    
    for item in data:
        question = item['question']
        sql = item['SQL']
        
        # 构建对话格式
        conversation = {
            "messages": [
                {
                    "role": "system",
                    "content": "你是一个专业的SQL生成助手。根据用户的问题和数据库schema生成准确的SQL查询。要求：1. 只生成SQL语句，不要解释；2. 使用正确的表名和字段名；3. 包含适当的WHERE条件；4. 考虑性能优化"
                },
                {
                    "role": "user",
                    "content": f"数据库包含以下表:\n- matchs 表: 存储比赛信息 (Div, Date, HomeTeam, AwayTeam, FTHG, FTAG, FTR, season)\n- divisions 表: 存储联赛信息 (division, name, country)\n\n用户问题: {question}"
                },
                {
                    "role": "assistant",
                    "content": sql
                }
            ]
        }
        training_data.append(conversation)
    
    # 保存为JSONL格式
    with open(output_file, 'w', encoding='utf-8') as f:
        for item in training_data:
            f.write(json.dumps(item, ensure_ascii=False) + '\n')
    
    print(f"已生成 {len(training_data)} 条训练数据到 {output_file}")
    return training_data

# 加载训练集和测试集
with open('data/european_football_1/train_split.json', 'r', encoding='utf-8') as f:
    train_data = json.load(f)

with open('data/european_football_1/test_split.json', 'r', encoding='utf-8') as f:
    test_data = json.load(f)

# 转换为训练格式
training_conversations = convert_to_training_format(train_data, 'data/european_football_1/train_formatted.jsonl')
testing_conversations = convert_to_training_format(test_data, 'data/european_football_1/test_formatted.jsonl')

print("\n转换完成!")
print(f"训练数据: {len(training_conversations)} 条")
print(f"测试数据: {len(testing_conversations)} 条")

# 显示第一条训练数据示例
print("\n训练数据示例:")
first_example = training_conversations[0]['messages']
print("System:", first_example[0]['content'][:100] + "...")
print("User:", first_example[1]['content'][:100] + "...")
print("Assistant:", first_example[2]['content'])