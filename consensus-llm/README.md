# LLM-based 多智能体共识算法实验

## 项目概述

本项目实现了基于LLM（大语言模型）的多智能体共识算法，复现了论文中的关键实验和分析。项目通过模拟不同网络拓扑、智能体人格组合和策略，研究LLM在共识形成过程中的行为和性能。

## 目录结构

```
consensus-llm/
├── configs/              # 配置文件
│   └── config.yaml       # 主配置文件（API密钥、模型参数等）
├── data/                 # 旧数据和结果
│   └── results/          # 旧实验结果和图表
├── src/                  # 源代码
│   ├── agents/           # 智能体相关代码
│   │   ├── base_agent.py # 基础智能体类
│   │   └── llm_agent.py  # LLM智能体实现
│   ├── experiments/      # 实验相关代码
│   │   ├── consensus_experiment.py # 共识实验主类
│   │   ├── personality_experiment.py # 人格组合实验
│   │   ├── strategy_analysis.py # 策略分析
│   │   ├── error_analysis.py # 错误策略分析
│   │   ├── directed_graph_analysis.py # 有向图分析
│   │   └── topology_analysis.py # 拓扑分析
│   └── utils/            # 工具函数
│       ├── prompt.py      # 提示词生成
│       ├── paper_style_visualization.py # 论文风格可视化
│       └── prompt_optimization.py # 提示词优化
├── results/              # 实验结果和图表
├── README.md             # 项目文档
└── requirement.txt       # 依赖文件
```

## 算法实现

本项目实现了论文中的共识算法，核心步骤如下：

1. **初始化**：创建指定数量的智能体，设置初始状态和人格
2. **网络拓扑**：设置智能体之间的连接关系（全连接、环形、星形、有向线等）
3. **协商过程**：智能体根据可见其他智能体的状态，通过LLM生成新的状态
4. **收敛检查**：检查智能体状态是否达到共识
5. **结果分析**：分析共识值、收敛速度、策略分布等

### 关键实现细节

- **智能体决策**：每个智能体通过LLM生成推理文本和新状态
- **网络拓扑**：支持多种拓扑结构，包括全连接、环形、星形、有向线、部分连接和链状
- **人格影响**：智能体可以具有不同人格（固执、易受影响），影响其决策行为
- **策略分析**：分析智能体采用的策略（平均、易受影响、固执、错误）
- **错误检测**：检测LLM幻觉导致的错误策略

## 实验设计

### 1. 特定人格组合实验

**实验目的**：研究不同人格组合对共识形成的影响

**实现文件**：`personality_experiment.py`

**实验场景**：
- 2个智能体的三种人格组合：
  - 固执 + 易受影响
  - 双易受影响
  - 双固执
- 10个智能体的两种场景：
  - 全部易受影响
  - 多个固执（3个固执 + 7个易受影响）

**结果文件**：
- `results/two_agent_stubborn_suggestible.json`
- `results/two_agent_double_suggestible.json`
- `results/two_agent_double_stubborn.json`
- `results/ten_agent_all_suggestible.json`
- `results/ten_agent_multiple_stubborn.json`

### 2. 策略分析实验

**实验目的**：分析智能体在共识过程中采用的策略

**实现文件**：`strategy_analysis.py`

**分析内容**：
- 识别智能体采用的策略类型
- 统计策略分布
- 分析策略与人格的关系

**结果文件**：
- 策略分布图表：`results/strategy_distribution.png`

### 3. 错误策略分析实验

**实验目的**：识别和分析LLM幻觉导致的错误策略

**实现文件**：`error_analysis.py`

**分析内容**：
- 识别错误策略案例
- 分类错误类型（幻觉、不合理计算、随机决策、极端值）
- 分析错误策略的分布

**结果文件**：
- `results/error_cases.json`（错误案例）
- `results/error_strategy_distribution.png`（错误策略分布图表）

### 4. 有向图分析实验

**实验目的**：研究有向网络拓扑中的领导者-追随者结构和聚类现象

**实现文件**：`directed_graph_analysis.py`

**分析内容**：
- 分析有向线和链状拓扑中的状态演化
- 识别领导者和追随者
- 分析聚类结构

**结果文件**：
- `results/directed_line_analysis.json`
- `results/chain_analysis.json`
- `results/directed_line_state_evolution.png`
- `results/chain_state_evolution.png`

### 5. 论文风格可视化实验

**实验目的**：生成与论文一致的图表，便于论文撰写和结果展示

**实现文件**：`paper_style_visualization.py`

**生成图表**：
- `results/personality_combination_comparison.png`（人格组合对比）
- `results/strategy_distribution.png`（策略分布）
- `results/error_strategy_distribution.png`（错误策略分布）

## 运行指南

### 1. 配置环境

1. 安装依赖：
   ```bash
   pip install -r requirements.txt
   ```

2. 配置API密钥：
   - 编辑 `configs/config.yaml` 文件，设置API密钥和基础URL

