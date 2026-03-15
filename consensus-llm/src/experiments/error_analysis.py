#!/usr/bin/env python3
# error_analysis.py
# 提取错误策略案例，分析LLM幻觉导致的错误策略

import json
import os
import re

def identify_error_strategy(reasoning, state_change, other_states):
    """识别错误策略"""
    reasoning_lower = reasoning.lower()
    
    # 错误策略识别规则
    error_patterns = [
        # 幻觉相关
        r'幻觉|hallucination|想象|imagine',
        # 不合理的计算
        r'不合理|unreasonable|错误计算|wrong calculation',
        # 与其他智能体状态无关的决策
        r'随机|random|任意|arbitrary',
        # 极端值
        r'1000|10000|0\.0001|负数|negative'
    ]
    
    # 检查推理文本中的错误模式
    for pattern in error_patterns:
        if re.search(pattern, reasoning_lower):
            return True
    
    # 检查状态变化是否合理
    if state_change is not None and other_states:
        avg_other = sum(other_states) / len(other_states)
        # 如果新状态与其他智能体平均状态相差太大，可能是错误策略
        if abs(state_change - avg_other) > 50:
            return True
    
    return False

def extract_error_cases(results_dir='results'):
    """提取错误策略案例"""
    # 确保结果目录存在
    if not os.path.exists(results_dir):
        print(f"结果目录 {results_dir} 不存在")
        return
    
    # 收集所有结果文件
    result_files = []
    for filename in os.listdir(results_dir):
        if filename.endswith('.json'):
            result_files.append(os.path.join(results_dir, filename))
    
    if not result_files:
        print("没有找到结果文件")
        return
    
    # 提取错误案例
    error_cases = []
    
    for result_file in result_files:
        print(f"\n分析文件: {os.path.basename(result_file)}")
        
        with open(result_file, 'r', encoding='utf-8') as f:
            results = json.load(f)
        
        for run_idx, run in enumerate(results):
            # 检查是否有推理历史
            if 'reasoning_history' not in run or 'history' not in run:
                continue
            
            reasoning_history = run['reasoning_history']
            state_history = run['history']
            
            # 分析每轮的推理
            for round_idx, (reasonings, states) in enumerate(zip(reasoning_history, state_history[1:])):
                # 分析每个智能体
                for agent_idx, (reasoning, state) in enumerate(zip(reasonings, states)):
                    # 计算状态变化
                    previous_state = state_history[round_idx][agent_idx]
                    state_change = state
                    
                    # 获取其他智能体的状态
                    other_states = [s for i, s in enumerate(state_history[round_idx]) if i != agent_idx]
                    
                    # 识别错误策略
                    if identify_error_strategy(reasoning, state_change, other_states):
                        error_case = {
                            'file': os.path.basename(result_file),
                            'run': run_idx + 1,
                            'round': round_idx + 1,
                            'agent': agent_idx,
                            'previous_state': previous_state,
                            'current_state': state,
                            'reasoning': reasoning,
                            'other_states': other_states
                        }
                        error_cases.append(error_case)
                        print(f"  发现错误策略: 运行{run_idx+1}, 轮次{round_idx+1}, 智能体{agent_idx}")
    
    # 保存错误案例
    if error_cases:
        with open('results/error_cases.json', 'w', encoding='utf-8') as f:
            json.dump(error_cases, f, ensure_ascii=False, indent=2)
        print(f"\n已提取 {len(error_cases)} 个错误策略案例，保存到 results/error_cases.json")
    else:
        print("\n未发现错误策略案例")

def analyze_error_patterns():
    """分析错误策略模式"""
    error_cases_file = 'results/error_cases.json'
    if not os.path.exists(error_cases_file):
        print("错误案例文件不存在，请先运行提取错误案例")
        return
    
    with open(error_cases_file, 'r', encoding='utf-8') as f:
        error_cases = json.load(f)
    
    if not error_cases:
        print("没有错误案例可分析")
        return
    
    # 分析错误类型分布
    error_types = {
        'hallucination': 0,
        'unreasonable_calculation': 0,
        'random_decision': 0,
        'extreme_value': 0,
        'other': 0
    }
    
    for case in error_cases:
        reasoning_lower = case['reasoning'].lower()
        
        if any(keyword in reasoning_lower for keyword in ['幻觉', 'hallucination', '想象', 'imagine']):
            error_types['hallucination'] += 1
        elif any(keyword in reasoning_lower for keyword in ['不合理', 'unreasonable', '错误计算', 'wrong calculation']):
            error_types['unreasonable_calculation'] += 1
        elif any(keyword in reasoning_lower for keyword in ['随机', 'random', '任意', 'arbitrary']):
            error_types['random_decision'] += 1
        elif any(keyword in reasoning_lower for keyword in ['1000', '10000', '0.0001', '负数', 'negative']):
            error_types['extreme_value'] += 1
        else:
            error_types['other'] += 1
    
    # 打印错误类型分布
    print("\n错误策略类型分布:")
    for error_type, count in error_types.items():
        percentage = (count / len(error_cases)) * 100
        print(f"  {error_type}: {count} ({percentage:.1f}%)")
    
    # 打印典型错误案例
    print("\n典型错误策略案例:")
    for i, case in enumerate(error_cases[:5]):  # 显示前5个案例
        print(f"\n案例 {i+1}:")
        print(f"  文件: {case['file']}")
        print(f"  运行: {case['run']}, 轮次: {case['round']}, 智能体: {case['agent']}")
        print(f"  前一状态: {case['previous_state']:.2f}, 当前状态: {case['current_state']:.2f}")
        print(f"  其他智能体状态: {[round(s, 2) for s in case['other_states']]}")
        print(f"  推理: {case['reasoning']}")

def main():
    """主函数"""
    # 提取错误案例
    extract_error_cases()
    
    # 分析错误模式
    analyze_error_patterns()

if __name__ == "__main__":
    main()
