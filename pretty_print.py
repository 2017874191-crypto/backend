import requests
import json

# 创建测试文件
with open('test.txt', 'w', encoding='utf-8') as f:
    f.write('Python是一种解释型、面向对象、动态数据类型的高级程序设计语言。')

# 发送请求
files = {'file': open('test.txt', 'rb')}
response = requests.post('http://127.0.0.1:5000/api/upload-text', files=files)

# 打印结果
print('=== 状态码 ===')
print(response.status_code)

print('\n=== 格式化输出 ===')
data = response.json()

# 确保中文正常显示
print(json.dumps(data, ensure_ascii=False, indent=2))

# 逐字段打印
print('\n=== 大纲 ===')
for item in data['outline']:
    print(f'  - {item}')

print('\n=== 关键点 ===')
for point in data['key_points']:
    print(f'  • {point}')

print('\n=== 问答 ===')
for qa in data['qa']:
    print(f'  Q: {qa["question"]}')
    print(f'  A: {qa["answer"]}\n')

print('\n=== 学习计划 ===')
for plan in data['suggested_plan']:
    print(f'  • {plan}')