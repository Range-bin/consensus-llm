# paper_style_visualization.py
import os
import sys
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'Arial']  # 设置中文字体
plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 确保结果目录存在
os.makedirs('results', exist_ok=True)

def plot_state_evolution_with_reasoning(history, reasonings, title):
    """绘制带推理文本的状态演化图表"""
    try:
        if isinstance(history, str):
            history = eval(history)
        num_agents = len(history[0])
        rounds = len(history)
        
        fig, ax = plt.subplots(figsize=(12, 8))
        
        # 绘制智能体状态
        for agent_idx in range(num_agents):
            agent_states = [history[r][agent_idx] for r in range(rounds)]
            ax.plot(range(rounds), agent_states, label=f'智能体 {agent_idx+1}', linewidth=2)
        
        # 计算并绘制平均价值线
        avg_values = [np.mean(history[r]) for r in range(rounds)]
        ax.plot(range(rounds), avg_values, 'k--', label='平均价值', linewidth=2)
        
        # 设置图表属性
        ax.set_xlabel('轮数', fontsize=12)
        ax.set_ylabel('状态值', fontsize=12)
        ax.set_title(title, fontsize=14)
        ax.legend(fontsize=10)
        ax.grid(True, alpha=0.3)
        
        # 添加推理文本示例
        if reasonings and len(reasonings) > 0:
            # 选择第1轮的推理作为示例
            if len(reasonings) > 0:
                reasoning_text = reasonings[0] if isinstance(reasonings[0], str) else str(reasonings[0])
                # 只显示前100个字符
                if len(reasoning_text) > 100:
                    reasoning_text = reasoning_text[:100] + '...'
                ax.text(0.02, 0.98, f'推理示例: {reasoning_text}', 
                        transform=ax.transAxes, fontsize=10, 
                        verticalalignment='top', bbox=dict(boxstyle='round', alpha=0.1))
        
        plt.tight_layout()
        
        filename = f'results/state_evolution_with_reasoning.png'
        plt.savefig(filename, dpi=300)
        print(f"论文风格状态演化图表已保存至: {filename}")
    except Exception as e:
        print(f"绘制论文风格图表时出错: {e}")

def plot_consensus_statistics(df):
    """绘制共识统计图表（类似论文图4）"""
    # 按智能体数量和温度分组
    grouped = df.groupby(['num_agents', 'temperature'])
    
    # 准备数据
    num_agents_list = sorted(df['num_agents'].unique())
    temperatures = sorted(df['temperature'].unique())
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    # 颜色设置
    colors = {0.0: 'teal', 0.7: 'coral'}
    
    # 为每个温度绘制箱线图和散点图
    for temp in temperatures:
        # 准备箱线图数据
        data = [df[(df['num_agents'] == n) & (df['temperature'] == temp)]['consensus_value'].values for n in num_agents_list]
        # 绘制箱线图
        box = ax.boxplot(data, positions=[i * 2 + (temp == 0.7) for i in range(len(num_agents_list))], 
                        widths=0.6, patch_artist=True, 
                        boxprops={'facecolor': colors[temp], 'alpha': 0.5}, 
                        whiskerprops={'color': colors[temp]}, 
                        capprops={'color': colors[temp]}, 
                        medianprops={'color': 'black'})
        
        # 绘制散点图
        for i, n in enumerate(num_agents_list):
            x = i * 2 + (temp == 0.7)
            y = df[(df['num_agents'] == n) & (df['temperature'] == temp)]['consensus_value'].values
            ax.scatter([x] * len(y), y, color=colors[temp], alpha=0.6, s=20)
    
    # 设置标签和标题
    ax.set_xticks([i * 2 + 0.5 for i in range(len(num_agents_list))])
    ax.set_xticklabels([str(n) for n in num_agents_list])
    ax.set_xlabel('智能体数量')
    ax.set_ylabel('共识值')
    ax.set_title('最终共识值的统计结果')
    
    # 添加图例
    ax.legend(['温度=0', '温度=0.7'], loc='upper right')
    
    # 添加水平参考线
    ax.axhline(y=50, color='red', linestyle='--', alpha=0.3)
    
    # 调整Y轴范围
    ax.set_ylim(0, 100)
    
    # 保存图片
    plt.tight_layout()
    filename = f'results/consensus_value_statistics.png'
    plt.savefig(filename, dpi=300)
    print(f"论文风格统计图表已保存至: {filename}")