### 2. 运行实验

1. **人格组合实验**：
   ```bash
   python src/experiments/personality_experiment.py
   ```

2. **策略分析**：
   ```bash
   python src/experiments/strategy_analysis.py
   ```

3. **错误策略分析**：
   ```bash
   python src/experiments/error_analysis.py
   ```

4. **有向图分析**：
   ```bash
   python src/experiments/directed_graph_analysis.py
   ```

5. **论文风格可视化**：
   ```bash
   python src/utils/paper_style_visualization.py
   ```

## 结果分析

### 人格组合影响
- **双易受影响**：通常能快速达成共识，共识值接近初始状态的平均值
- **固执 + 易受影响**：易受影响的智能体会向固执智能体的状态靠拢
- **双固执**：可能难以达成共识，或共识值取决于初始状态

### 策略分布
- **平均策略**：最常见，智能体倾向于取所有可见状态的平均值
- **固执策略**：固执人格的智能体更倾向于保持自己的状态
- **错误策略**：由LLM幻觉导致，表现为不合理的状态选择

### 网络拓扑影响
- **全连接**：收敛速度最快，信息传播最充分
- **环形**：收敛速度适中
- **星形**：中心节点对共识形成起关键作用
- **有向线**：可能形成领导者-追随者结构，收敛速度较慢

### 错误策略分析
- **幻觉**：LLM生成与事实不符的推理
- **不合理计算**：数学计算错误
- **随机决策**：无逻辑的随机选择
- **极端值**：选择明显不合理的极端状态值

## 结果文件说明

### results目录（主要实验结果）
- **人格组合实验结果**：
  - `two_agent_stubborn_suggestible.json` - 2个智能体（固执+易受影响）实验结果
  - `two_agent_double_suggestible.json` - 2个智能体（双易受影响）实验结果
  - `two_agent_double_stubborn.json` - 2个智能体（双固执）实验结果
  - `ten_agent_all_suggestible.json` - 10个智能体（全易受影响）实验结果
  - `ten_agent_multiple_stubborn.json` - 10个智能体（多固执）实验结果

- **有向图分析结果**：
  - `directed_line_analysis.json` - 有向线拓扑分析结果
  - `chain_analysis.json` - 链状拓扑分析结果
  - `directed_line_topology_state_evolution.png` - 有向线拓扑状态演化图
  - `chain_topology_state_evolution.png` - 链状拓扑状态演化图

- **论文风格图表**：
  - `personality_combination_comparison.png` - 人格组合对比图表
  - `strategy_distribution.png` - 策略分布图表
  - `error_strategy_distribution.png` - 错误策略分布图表

### data/results目录（旧实验结果）
- **智能体数量影响**：
  - `agent_number_effect.png` - 智能体数量对共识值的影响

- **拓扑对比**：
  - `topology_comparison.png` - 不同网络拓扑的收敛速度对比

- **人格组合结果**：
  - `personality_combination_results.png` - 不同人格组合的实验结果

- **策略分析**：
  - `strategy_analysis_example.png` - 策略分析示例
  - `strategy_distribution.png` - 策略分布
  - `strategy_examples.txt` - 策略示例文本

- **有向图分析**：
  - `directed_line_behavior_20260315_110750.png` - 有向线行为分析
  - `influence_distribution_20260315_110750.png` - 影响力分布

- **实验数据**：
  - `consensus_results_*.csv` - 共识实验结果
  - `personality_results_*.csv` - 人格实验结果
  - `topology_results_*.csv` - 拓扑实验结果
  - `directed_line_results_*.csv` - 有向线实验结果
  - `specific_personality_results_*.csv` - 特定人格实验结果

## 技术亮点

1. **模块化设计**：代码结构清晰，便于扩展和维护
2. **多种网络拓扑**：支持多种网络结构，便于研究拓扑对共识的影响
3. **人格模型**：实现了不同人格的智能体，研究人格对决策的影响
4. **策略分析**：自动识别和分析智能体采用的策略
5. **错误检测**：识别和分析LLM幻觉导致的错误策略
6. **论文风格可视化**：生成与论文一致的图表，便于论文撰写

## 未来改进方向

1. **更多人格类型**：扩展人格模型，增加更多人格类型
2. **更复杂的网络拓扑**：研究更复杂的网络结构对共识的影响
3. **多轮协商**：实现更复杂的多轮协商机制
4. **真实世界应用**：将模型应用到真实世界的决策场景
5. **模型优化**：优化LLM提示词，减少错误策略的发生

## 结论

本项目成功实现了基于LLM的多智能体共识算法，复现了论文中的关键实验和分析。通过对不同人格组合、网络拓扑和策略的研究，我们深入了解了LLM在共识形成过程中的行为和性能。实验结果表明，LLM能够有效地参与共识协商，但也存在幻觉等问题需要解决。

项目的模块化设计和丰富的分析工具为进一步研究和应用提供了良好的基础。