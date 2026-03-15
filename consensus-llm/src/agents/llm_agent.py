# src/agents/llm_agent.py
import openai
from src.agents.base_agent import BaseAgent
from src.utils.prompt import get_prompt

class LLMAgent(BaseAgent):
    """使用DeepSeek的智能体"""
    
    def __init__(self, agent_id, initial_state, personality=None, 
                 api_key=None, base_url=None, model="deepseek-chat", use_api=False, temperature=0.0):
        super().__init__(agent_id, initial_state, personality)
        
        # 配置DeepSeek客户端
        self.client = openai.OpenAI(
            api_key=api_key or "sk-7e80f328bc3f4b8884a932590e2b8237",
            base_url=base_url or "https://api.deepseek.com"
        )
        self.model = model
        self.temperature = temperature  # 从外部传入
        self.timeout = 10  # 10秒超时
        self.use_api = use_api  # 是否使用API调用
        
    def decide_next_state(self, other_states, round_num):
        """调用LLM决定下一状态"""
        
        if not self.use_api:
            # 降级策略：直接使用平均，避免API调用
            avg = (self.state + sum(other_states)) / (len(other_states) + 1)
            return avg, f"使用平均策略: {avg}"
        
        # 构建提示词
        try:
            prompt = get_prompt(
                agent_id=self.agent_id,
                my_state=self.state,
                other_states=other_states,
                personality=self.personality,
                round_num=round_num
            )
        except Exception as e:
            print(f"Agent {self.agent_id} 提示词构建失败: {e}")
            # 降级策略：使用平均
            avg = (self.state + sum(other_states)) / (len(other_states) + 1)
            return avg, f"提示词构建错误，使用平均策略: {avg}"
        
        try:
            # 调用DeepSeek API
            print(f"Agent {self.agent_id} 开始调用API")
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "你是一个在协商中寻求共识的智能体。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=self.temperature,
                timeout=self.timeout
            )
            print(f"Agent {self.agent_id} API调用成功")
            
            # 解析响应
            result = response.choices[0].message.content
            print(f"Agent {self.agent_id} 响应: {result}")
            reasoning, new_state = self._parse_response(result)
            print(f"Agent {self.agent_id} 解析结果: 推理='{reasoning}', 新状态={new_state}")
            
            return float(new_state), reasoning
            
        except Exception as e:
            print(f"Agent {self.agent_id} API调用失败: {e}")
            # 降级策略：使用平均
            avg = (self.state + sum(other_states)) / (len(other_states) + 1)
            print(f"Agent {self.agent_id} 使用平均策略: {avg}")
            return avg, f"API错误，使用平均策略: {avg}"
    
    def _parse_response(self, response):
        """解析LLM响应，提取推理和位置"""
        lines = response.strip().split('\n')
        reasoning = ""
        position = None
        
        for line in lines:
            if "推理" in line or "Reasoning" in line:
                reasoning = line.split(':', 1)[-1].strip()
            elif "位置" in line or "Position" in line:
                try:
                    position = float(line.split(':', 1)[-1].strip())
                except:
                    pass
        
        # 如果没找到，尝试启发式解析
        if position is None:
            import re
            numbers = re.findall(r'-?\d+\.?\d*', response)
            if numbers:
                position = float(numbers[-1])
            else:
                raise ValueError("无法解析位置")
        
        return reasoning, position