def plot_topology_comparison(df):
    """绘制拓扑对比图表"""
    # 按拓扑和温度分组
    grouped = df.groupby(['topology', 'temperature'])
    
    # 准备数据
    topologies = df['topology'].unique()
    temperatures = sorted(df['temperature'].unique())
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    # 为每个温度绘制收敛轮数
    for temp in temperatures:
        rounds = []
        topology_names = []
        
        for topology in topologies:
            subset = df[(df['topology'] == topology) & (df['temperature'] == temp)]
            if not subset.empty:
                avg_rounds = subset['rounds_to_converge'].mean()
                rounds.append(avg_rounds)
                topology_names.append(topology)
        
        ax.bar([i * 2 + (temp == 0.7) for i in range(len(rounds))], rounds, 
               width=0.6, label=f'温度={temp}')
    
    ax.set_xticks([i * 2 + 0.5 for i in range(len(topologies))])
    ax.set_xticklabels(topologies, rotation=45, ha='right')
    ax.set_xlabel('网络拓扑')
    ax.set_ylabel('平均收敛轮数')
    ax.set_title('不同网络拓扑的收敛速度对比')
    ax.legend()
    plt.tight_layout()
    filename = f'results/topology_convergence_comparison.png'
    plt.savefig(filename, dpi=300)
    print(f"论文风格拓扑对比图表已保存至: {filename}")

def plot_personality_comparison():
    """绘制人格组合对比图表"""
    # 读取人格实验结果
    personality_files = [f for f in os.listdir('results') if f.startswith('two_agent_') or f.startswith('ten_agent_')]
    if not personality_files:
        print("未找到人格实验结果文件")
        return
    
    # 准备数据
    data = []
    for file in personality_files:
        with open(f'results/{file}', 'r', encoding='utf-8') as f:
            results = json.load(f)
        
        for run in results:
            if 'final_states' in run:
                consensus_value = np.mean(run['final_states'])
                data.append({
                    'experiment': file.replace('.json', ''),
                    'consensus_value': consensus_value,
                    'rounds_to_converge': run.get('rounds_to_converge', 0)
                })
    
    if not data:
        print("未找到有效的人格实验数据")
        return
    
    df = pd.DataFrame(data)
    
    # 绘制共识值对比
    fig, ax = plt.subplots(figsize=(12, 6))
    
    # 按实验类型分组
    grouped = df.groupby('experiment')
    experiments = sorted(df['experiment'].unique())
    
    # 为每个实验绘制箱线图
    data = [grouped.get_group(exp)['consensus_value'].values for exp in experiments]
    box = ax.boxplot(data, positions=range(len(experiments)), 
                    widths=0.6, patch_artist=True, 
                    boxprops={'facecolor': 'lightblue', 'alpha': 0.5}, 
                    whiskerprops={'color': 'blue'}, 
                    capprops={'color': 'blue'}, 
                    medianprops={'color': 'black'})
    
    # 设置标签和标题
    ax.set_xticks(range(len(experiments)))
    ax.set_xticklabels(experiments, rotation=45, ha='right')
    ax.set_xlabel('人格组合实验')
    ax.set_ylabel('共识值')
    ax.set_title('不同人格组合的共识值对比')
    
    # 添加水平参考线
    ax.axhline(y=50, color='red', linestyle='--', alpha=0.3)
    
    # 调整Y轴范围
    ax.set_ylim(0, 100)
    
    # 保存图片
    plt.tight_layout()
    filename = f'results/personality_combination_comparison.png'
    plt.savefig(filename, dpi=300)
    print(f"论文风格人格组合对比图表已保存至: {filename}")

