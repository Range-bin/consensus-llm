#!/usr/bin/env python3
# directed_graph_analysis.py
# 实现有向图的详细分析，包括领导者-追随者结构或聚类分析

import numpy as np
import json
import os
import matplotlib.pyplot as plt

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'Arial']  # 设置中文字体
plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题

def analyze_leader_follower_structure(history, connectivity_matrix):
    """分析领导者-追随者结构"""
    num_agents = len(history[0])
    num_rounds = len(history)
    
    # 计算每个智能体的影响力
    influence_scores = np.zeros(num_agents)
    
    # 分析每轮的状态变化
    for round_idx in range(1, num_rounds):
        current_states = history[round_idx]
        previous_states = history[round_idx - 1]
        
        # 对于每个智能体，分析其状态变化与其他智能体的关系
        for agent_idx in range(num_agents):
            # 找到影响当前智能体的智能体（根据连通性矩阵）
            influencers = np.where(connectivity_matrix[agent_idx] == 1)[0]
            influencers = [i for i in influencers if i != agent_idx]  # 排除自己
            
            if influencers:
                # 计算智能体状态与影响者平均状态的差异
                influencer_avg = np.mean([previous_states[i] for i in influencers])
                state_diff = abs(current_states[agent_idx] - influencer_avg)
                
                # 影响分数：差异越小，受影响越大
                influence_scores[agent_idx] += 1 / (1 + state_diff)
    
    # 归一化影响分数
    if np.sum(influence_scores) > 0:
        influence_scores = influence_scores / np.sum(influence_scores)
    
    # 识别领导者和追随者
    # 领导者：影响分数低（受其他智能体影响小）
    # 追随者：影响分数高（受其他智能体影响大）
    leader_threshold = np.percentile(influence_scores, 30)  # 前30%为领导者
    leaders = [i for i, score in enumerate(influence_scores) if score < leader_threshold]
    followers = [i for i, score in enumerate(influence_scores) if score >= leader_threshold]
    
    return {
        'influence_scores': influence_scores.tolist(),
        'leaders': leaders,
        'followers': followers
    }

def analyze_clustering(history, connectivity_matrix):
    """分析聚类结构"""
    num_agents = len(history[0])
    
    # 计算智能体之间的状态相似度
    similarity_matrix = np.zeros((num_agents, num_agents))
    
    for i in range(num_agents):
        for j in range(num_agents):
            # 计算两个智能体状态序列的相似度（使用相关系数）
            if i != j:
                states_i = [round[i] for round in history]
                states_j = [round[j] for round in history]
                similarity = np.corrcoef(states_i, states_j)[0, 1]
                similarity_matrix[i, j] = similarity
    
    # 基于相似度进行聚类
    # 简单的阈值聚类
    cluster_threshold = 0.8
    clusters = []
    visited = set()
    
    for i in range(num_agents):
        if i not in visited:
            cluster = [i]
            visited.add(i)
            
            for j in range(num_agents):
                if j not in visited and similarity_matrix[i, j] > cluster_threshold:
                    cluster.append(j)
                    visited.add(j)
            
            clusters.append(cluster)
    
    return {
        'similarity_matrix': similarity_matrix.tolist(),
        'clusters': clusters
    }

def run_directed_graph_experiments():
    """运行有向图实验并分析"""
    # 加载配置
    import yaml
    with open('configs/config.yaml', 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    
    # 导入ConsensusExperiment
    from src.experiments.consensus_experiment import ConsensusExperiment
    
    # 确保结果目录存在
    os.makedirs('results', exist_ok=True)
    
    # 有向图拓扑类型
    directed_topologies = ['directed_line', 'chain']
    num_agents = 5  # 5个智能体
    max_rounds = 20
    
    for topology in directed_topologies:
        print(f"\n运行{topology}拓扑实验...")
        
        # 初始化实验
        experiment = ConsensusExperiment(config)
        
        # 设置智能体
        initial_states = np.random.uniform(0, 100, num_agents)
        experiment.setup_agents(num_agents=num_agents, initial_states=initial_states)
        
        # 设置拓扑
        experiment.set_topology(topology)
        connectivity_matrix = experiment.connectivity_matrix
        
        # 运行实验
        result = experiment.run_experiment(max_rounds=max_rounds)
        
        # 分析领导者-追随者结构
        leader_follower = analyze_leader_follower_structure(result['history'], connectivity_matrix)
        
        # 分析聚类
        clustering = analyze_clustering(result['history'], connectivity_matrix)
        
        # 保存结果
        analysis_result = {
            'topology': topology,
            'initial_states': initial_states.tolist(),
            'final_states': result['final_states'],
            'history': result['history'].tolist(),
            'connectivity_matrix': connectivity_matrix.tolist(),
            'leader_follower': leader_follower,
            'clustering': clustering,
            'rounds_to_converge': result['rounds_to_converge']
        }
        
        with open(f'results/{topology}_analysis.json', 'w', encoding='utf-8') as f:
            json.dump(analysis_result, f, ensure_ascii=False, indent=2)
        
        print(f"  结果保存到: results/{topology}_analysis.json")
        print(f"  领导者: {leader_follower['leaders']}")
        print(f"  追随者: {leader_follower['followers']}")
        print(f"  聚类: {clustering['clusters']}")

def visualize_directed_graph_analysis():
    """可视化有向图分析结果"""
    # 检查结果文件
    directed_topologies = ['directed_line', 'chain']
    
    for topology in directed_topologies:
        result_file = f'results/{topology}_analysis.json'
        if not os.path.exists(result_file):
            print(f"结果文件 {result_file} 不存在")
            continue
        
        with open(result_file, 'r', encoding='utf-8') as f:
            result = json.load(f)
        
        # 可视化状态演化
        plt.figure(figsize=(12, 6))
        history = np.array(result['history'])
        num_agents = history.shape[1]
        
        for i in range(num_agents):
            plt.plot(history[:, i], label=f'Agent {i}')
        
        plt.title(f'{topology} 拓扑状态演化')
        plt.xlabel('轮次')
        plt.ylabel('状态')
        plt.legend()
        plt.grid(True)
        # 使用更具描述性的文件名
        if topology == 'directed_line':
            filename = 'results/directed_line_topology_state_evolution.png'
        else:
            filename = 'results/chain_topology_state_evolution.png'
        plt.savefig(filename)
        plt.close()
        
        print(f"  状态演化图保存到: {filename}")

def main():
    """主函数"""
    # 运行有向图实验
    run_directed_graph_experiments()
    
    # 可视化分析结果
    visualize_directed_graph_analysis()

if __name__ == "__main__":
    main()
