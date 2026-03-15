# src/utils/visualization.py
import matplotlib.pyplot as plt
import numpy as np

def plot_consensus_process(history, title="Consensus Seeking Process"):
    """绘制共识过程"""
    plt.figure(figsize=(10, 6))
    
    history = np.array(history)
    n_agents = history.shape[1]
    
    for i in range(n_agents):
        plt.plot(history[:, i], 'o-', label=f'Agent {i+1}', markersize=8)
    
    plt.xlabel('Round')
    plt.ylabel('State')
    plt.title(title)
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    return plt.gcf()

def plot_statistics_boxplot(results_df):
    """绘制箱线图"""
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    
    # 按智能体数量分组
    for n_agents in sorted(results_df['num_agents'].unique()):
        data = results_df[results_df['num_agents'] == n_agents]
        axes[0].boxplot(data['final_average'], positions=[n_agents])
    
    axes[0].set_xlabel('Number of Agents')
    axes[0].set_ylabel('Final Consensus Value')
    axes[0].set_title('Impact of Agent Number')
    axes[0].grid(True, alpha=0.3)
    
    # 收敛率
    convergence_rate = results_df.groupby('num_agents')['converged'].mean()
    axes[1].bar(convergence_rate.index, convergence_rate.values)
    axes[1].set_xlabel('Number of Agents')
    axes[1].set_ylabel('Convergence Rate')
    axes[1].set_title('Convergence Rate by Agent Number')
    axes[1].grid(True, alpha=0.3)
    
    plt.tight_layout()
    return fig