def plot_strategy_distribution():
    """绘制策略分布图表"""
    # 读取实验结果
    result_files = [f for f in os.listdir('results') if f.endswith('.json') and not f.startswith('error_cases')]
    if not result_files:
        print("未找到实验结果文件")
        return
    
    # 统计策略分布
    strategy_counts = {'average': 0, 'suggestible': 0, 'stubborn': 0, 'erroneous': 0, 'unknown': 0}
    total_decisions = 0
    
    for file in result_files:
        with open(f'results/{file}', 'r', encoding='utf-8') as f:
            results = json.load(f)
        
        for run in results:
            if 'reasoning_history' in run:
                for round_reasonings in run['reasoning_history']:
                    for reasoning in round_reasonings:
                        # 简单的策略识别
                        reasoning_lower = reasoning.lower()
                        if any(keyword in reasoning_lower for keyword in ['平均', 'average', '均值', 'mean']):
                            strategy_counts['average'] += 1
                        elif any(keyword in reasoning_lower for keyword in ['易受影响', 'suggestible', '跟随', 'follow']):
                            strategy_counts['average'] += 1  # 暂时归类为average
                        elif any(keyword in reasoning_lower for keyword in ['固执', 'stubborn', '坚持', 'maintain']):
                            strategy_counts['stubborn'] += 1
                        elif any(keyword in reasoning_lower for keyword in ['错误', 'error', '幻觉', 'hallucination']):
                            strategy_counts['erroneous'] += 1
                        else:
                            strategy_counts['unknown'] += 1
                        total_decisions += 1
    
    if total_decisions == 0:
        print("未找到推理文本数据")
        return
    
    # 绘制策略分布饼图
    fig, ax = plt.subplots(figsize=(8, 8))
    
    labels = list(strategy_counts.keys())
    sizes = list(strategy_counts.values())
    colors = ['#66b3ff', '#99ff99', '#ff9999', '#ffcc99', '#c2c2f0']
    
    ax.pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%', startangle=90)
    ax.axis('equal')  # 确保饼图是圆的
    ax.set_title('智能体策略分布')
    
    # 保存图片
    plt.tight_layout()
    filename = f'results/strategy_distribution.png'
    plt.savefig(filename, dpi=300)
    print(f"论文风格策略分布图表已保存至: {filename}")

def plot_error_cases():
    """绘制错误策略案例图表"""
    error_cases_file = 'results/error_cases.json'
    if not os.path.exists(error_cases_file):
        print("错误案例文件不存在")
        return
    
    with open(error_cases_file, 'r', encoding='utf-8') as f:
        error_cases = json.load(f)
    
    if not error_cases:
        print("未找到错误策略案例")
        return
    
    # 分析错误类型分布
    error_types = {'hallucination': 0, 'unreasonable_calculation': 0, 'random_decision': 0, 'extreme_value': 0, 'other': 0}
    
    for case in error_cases:
        reasoning_lower = case['reasoning'].lower()
        
        if any(keyword in reasoning_lower for keyword in ['幻觉', 'hallucination', '想象', 'imagine']):
            error_types['hallucination'] += 1
        elif any(keyword in reasoning_lower for keyword in ['不合理', 'unreasonable', '错误计算', 'wrong calculation']):
            error_types['unreasonable_calculation'] += 1
        elif any(keyword in reasoning_lower for keyword in ['随机', 'random', '任意', 'arbitrary']):
            error_types['random_decision'] += 1
        elif any(keyword in reasoning_lower for keyword in ['1000', '10000', '0.0001', '负数', 'negative']):
            error_types['extreme_value'] += 1
        else:
            error_types['other'] += 1
    
    # 绘制错误类型分布饼图
    fig, ax = plt.subplots(figsize=(8, 8))
    
    labels = list(error_types.keys())
    sizes = list(error_types.values())
    colors = ['#ff9999', '#ffcc99', '#99ff99', '#66b3ff', '#c2c2f0']
    
    ax.pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%', startangle=90)
    ax.axis('equal')  # 确保饼图是圆的
    ax.set_title('错误策略类型分布')
    
    # 保存图片
    plt.tight_layout()
    filename = f'results/error_strategy_distribution.png'
    plt.savefig(filename, dpi=300)
    print(f"论文风格错误策略分布图表已保存至: {filename}")

def main():
    print("开始生成论文风格可视化图表...")
    
    # 绘制人格组合对比
    plot_personality_comparison()
    
    # 绘制策略分布
    plot_strategy_distribution()
    
    # 绘制错误策略分布
    plot_error_cases()
    
    print("\n✅ 论文风格可视化完成！")

if __name__ == '__main__':
    main()