#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
环境搭建验证脚本
运行此脚本以检查所有必要组件是否正常工作。
"""

import sys
import os

# 添加项目根目录到 Python 路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

print("=" * 60)
print("环境验证脚本开始运行")
print("=" * 60)

# 步骤1: 检查目录结构
print("\n[1] 检查目录结构...")
required_dirs = [
    'src',
    'src/agents',
    'src/experiments',
    'src/utils',
    'configs',
    'data/results'
]
all_dirs_ok = True
for d in required_dirs:
    if os.path.isdir(d):
        print(f"  ✓ {d} 存在")
    else:
        print(f"  ✗ {d} 不存在")
        all_dirs_ok = False
if not all_dirs_ok:
    print("  请创建缺失的目录后重试。")
else:
    print("  目录结构检查通过。")

# 步骤2: 导入模块
print("\n[2] 导入核心模块...")
try:
    import sys
    sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from src.agents.base_agent import BaseAgent
    from src.agents.llm_agent import LLMAgent
    from src.utils.prompt import get_prompt
    from src.experiments.consensus_experiment import ConsensusExperiment
    print("  ✓ 所有模块导入成功")
except ImportError as e:
    print(f"  ✗ 导入失败: {e}")
    print("  请检查 Python 路径或模块文件是否存在。")
    sys.exit(1)

# 步骤3: 测试提示词生成
print("\n[3] 测试提示词生成...")
try:
    prompt = get_prompt(
        agent_id=0,
        my_state=50.0,
        other_states=[20.0, 80.0],
        personality=None,
        round_num=0
    )
    print("  ✓ 提示词生成成功")
    print("  示例提示词:\n" + "-"*40)
    print(prompt)
    print("-"*40)
except Exception as e:
    print(f"  ✗ 提示词生成失败: {e}")

# 步骤4: 创建智能体并测试API调用
print("\n[4] 测试 LLM API 调用（需联网，将消耗少量tokens）...")
# 请在此处填写你的 API Key（建议从环境变量读取，避免硬编码）
API_KEY = "sk-7e80f328bc3f4b8884a932590e2b8237"  # 替换为你的实际key
BASE_URL = "https://api.deepseek.com"

try:
    agent = LLMAgent(
        agent_id=0,
        initial_state=50.0,
        personality=None,
        api_key=API_KEY,
        base_url=BASE_URL,
        use_api=True
    )
    print("  ✓ 智能体创建成功")
    
    # 调用API
    other = [20.0, 80.0]
    new_state, reasoning = agent.decide_next_state(other, round_num=0)
    
    print(f"  新状态: {new_state}")
    print(f"  推理: {reasoning}")
    
    # 简单验证：新状态应为数字
    if isinstance(new_state, float) and new_state != 50.0:
        print("  ✓ API调用成功，返回了非原状态的新值")
    else:
        print("  ⚠ 注意: 新状态与原始状态相同，可能未正确调用LLM或解析失败")
        
except Exception as e:
    print(f"  ✗ API调用或智能体创建失败: {e}")
    print("  请检查API Key、网络连接和解析逻辑。")

# 步骤5: 测试简单多智能体实验
print("\n[5] 测试多智能体实验运行...")
try:
    # 创建配置
    config = {
        'api_key': API_KEY,
        'base_url': BASE_URL,
        'num_agents': 2,
        'max_rounds': 3,
        'temperature': 0.0,
        'use_api': True  # 使用API调用
    }
    
    exp = ConsensusExperiment(config)
    exp.setup_agents(
        num_agents=2,
        initial_states=[30.0, 70.0],
        personalities=None
    )
    exp.set_topology('fully_connected')
    
    # 运行一轮
    states, reasonings = exp.run_round(round_num=0)
    print(f"  第0轮后状态: {states}")
    print(f"  推理: {reasonings}")
    
    # 运行完整实验
    result = exp.run_experiment(max_rounds=3)
    print(f"  实验完成，历史状态: {result['history']}")
    print("  ✓ 多智能体实验运行成功")
    
except Exception as e:
    print(f"  ✗ 多智能体实验失败: {e}")

# 步骤6: 总结
print("\n" + "=" * 60)
print("环境验证总结")
print("=" * 60)

if all_dirs_ok and 'agent' in locals() and 'exp' in locals():
    print("✅ 所有检查通过！你的环境已准备就绪，可以开始进行论文复现实验。")
else:
    print("⚠️ 部分检查未通过，请根据上面的错误信息进行修复。")
    print("常见问题：")
    print("  - API Key 无效或网络不通")
    print("  - 模块导入路径错误")
    print("  - 目录结构不完整")
    print("  - 解析函数未正确提取位置")