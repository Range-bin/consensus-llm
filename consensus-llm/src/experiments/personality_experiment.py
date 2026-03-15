#!/usr/bin/env python3
# personality_experiment.py
# 实现特定人格组合实验

import numpy as np
import json
import os
from src.experiments.consensus_experiment import ConsensusExperiment
import yaml

# 加载配置
with open('configs/config.yaml', 'r', encoding='utf-8') as f:
    config = yaml.safe_load(f)

def run_personality_experiment():
    """运行特定人格组合实验"""
    # 确保结果目录存在
    os.makedirs('results', exist_ok=True)
    
    # 实验配置
    max_rounds = 20
    convergence_threshold = 0.1
    
    # 2个智能体的三种人格组合
    two_agent_experiments = [
        {'name': 'stubborn_suggestible', 'personalities': ['stubborn', 'suggestible']},
        {'name': 'double_suggestible', 'personalities': ['suggestible', 'suggestible']},
        {'name': 'double_stubborn', 'personalities': ['stubborn', 'stubborn']}
    ]
    
    # 10个智能体的两种场景
    ten_agent_experiments = [
        {'name': 'all_suggestible', 'personalities': ['suggestible'] * 10},
        {'name': 'multiple_stubborn', 'personalities': ['stubborn', 'stubborn', 'stubborn'] + ['suggestible'] * 7}
    ]
    
    # 运行2个智能体的实验
    print("运行2个智能体的人格组合实验...")
    for exp in two_agent_experiments:
        print(f"  实验: {exp['name']}")
        
        # 运行多次实验以获得统计结果
        results = []
        for run in range(5):  # 运行5次
            print(f"    运行 {run+1}/5")
            
            # 初始化实验
            experiment = ConsensusExperiment(config)
            
            # 固定初始状态以确保可比性
            initial_states = np.array([20.0, 80.0])
            
            # 设置智能体
            experiment.setup_agents(
                num_agents=2,
                initial_states=initial_states,
                personalities=exp['personalities']
            )
            
            # 使用全连接拓扑
            experiment.set_topology('fully_connected')
            
            # 运行实验
            result = experiment.run_experiment(
                max_rounds=max_rounds,
                convergence_threshold=convergence_threshold
            )
            
            # 转换NumPy数组为Python列表
            if 'history' in result and hasattr(result['history'], 'tolist'):
                result['history'] = result['history'].tolist()
            if 'reasoning_history' in result:
                # 确保reasoning_history是可序列化的
                pass
            
            # 记录详细历史
            result['personality_combination'] = exp['personalities']
            result['run'] = run + 1
            results.append(result)
        
        # 保存结果
        with open(f'results/two_agent_{exp["name"]}.json', 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        
        print(f"  结果保存到: results/two_agent_{exp['name']}.json")
    
    # 运行10个智能体的实验
    print("\n运行10个智能体的人格组合实验...")
    for exp in ten_agent_experiments:
        print(f"  实验: {exp['name']}")
        
        # 运行多次实验以获得统计结果
        results = []
        for run in range(3):  # 运行3次
            print(f"    运行 {run+1}/3")
            
            # 初始化实验
            experiment = ConsensusExperiment(config)
            
            # 固定初始状态以确保可比性
            initial_states = np.random.uniform(0, 100, 10)
            
            # 设置智能体
            experiment.setup_agents(
                num_agents=10,
                initial_states=initial_states,
                personalities=exp['personalities']
            )
            
            # 使用全连接拓扑
            experiment.set_topology('fully_connected')
            
            # 运行实验
            result = experiment.run_experiment(
                max_rounds=max_rounds,
                convergence_threshold=convergence_threshold
            )
            
            # 转换NumPy数组为Python列表
            if 'history' in result and hasattr(result['history'], 'tolist'):
                result['history'] = result['history'].tolist()
            if 'reasoning_history' in result:
                # 确保reasoning_history是可序列化的
                pass
            
            # 记录详细历史
            result['personality_combination'] = exp['personalities']
            result['run'] = run + 1
            results.append(result)
        
        # 保存结果
        with open(f'results/ten_agent_{exp["name"]}.json', 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        
        print(f"  结果保存到: results/ten_agent_{exp['name']}.json")
    
    print("\n所有人格组合实验完成!")

if __name__ == "__main__":
    run_personality_experiment()
