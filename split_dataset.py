import json
import random

# 设置随机种子以确保结果可重现
random.seed(42)

# 读取原始数据
with open('data/european_football_1/train.json', 'r', encoding='utf-8') as f:
    original_data = json.load(f)

print(f'原始数据总数: {len(original_data)}')

# 随机打乱数据
shuffled_data = original_data.copy()
random.shuffle(shuffled_data)

# 划分训练集和测试集 (80% 训练, 20% 测试)
split_point = int(len(shuffled_data) * 0.8)
train_data = shuffled_data[:split_point]
test_data = shuffled_data[split_point:]

print(f'训练集大小: {len(train_data)} ({len(train_data)/len(original_data)*100:.1f}%)')
print(f'测试集大小: {len(test_data)} ({len(test_data)/len(original_data)*100:.1f}%)')

# 保存训练集
with open('data/european_football_1/train_split.json', 'w', encoding='utf-8') as f:
    json.dump(train_data, f, ensure_ascii=False, indent=2)

# 保存测试集
with open('data/european_football_1/test_split.json', 'w', encoding='utf-8') as f:
    json.dump(test_data, f, ensure_ascii=False, indent=2)

print('\n数据集已保存:')
print('- 训练集: data/european_football_1/train_split.json')
print('- 测试集: data/european_football_1/test_split.json')

# 显示一些统计信息
print(f'\n训练集前2条示例:')
for i, item in enumerate(train_data[:2]):
    print(f'{i+1}. 问题: {item["question"]}')
    print(f'   SQL: {item["SQL"]}')
    print()

print(f'测试集前2条示例:')
for i, item in enumerate(test_data[:2]):
    print(f'{i+1}. 问题: {item["question"]}')
    print(f'   SQL: {item["SQL"]}')
    print()