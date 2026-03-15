# consensus_algorithm.py
import os
import sys
import yaml
import numpy as np
import pandas as pd
from datetime import datetime
from tqdm import tqdm

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.experiments.consensus_experiment import ConsensusExperiment

def load_config(config_path='configs/config.yaml'):
    """加载配置文件"""
    with open(config_path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)

def run_llm_consensus_seeking(num_experiments, num_agents, num_rounds, topology='fully_connected', temperature=0.0):
    """运行LLM驱动的共识寻求算法（算法1）"""
    config = load_config()
    config['temperature'] = temperature
    
    # 初始化结果存储
    all_results = []
    all_conversation_records = []
    
    for exp_idx in tqdm(range(num_experiments), desc=f"实验进度"):
        # 随机初始化智能体位置
        initial_states = np.random.uniform(0, 100, num_agents)
        
        # 创建实验实例
        exp = ConsensusExperiment(config)
        exp.setup_agents(
            num_agents=num_agents,
            initial_states=initial_states,
            personalities=None
        )
        
        # 设置拓扑
        exp.set_topology(topology)
        
        # 运行多轮协商
        conversation_record = {
            'experiment_id': exp_idx,
            'initial_states': initial_states.tolist(),
            'rounds': []
        }
        
        for round_num in range(num_rounds):
            # 运行一轮协商
            new_states, reasonings = exp.run_round(round_num)
            
            # 记录本轮信息
            round_record = {
                'round': round_num,
                'states': new_states,
                'reasonings': reasonings
            }
            conversation_record['rounds'].append(round_record)
            
            # 检查是否达成共识
            if max(new_states) - min(new_states) < config['convergence_threshold']:
                break
        
        # 获取实验结果
        stats = exp.get_statistics()
        stats['experiment_id'] = exp_idx
        stats['num_agents'] = num_agents
        stats['topology'] = topology
        stats['temperature'] = temperature
        stats['rounds_to_converge'] = len(conversation_record['rounds'])
        
        all_results.append(stats)
        all_conversation_records.append(conversation_record)
    
    return all_results, all_conversation_records

def save_results(results, conversation_records):
    """保存结果"""
    # 创建保存目录
    os.makedirs('data/results', exist_ok=True)
    os.makedirs('data/conversations', exist_ok=True)
    
    # 保存实验结果
    df = pd.DataFrame(results)
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    results_filename = f'data/results/algorithm_results_{timestamp}.csv'
    df.to_csv(results_filename, index=False)
    print(f"✅ 实验结果已保存至: {results_filename}")
    
    # 保存对话记录
    conversations_filename = f'data/conversations/conversation_records_{timestamp}.json'
    import json
    with open(conversations_filename, 'w', encoding='utf-8') as f:
        json.dump(conversation_records, f, ensure_ascii=False, indent=2)
    print(f"✅ 对话记录已保存至: {conversations_filename}")

def analyze_results(results):
    """分析结果"""
    df = pd.DataFrame(results)
    
    print("\n=== 算法性能分析 ===")
    print(f"总实验次数: {len(df)}")
    print(f"平均收敛轮数: {df['rounds_to_converge'].mean():.2f}")
    print(f"收敛率: {df['converged'].mean()*100:.1f}%")
    
    # 按智能体数量和拓扑分组分析
    if 'num_agents' in df.columns and 'topology' in df.columns:
        print("\n=== 按智能体数量和拓扑分组分析 ===")
        grouped = df.groupby(['num_agents', 'topology']).agg({
            'rounds_to_converge': 'mean',
            'converged': 'mean'
        }).round(3)
        print(grouped)

def main():
    # 实验参数
    num_experiments = 100  # 实验次数
    num_agents_list = [2, 4, 6, 8]  # 智能体数量
    num_rounds = 10  # 最大轮数
    topologies = ['fully_connected', 'ring', 'star', 'directed_line']  # 拓扑类型
    temperatures = [0.0, 0.7]  # 温度设置
    
    all_results = []
    all_conversation_records = []
    
    # 运行实验
    for num_agents in num_agents_list:
        for topology in topologies:
            for temperature in temperatures:
                print(f"\n=== 运行实验: num_agents={num_agents}, topology={topology}, temperature={temperature} ===")
                results, conversation_records = run_llm_consensus_seeking(
                    num_experiments=num_experiments,
                    num_agents=num_agents,
                    num_rounds=num_rounds,
                    topology=topology,
                    temperature=temperature
                )
                all_results.extend(results)
                all_conversation_records.extend(conversation_records)
    
    # 保存结果
    save_results(all_results, all_conversation_records)
    
    # 分析结果
    analyze_results(all_results)

if __name__ == '__main__':
    main()