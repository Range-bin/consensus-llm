# src/agents/base_agent.py
from abc import ABC, abstractmethod

class BaseAgent(ABC):
    """智能体基类"""
    
    def __init__(self, agent_id, initial_state, personality=None):
        self.agent_id = agent_id
        self.state = initial_state
        self.personality = personality  # 'stubborn', 'suggestible', or None
        self.history = [initial_state]
        self.reasoning_history = []
    
    @abstractmethod
    def decide_next_state(self, other_states, round_num):
        """根据其他智能体状态决定下一状态"""
        pass
    
    def update_state(self, new_state, reasoning):
        """更新状态"""
        self.state = new_state
        self.history.append(new_state)
        self.reasoning_history.append(reasoning)