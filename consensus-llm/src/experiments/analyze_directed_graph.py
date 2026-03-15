# analyze_directed_graph.py
import os
import sys
import yaml
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime
from tqdm import tqdm

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei']  # 设置中文字体
plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.experiments.consensus_experiment import ConsensusExperiment

def load_config(config_path='configs/config.yaml'):
    """加载配置文件"""
    with open(config_path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)

def run_directed_line_experiment(config, exp_id, num_agents, temperature):
    """运行有向线拓扑实验"""
    # 创建实验实例
    temp_config = config.copy()
    temp_config['temperature'] = temperature
    exp = ConsensusExperiment(temp_config)
    
    # 设置智能体
    exp.setup_agents(
        num_agents=num_agents,
        initial_states=None,
        personalities=None
    )
    
    # 设置有向线拓扑
    exp.set_topology('directed_line')
    
    # 运行实验
    result = exp.run_experiment(max_rounds=config['max_rounds'])
    
    # 获取统计信息
    stats = exp.get_statistics()
    
    # 添加实验参数
    stats['experiment_id'] = exp_id
    stats['num_agents'] = num_agents
    stats['temperature'] = temperature
    stats['topology'] = 'directed_line'
    stats['history'] = str(result['history'])
    stats['rounds_to_converge'] = result['rounds_to_converge']
    
    return stats

def analyze_leader_follower_structure(history):
    """分析领导者-追随者结构"""
    history = eval(history)
    num_agents = len(history[0])
    
    # 分析每个智能体的影响力
    influence_scores = np.zeros(num_agents)
    
    for round_idx in range(1, len(history)):
        for agent_idx in range(num_agents):
            # 有向线中，智能体i只能看到i+1
            if agent_idx < num_agents - 1:
                current_state = history[round_idx][agent_idx]
                previous_state = history[round_idx-1][agent_idx]
                next_agent_state = history[round_idx-1][agent_idx+1]
                
                # 计算智能体i向智能体i+1靠近的程度
                distance_before = abs(previous_state - next_agent_state)
                distance_after = abs(current_state - next_agent_state)
                
                if distance_before > 0:
                    influence = (distance_before - distance_after) / distance_before
                    influence_scores[agent_idx+1] += influence
    
    # 找出领导者（影响力最高的智能体）
    leader_idx = np.argmax(influence_scores)
    leader_score = influence_scores[leader_idx]
    
    return leader_idx, leader_score, influence_scores

def plot_directed_line_behavior(history):
    """绘制有向线拓扑的行为"""
    history = eval(history)
    num_agents = len(history[0])
    rounds = len(history)
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    for agent_idx in range(num_agents):
        agent_states = [history[r][agent_idx] for r in range(rounds)]
        ax.plot(range(rounds), agent_states, label=f'智能体 {agent_idx}')
    
    ax.set_xlabel('轮数')
    ax.set_ylabel('状态值')
    ax.set_title('有向线拓扑中智能体状态演化')
    ax.legend()
    plt.tight_layout()
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f'data/results/directed_line_behavior_{timestamp}.png'
    plt.savefig(filename)
    print(f"有向线行为图表已保存至: {filename}")

def plot_influence_distribution(influence_scores):
    """绘制影响力分布"""
    num_agents = len(influence_scores)
    
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.bar(range(num_agents), influence_scores)
    ax.set_xlabel('智能体编号')
    ax.set_ylabel('影响力分数')
    ax.set_title('有向线拓扑中智能体影响力分布')
    plt.tight_layout()
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f'data/results/influence_distribution_{timestamp}.png'
    plt.savefig(filename)
    print(f"影响力分布图表已保存至: {filename}")

def main():
    # 加载配置
    config = load_config()
    
    # 实验参数
    num_agents_list = [4, 6, 8, 10]  # 不同数量的智能体
    temperatures = [0.0, 0.7]  # 不同温度
    experiments_per_setting = 20  # 每组实验次数
    
    # 结果存储
    all_results = []
    
    # 创建保存目录
    os.makedirs('data/results', exist_ok=True)
    
    # 开始实验
    exp_id = 0
    for num_agents in num_agents_list:
        for temp in temperatures:
            print(f"\n=== 开始实验: num_agents={num_agents}, temperature={temp} ===")
            for i in tqdm(range(experiments_per_setting), desc=f"进度"):
                # 运行有向线实验
                result = run_directed_line_experiment(
                    config=config,
                    exp_id=exp_id,
                    num_agents=num_agents,
                    temperature=temp
                )
                all_results.append(result)
                exp_id += 1
    
    # 保存结果到CSV
    df = pd.DataFrame(all_results)
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f'data/results/directed_line_results_{timestamp}.csv'
    df.to_csv(filename, index=False)
    print(f"\n✅ 所有实验完成，结果已保存至: {filename}")
    
    # 分析结果
    print("\n=== 有向线拓扑分析 ===")
    
    # 绘制典型行为示例
    if not df.empty:
        # 选择一个典型实验进行分析
        sample_row = df.iloc[0]
        plot_directed_line_behavior(sample_row['history'])
        
        # 分析领导者-追随者结构
        leader_idx, leader_score, influence_scores = analyze_leader_follower_structure(sample_row['history'])
        print(f"典型实验中，智能体 {leader_idx} 是领导者，影响力分数: {leader_score:.2f}")
        plot_influence_distribution(influence_scores)
    
    # 统计分析
    print("\n=== 统计分析 ===")
    summary = df.groupby(['num_agents', 'temperature']).agg({
        'final_average': ['mean', 'std'],
        'rounds_to_converge': 'mean'
    }).round(3)
    print(summary)

if __name__ == '__main__':
    main()