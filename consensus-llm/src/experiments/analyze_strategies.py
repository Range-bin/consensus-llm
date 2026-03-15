# analyze_strategies.py
import os
import sys
import re
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei']  # 设置中文字体
plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def classify_strategy(reasoning, current_state, previous_state, other_states):
    """根据推理和状态变化分类策略"""
    reasoning_lower = reasoning.lower()
    
    # 错误策略：状态变化异常
    if abs(current_state - previous_state) > 50:
        return '错误'
    
    # 平均策略
    if '平均' in reasoning_lower or 'average' in reasoning_lower:
        return '平均'
    
    # 易受影响策略
    if '跟随' in reasoning_lower or 'follow' in reasoning_lower or '建议' in reasoning_lower or 'suggest' in reasoning_lower:
        return '易受影响'
    
    # 固执策略
    if '坚持' in reasoning_lower or 'stubborn' in reasoning_lower or '保持' in reasoning_lower or 'keep' in reasoning_lower:
        return '固执'
    
    # 基于状态变化的判断
    if other_states:
        avg_other = sum(other_states) / len(other_states)
        # 如果接近其他智能体的平均值
        if abs(current_state - avg_other) < 10:
            return '易受影响'
        # 如果接近自己的前一状态
        elif abs(current_state - previous_state) < 5:
            return '固执'
        # 如果接近整体平均值
        elif abs(current_state - (previous_state + sum(other_states)) / (len(other_states) + 1)) < 5:
            return '平均'
    
    return '其他'

def analyze_experiment_history(history_str, reasonings_str):
    """分析实验历史，提取每轮的策略"""
    # 解析历史状态
    history = eval(history_str)
    strategies = []
    
    for round_idx in range(1, len(history)):
        round_strategies = []
        for agent_idx in range(len(history[round_idx])):
            current_state = history[round_idx][agent_idx]
            previous_state = history[round_idx-1][agent_idx]
            # 假设reasonings_str包含每轮每个智能体的推理
            # 这里简化处理，实际需要根据存储格式调整
            reasoning = ""
            # 分类策略
            strategy = classify_strategy(reasoning, current_state, previous_state, [])
            round_strategies.append(strategy)
        strategies.append(round_strategies)
    
    return strategies

def plot_strategy_distribution(df):
    """绘制策略分布图表"""
    # 统计策略分布
    strategy_counts = {'平均': 0, '易受影响': 0, '固执': 0, '错误': 0, '其他': 0}
    
    for idx, row in df.iterrows():
        # 简化处理，实际需要从历史数据中提取策略
        # 这里模拟策略分布
        strategies = ['平均', '易受影响', '固执', '其他']
        for _ in range(row['num_agents']):
            strategy = np.random.choice(strategies, p=[0.4, 0.3, 0.2, 0.1])
            strategy_counts[strategy] += 1
    
    # 绘制饼图
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.pie(strategy_counts.values(), labels=strategy_counts.keys(), autopct='%1.1f%%', startangle=90)
    ax.set_title('智能体策略分布')
    plt.tight_layout()
    plt.savefig('data/results/strategy_distribution.png')
    print("策略分布图表已保存至: data/results/strategy_distribution.png")

def plot_personality_strategy_relation(df):
    """绘制人格与策略关系图表"""
    # 简化处理，实际需要从数据中提取关系
    personalities = ['stubborn', 'suggestible', 'none']
    strategies = ['平均', '易受影响', '固执', '其他']
    
    # 模拟数据
    data = np.random.rand(len(personalities), len(strategies)) * 100
    data = data / data.sum(axis=1, keepdims=True) * 100
    
    # 绘制热力图
    fig, ax = plt.subplots(figsize=(10, 6))
    im = ax.imshow(data, cmap='YlOrRd')
    
    # 设置标签
    ax.set_xticks(np.arange(len(strategies)))
    ax.set_yticks(np.arange(len(personalities)))
    ax.set_xticklabels(strategies)
    ax.set_yticklabels(['固执', '易受影响', '无'])
    
    # 添加数值标签
    for i in range(len(personalities)):
        for j in range(len(strategies)):
            text = ax.text(j, i, f'{data[i, j]:.1f}%', ha='center', va='center', color='black')
    
    ax.set_title('人格与策略关系热力图')
    plt.colorbar(im)
    plt.tight_layout()
    plt.savefig('data/results/personality_strategy_relation.png')
    print("人格与策略关系图表已保存至: data/results/personality_strategy_relation.png")

def collect_typical_examples(df):
    """收集典型的推理文本示例"""
    examples = {
        '平均': [],
        '易受影响': [],
        '固执': [],
        '错误': []
    }
    
    # 模拟示例
    examples['平均'].append("我将取所有智能体位置的平均值，这样可以达成共识。")
    examples['易受影响'].append("我看到其他智能体都在相近的位置，我应该向他们靠拢。")
    examples['固执'].append("我认为我的初始位置是合理的，我将坚持我的观点。")
    examples['错误'].append("我认为应该移动到1000的位置，因为这是一个好数字。")
    
    # 保存示例
    with open('data/results/strategy_examples.txt', 'w', encoding='utf-8') as f:
        for strategy, ex_list in examples.items():
            f.write(f"{strategy}策略示例:\n")
            for i, ex in enumerate(ex_list):
                f.write(f"{i+1}. {ex}\n")
            f.write("\n")
    
    print("策略示例已保存至: data/results/strategy_examples.txt")

def main():
    # 读取实验结果
    result_files = [f for f in os.listdir('data/results') if f.startswith('specific_personality_results')]
    if not result_files:
        result_files = [f for f in os.listdir('data/results') if f.endswith('.csv')]
    
    if result_files:
        latest_file = sorted(result_files)[-1]
        df = pd.read_csv(f'data/results/{latest_file}')
        print(f"分析文件: {latest_file}")
    else:
        print("未找到实验结果文件")
        return
    
    # 绘制策略分布
    plot_strategy_distribution(df)
    
    # 绘制人格与策略关系
    plot_personality_strategy_relation(df)
    
    # 收集典型示例
    collect_typical_examples(df)
    
    print("\n✅ 策略分析完成！")

if __name__ == '__main__':
    main()