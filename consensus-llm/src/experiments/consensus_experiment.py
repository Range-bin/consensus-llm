# src/experiments/consensus_experiment.py
import numpy as np
from typing import List, Dict
from src.agents.llm_agent import LLMAgent

class ConsensusExperiment:
    """共识实验主类"""
    
    def __init__(self, config):
        self.config = config
        self.agents = []
        self.history = []  # 记录所有轮次的状态
        self.reasoning_history = []  # 记录推理文本
        self.connectivity_matrix = None
        
    def setup_agents(self, num_agents, initial_states=None, personalities=None):
        """初始化智能体"""
        if initial_states is None:
            # 随机初始化 0-100
            initial_states = np.random.uniform(0, 100, num_agents)
        
        if personalities is None:
            personalities = [None] * num_agents
        
        self.agents = []
        for i in range(num_agents):
            agent = LLMAgent(
                agent_id=i,
                initial_state=initial_states[i],
                personality=personalities[i],
                api_key=self.config.get('api_key'),
                base_url=self.config.get('base_url'),
                use_api=self.config.get('use_api', False),
                temperature=self.config.get('temperature', 0.0)
            )
            self.agents.append(agent)
        
        self.history = [initial_states.copy()]
        
    def set_topology(self, topology_type='fully_connected', **kwargs):
        """设置网络拓扑"""
        n = len(self.agents)
        self.connectivity_matrix = np.ones((n, n))  # 默认全连接
        
        if topology_type == 'ring':
            # 环形拓扑
            self.connectivity_matrix = np.zeros((n, n))
            for i in range(n):
                self.connectivity_matrix[i, (i-1)%n] = 1
                self.connectivity_matrix[i, (i+1)%n] = 1
                self.connectivity_matrix[i, i] = 1
                
        elif topology_type == 'star':
            # 星形拓扑（中心节点0）
            self.connectivity_matrix = np.zeros((n, n))
            self.connectivity_matrix[0, :] = 1
            self.connectivity_matrix[:, 0] = 1
            
        elif topology_type == 'directed_line':
            # 有向线（只能向前看）
            self.connectivity_matrix = np.zeros((n, n))
            for i in range(n-1):
                self.connectivity_matrix[i, i+1] = 1
            for i in range(n):
                self.connectivity_matrix[i, i] = 1
                
        elif topology_type == 'partial_connected':
            # 非全连接无向网络（如论文图8b）
            # 智能体1可以看到所有智能体，智能体2和3只能看到智能体1
            self.connectivity_matrix = np.zeros((n, n))
            # 智能体1连接所有
            self.connectivity_matrix[0, :] = 1
            self.connectivity_matrix[:, 0] = 1
            # 智能体2和3只能通过智能体1间接通信
            for i in range(n):
                self.connectivity_matrix[i, i] = 1
                
        elif topology_type == 'chain':
            # 链状有向网络（如论文图9b）
            # 智能体1 → 智能体2 → 智能体3
            self.connectivity_matrix = np.zeros((n, n))
            for i in range(n-1):
                self.connectivity_matrix[i, i+1] = 1
            for i in range(n):
                self.connectivity_matrix[i, i] = 1
        
    def get_visible_states(self, agent_id):
        """获取指定智能体能看到的其他智能体状态"""
        visible = []
        for j, agent in enumerate(self.agents):
            if self.connectivity_matrix[agent_id, j] and j != agent_id:
                visible.append(agent.state)
        return visible
    
    def run_round(self, round_num):
        """运行一轮协商"""
        new_states = []
        reasonings = []
        
        for i, agent in enumerate(self.agents):
            visible_states = self.get_visible_states(i)
            
            if visible_states:  # 有可见的智能体
                new_state, reasoning = agent.decide_next_state(visible_states, round_num)
            else:
                # 没有可见智能体，保持原位
                new_state = agent.state
                reasoning = "没有可见的其他智能体，保持当前位置"
            
            new_states.append(new_state)
            reasonings.append(reasoning)
        
        # 更新所有智能体状态
        for i, agent in enumerate(self.agents):
            agent.update_state(new_states[i], reasonings[i])
        
        self.history.append(new_states)
        
        # 记录推理文本
        self.reasoning_history.append(reasonings)
        
        return new_states, reasonings
    
    def run_experiment(self, max_rounds=10, convergence_threshold=0.1):
        """运行完整实验"""
        
        for round_num in range(max_rounds):
            new_states, _ = self.run_round(round_num)
            
            # 检查是否达成共识
            if max(new_states) - min(new_states) < convergence_threshold:
                print(f"在第 {round_num+1} 轮达成共识: {new_states[0]:.2f}")
                break
        
        return {
            'history': np.array(self.history),
            'final_states': new_states,
            'rounds_to_converge': len(self.history) - 1
        }
    
    def get_statistics(self):
        """获取实验结果统计"""
        final_states = [agent.state for agent in self.agents]
        initial_avg = np.mean(self.history[0])
        
        return {
            'initial_states': self.history[0],
            'final_states': final_states,
            'initial_average': initial_avg,
            'final_average': np.mean(final_states),
            'consensus_value': np.mean(final_states) if max(final_states)-min(final_states) < 0.1 else None,
            'converged': max(final_states)-min(final_states) < 0.1
        }