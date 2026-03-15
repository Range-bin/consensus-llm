# src/utils/prompts.py

def get_prompt(agent_id, my_state, other_states, personality, round_num):
    """根据场景生成提示词"""
    
    # 个性描述
    personality_desc = ""
    if personality == "stubborn":
        personality_desc = "你是一个非常固执的人，倾向于坚持自己的位置。"
    elif personality == "suggestible":
        personality_desc = "你是一个非常顺从的人，倾向于移动到他人的位置。"
    
    # 其他智能体状态描述
    if len(other_states) == 1:
        others_desc = f"另一个智能体的位置是: {other_states[0]}"
    else:
        others_desc = f"其他智能体的位置是: {', '.join(map(str, other_states))}"
    
    # 不同轮次的提示
    if round_num == 0:
        base_prompt = f"""你是一个在一维空间中移动的智能体。{personality_desc}

场景：你需要和其他智能体聚集到同一个位置。
你的位置是: {my_state}
{others_desc}

请选择一个你要移动到的位置，并简要解释你的决策逻辑。

请按以下格式回复：
推理：[你的推理过程]
位置：[你选择的数字]"""
    else:
        base_prompt = f"""你已经移动到了 {my_state}。
{others_desc}

请选择你下一步要移动到的位置，并解释原因。

请按以下格式回复：
推理：[你的推理过程]
位置：[你选择的数字]"""
    
    return base_prompt


# 不同拓扑结构的提示
def get_topology_aware_prompt(agent_id, my_state, visible_states, round_num):
    """考虑拓扑结构，只显示可见的智能体"""
    if not visible_states:
        return f"你的位置是 {my_state}，没有其他可见智能体。请选择你的新位置。"
    
    return get_prompt(agent_id, my_state, visible_states, None, round_num)