# 模型微调指南

本文档介绍如何使用准备好的训练数据对Ollama模型进行微调。

## 数据集结构

数据已划分为训练集和测试集：

- `train_split.json` - 训练集 (45条记录, 78.9%)
- `test_split.json` - 测试集 (12条记录, 21.1%)
- `train_formatted.jsonl` - 格式化训练数据 (JSONL格式)
- `test_formatted.jsonl` - 格式化测试数据 (JSONL格式)

## 微调步骤

### 1. 准备模型微调文件

创建一个模型定义文件 `Modelfile`：

```
FROM qwen2.5-coder:3b

# 设置系统提示词
TEMPLATE """{{ if .System }}<|im_start|>system
{{ .System }}<|im_end|>
{{ end }}{{ if .Prompt }}<|im_start|>user
{{ .Prompt }}<|im_end|>
{{ end }}<|im_start|>assistant
{{ .Response }}<|im_end|>"""

# 设置参数
PARAMETER temperature 0.1
PARAMETER top_p 0.8
PARAMETER max_tokens 200

# 添加训练数据
ADAPTER data/european_football_1/train_formatted.jsonl
```

### 2. 创建Modelfile

```bash
ollama create your-nl2sql-model -f Modelfile
```

### 3. 或者使用微调命令

如果Ollama支持直接微调命令：

```bash
# 创建模型定义文件
cat > Modelfile << EOF
FROM qwen2.5-coder:3b

TEMPLATE """{{ if .System }}<|im_start|>system
{{ .System }}<|im_end|>
{{ end }}{{ if .Prompt }}<|im_start|>user
{{ .Prompt }}<|im_end|>
{{ end }}<|im_start|>assistant
{{ .Response }}<|im_end|>"""

PARAMETER temperature 0.1
PARAMETER top_p 0.8
PARAMETER max_tokens 200

SYSTEM "你是一个专业的SQL生成助手。根据用户的问题和数据库schema生成准确的SQL查询。要求：1. 只生成SQL语句，不要解释；2. 使用正确的表名和字段名；3. 包含适当的WHERE条件；4. 考虑性能优化"
EOF

# 构建模型
ollama create nl2sql-finetuned -f Modelfile
```

## 验证微调效果

### 1. 使用测试集评估

```python
import json
import requests

# 加载测试数据
with open('data/european_football_1/test_split.json', 'r', encoding='utf-8') as f:
    test_data = json.load(f)

correct = 0
total = len(test_data)

for item in test_data:
    question = item['question']
    expected_sql = item['SQL']
    
    # 调用微调后的模型
    response = requests.post('http://localhost:11434/api/chat', json={
        'model': 'nl2sql-finetuned',
        'messages': [
            {
                'role': 'system',
                'content': '你是一个专业的SQL生成助手。根据用户的问题和数据库schema生成准确的SQL查询。要求：1. 只生成SQL语句，不要解释；2. 使用正确的表名和字段名；3. 包含适当的WHERE条件；4. 考虑性能优化'
            },
            {
                'role': 'user',
                'content': f'数据库包含以下表:\n- matchs 表: 存储比赛信息 (Div, Date, HomeTeam, AwayTeam, FTHG, FTAG, FTR, season)\n- divisions 表: 存储联赛信息 (division, name, country)\n\n用户问题: {question}'
            }
        ],
        'stream': False
    })
    
    generated_sql = response.json()['message']['content']
    
    # 这里可以添加SQL比较逻辑
    # 由于SQL可能有多种写法，建议使用执行结果比较
    print(f"问题: {question}")
    print(f"期望SQL: {expected_sql}")
    print(f"生成SQL: {generated_sql}")
    print("---")
```

### 2. 准确率计算

可以通过执行SQL语句并比较结果来计算准确率：

```python
# 执行SQL并比较结果的伪代码
def evaluate_accuracy(expected_sql, generated_sql, db_connection):
    try:
        # 执行期望SQL
        expected_result = execute_sql(expected_sql, db_connection)
        
        # 执行生成的SQL
        generated_result = execute_sql(generated_sql, db_connection)
        
        # 比较结果是否相同
        return expected_result == generated_result
    except:
        return False
```

## 微调最佳实践

1. **数据质量**: 确保训练数据的SQL语句正确无误
2. **数据多样性**: 包含各种类型的SQL查询（SELECT, JOIN, AGGREGATION等）
3. **验证集监控**: 使用测试集监控过拟合现象
4. **迭代改进**: 根据测试结果调整模型参数和训练数据

## 文件说明

- `split_dataset.py`: 数据集划分脚本
- `format_for_finetuning.py`: 数据格式转换脚本
- `analyze_dataset.py`: 数据集分析脚本

## 注意事项

- 微调需要足够的GPU资源
- 根据硬件限制调整批量大小和训练轮数
- 保留原始训练数据以供后续迭代使用