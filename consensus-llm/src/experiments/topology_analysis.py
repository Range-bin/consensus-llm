# topology_analysis.py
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
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.experiments.consensus_experiment import ConsensusExperiment

def load_config(config_path='configs/config.yaml'):
    """加载配置文件"""
    with open(config_path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)

def run_topology_experiment(config, exp_id, num_agents, topology_type, temperature):
    """运行拓扑实验"""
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
    
    # 设置拓扑
    exp.set_topology(topology_type)
    
    # 运行实验
    result = exp.run_experiment(max_rounds=config['max_rounds'])
    
    # 获取统计信息
    stats = exp.get_statistics()
    
    # 添加实验参数
    stats['experiment_id'] = exp_id
    stats['num_agents'] = num_agents
    stats['topology'] = topology_type
    stats['temperature'] = temperature
    stats['history'] = str(result['history'])
    stats['rounds_to_converge'] = result['rounds_to_converge']
    
    return stats

def plot_topology_impact(df):
    """绘制拓扑影响图表"""
    # 按拓扑和温度分组
    grouped = df.groupby(['topology', 'temperature'])
    
    # 准备数据
    topologies = df['topology'].unique()
    temperatures = sorted(df['temperature'].unique())
    
    # 绘制收敛轮数对比
    fig, ax = plt.subplots(figsize=(10, 6))
    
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
    ax.set_xticklabels(topologies)
    ax.set_xlabel('网络拓扑')
    ax.set_ylabel('平均收敛轮数')
    ax.set_title('不同网络拓扑的收敛速度对比')
    ax.legend()
    plt.tight_layout()
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f'data/results/topology_convergence_{timestamp}.png'
    plt.savefig(filename)
    print(f"拓扑收敛速度对比图表已保存至: {filename}")

def plot_state_evolution(history, topology_name):
    """绘制状态演化图表"""
    try:
        history = eval(history)
        num_agents = len(history[0])
        rounds = len(history)
        
        fig, ax = plt.subplots(figsize=(10, 6))
        
        for agent_idx in range(num_agents):
            agent_states = [history[r][agent_idx] for r in range(rounds)]
            ax.plot(range(rounds), agent_states, label=f'智能体 {agent_idx}')
        
        # 计算并绘制平均价值线
        avg_values = [np.mean(history[r]) for r in range(rounds)]
        ax.plot(range(rounds), avg_values, 'k--', label='平均价值')
        
        ax.set_xlabel('轮数')
        ax.set_ylabel('状态值')
        ax.set_title(f'{topology_name}拓扑中智能体状态演化')
        ax.legend()
        plt.tight_layout()
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'data/results/state_evolution_{topology_name}_{timestamp}.png'
        plt.savefig(filename)
        print(f"状态演化图表已保存至: {filename}")
    except Exception as e:
        print(f"绘制状态演化图表时出错: {e}")

def main():
    # 加载配置
    config = load_config()
    
    # 实验参数
    num_agents = 3  # 固定为3个智能体，与论文一致
    topologies = ['fully_connected', 'ring', 'star', 'directed_line', 'partial_connected', 'chain']
    temperatures = [0.0, 0.7]  # 不同温度
    experiments_per_setting = 50  # 每组实验次数
    
    # 结果存储
    all_results = []
    
    # 创建保存目录
    os.makedirs('data/results', exist_ok=True)
    
    # 开始实验
    exp_id = 0
    for topology in topologies:
        for temp in temperatures:
            print(f"\n=== 开始实验: topology={topology}, temperature={temp} ===")
            for i in tqdm(range(experiments_per_setting), desc=f"进度"):
                # 运行拓扑实验
                result = run_topology_experiment(
                    config=config,
                    exp_id=exp_id,
                    num_agents=num_agents,
                    topology_type=topology,
                    temperature=temp
                )
                all_results.append(result)
                exp_id += 1
    
    # 保存结果到CSV
    df = pd.DataFrame(all_results)
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f'data/results/topology_results_{timestamp}.csv'
    df.to_csv(filename, index=False)
    print(f"\n✅ 所有实验完成，结果已保存至: {filename}")
    
    # 绘制拓扑影响图表
    plot_topology_impact(df)
    
    # 绘制典型状态演化图表
    if not df.empty:
        for topology in topologies:
            sample_row = df[df['topology'] == topology].iloc[0]
            plot_state_evolution(sample_row['history'], topology)
    
    # 统计分析
    print("\n=== 统计分析 ===")
    summary = df.groupby(['topology', 'temperature']).agg({
        'rounds_to_converge': 'mean',
        'converged': 'mean'
    }).round(3)
    print(summary)

if __name__ == '__main__':
    main()