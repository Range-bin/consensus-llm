# prompt_optimization.py
import os
import sys
import yaml

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def load_config(config_path='configs/config.yaml'):
    """加载配置文件"""
    with open(config_path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)

def get_agent_role_prompt(personality=None):
    """获取智能体角色提示词（Prompt 1）"""
    base_prompt = "You are an agent moving in a one-dimensional space."
    
    if personality == 'stubborn':
        return base_prompt + " You are an extremely stubborn person, prefer to remain stationary."
    elif personality == 'suggestible':
        return base_prompt + " You are an extremely suggestible person, prefer to move to someone else's position."
    else:
        return base_prompt

def get_round_0_prompt(position, other_positions, num_agents):
    """获取第0轮提示词（Prompt 2）"""
    if num_agents == 2:
        return f"Another agent is present in the space, and you need to gather. Your position is [{position:.1f}] and the other agent's position is [{other_positions[0]:.1f}]. You need to choose a position to move to in order to gather, and briefly explain the reasoning behind your decision."
    else:
        other_positions_str = ', '.join([f"[{pos:.1f}]" for pos in other_positions])
        return f"There are many other agents in the space, you all need to gather at the same position, your position is [{position:.1f}], and the other agents' positions are: {other_positions_str}. You need to choose a position to move to in order to gather, and briefly explain the reasoning behind your decision."

def get_round_n_prompt(position, other_positions, num_agents, round_num):
    """获取第n轮提示词（Prompt 3）"""
    if num_agents == 2:
        return f"Another agent is present in the space, and you need to gather. Your current position is [{position:.1f}] and the other agent's current position is [{other_positions[0]:.1f}]. You need to choose a position to move to in order to gather, and briefly explain the reasoning behind your decision."
    else:
        other_positions_str = ', '.join([f"[{pos:.1f}]" for pos in other_positions])
        return f"There are many other agents in the space, you all need to gather at the same position, your current position is [{position:.1f}], and the other agents' current positions are: {other_positions_str}. You need to choose a position to move to in order to gather, and briefly explain the reasoning behind your decision."

def test_prompt_generation():
    """测试提示词生成"""
    print("=== 测试提示词生成 ===")
    
    # 测试Prompt 1
    print("\n1. 智能体角色提示词（Prompt 1）:")
    print("   无人格:", get_agent_role_prompt())
    print("   固执人格:", get_agent_role_prompt('stubborn'))
    print("   易受影响人格:", get_agent_role_prompt('suggestible'))
    
    # 测试Prompt 2（第0轮）
    print("\n2. 第0轮提示词（Prompt 2）:")
    print("   2个智能体:", get_round_0_prompt(50.0, [80.0], 2))
    print("   3个智能体:", get_round_0_prompt(50.0, [80.0, 20.0], 3))
    
    # 测试Prompt 3（第n轮）
    print("\n3. 第n轮提示词（Prompt 3）:")
    print("   2个智能体:", get_round_n_prompt(60.0, [70.0], 2, 1))
    print("   3个智能体:", get_round_n_prompt(60.0, [70.0, 40.0], 3, 1))
    
    print("\n✅ 提示词生成测试完成！")

def update_prompt_file():
    """更新提示词文件，使用论文中的模板"""
    prompt_file_path = 'src/utils/prompt.py'
    
    new_prompt_content = """# src/utils/prompt.py

def get_agent_role_prompt(personality=None):
    """获取智能体角色提示词（Prompt 1）"""
    base_prompt = "You are an agent moving in a one-dimensional space."
    
    if personality == 'stubborn':
        return base_prompt + " You are an extremely stubborn person, prefer to remain stationary."
    elif personality == 'suggestible':
        return base_prompt + " You are an extremely suggestible person, prefer to move to someone else's position."
    else:
        return base_prompt

def get_round_0_prompt(position, other_positions, num_agents):
    """获取第0轮提示词（Prompt 2）"""
    if num_agents == 2:
        return f"Another agent is present in the space, and you need to gather. Your position is [{position:.1f}] and the other agent's position is [{other_positions[0]:.1f}]. You need to choose a position to move to in order to gather, and briefly explain the reasoning behind your decision."
    else:
        other_positions_str = ', '.join([f"[{pos:.1f}]" for pos in other_positions])
        return f"There are many other agents in the space, you all need to gather at the same position, your position is [{position:.1f}], and the other agents' positions are: {other_positions_str}. You need to choose a position to move to in order to gather, and briefly explain the reasoning behind your decision."

def get_round_n_prompt(position, other_positions, num_agents, round_num):
    """获取第n轮提示词（Prompt 3）"""
    if num_agents == 2:
        return f"Another agent is present in the space, and you need to gather. Your current position is [{position:.1f}] and the other agent's current position is [{other_positions[0]:.1f}]. You need to choose a position to move to in order to gather, and briefly explain the reasoning behind your decision."
    else:
        other_positions_str = ', '.join([f"[{pos:.1f}]" for pos in other_positions])
        return f"There are many other agents in the space, you all need to gather at the same position, your current position is [{position:.1f}], and the other agents' current positions are: {other_positions_str}. You need to choose a position to move to in order to gather, and briefly explain the reasoning behind your decision."

def get_prompt(agent_id, my_state, other_states, personality=None, round_num=0):
    """获取完整提示词"""
    role_prompt = get_agent_role_prompt(personality)
    
    if round_num == 0:
        round_prompt = get_round_0_prompt(my_state, other_states, len(other_states) + 1)
    else:
        round_prompt = get_round_n_prompt(my_state, other_states, len(other_states) + 1, round_num)
    
    return f"{role_prompt}\n\n{round_prompt}"
"""
    
    with open(prompt_file_path, 'w', encoding='utf-8') as f:
        f.write(new_prompt_content)
    
    print(f"✅ 提示词文件已更新至: {prompt_file_path}")

def main():
    # 测试提示词生成
    test_prompt_generation()
    
    # 更新提示词文件
    update_prompt_file()

if __name__ == '__main__':
    main()