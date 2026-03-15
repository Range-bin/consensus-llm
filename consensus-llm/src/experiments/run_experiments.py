# src/experiments/run_experiments.py
import os
import yaml
import numpy as np
import pandas as pd
from datetime import datetime
from .consensus_experiment import ConsensusExperiment

def load_config(config_path='configs/config.yaml'):
    """加载配置文件"""
    with open(config_path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)

def run_experiment_batch(config):
    """批量运行实验"""
    
    results = []
    
    for exp_num in range(config['num_experiments']):
        print(f"运行实验 {exp_num + 1}/{config['num_experiments']}")
        print(f"配置: {config}")
        
        # 创建实验
        exp = ConsensusExperiment(config)
        
        # 随机初始化状态
        initial_states = np.random.uniform(0, 100, config['num_agents'])
        print(f"初始状态: {initial_states}")
        
        # 设置个性（可选）
        personalities = None
        if config.get('personality_distribution'):
            personalities = np.random.choice(
                ['stubborn', 'suggestible', None],
                size=config['num_agents'],
                p=config['personality_distribution']
            )
        print(f"个性: {personalities}")
        
        # 设置智能体
        exp.setup_agents(
            num_agents=config['num_agents'],
            initial_states=initial_states,
            personalities=personalities
        )
        
        # 设置拓扑
        exp.set_topology(config.get('topology', 'fully_connected'))
        print(f"拓扑设置完成")
        
        # 运行实验
        print("开始运行实验...")
        result = exp.run_experiment(max_rounds=config['max_rounds'])
        print(f"实验结果: {result}")
        
        # 收集统计
        stats = exp.get_statistics()
        stats['experiment_id'] = exp_num
        stats['num_agents'] = config['num_agents']
        stats['temperature'] = config.get('temperature', 0.0)
        print(f"统计结果: {stats}")
        
        results.append(stats)
        print(f"实验 {exp_num + 1} 完成")
    
    return results

def save_results(results, filename=None):
    """保存结果"""
    if filename is None:
        filename = f"results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    
    os.makedirs('data/results', exist_ok=True)
    df = pd.DataFrame(results)
    df.to_csv(f'data/results/{filename}', index=False)
    print(f"结果已保存到 data/results/{filename}")
    
    return df

def main():
    """主函数"""
    config = load_config()
    results = run_experiment_batch(config)
    df = save_results(results)
    
    # 打印基本统计
    print("\n=== 实验结果统计 ===")
    print(f"共识达成率: {df['converged'].mean()*100:.1f}%")
    print(f"平均共识值: {df['consensus_value'].mean():.2f}")
    print(f"初始平均值: {df['initial_average'].mean():.2f}")

if __name__ == '__main__':
    main()