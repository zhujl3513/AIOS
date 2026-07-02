# AI OS Knowledge Graph Schema v0.1

## 图谱结构总览

本知识图谱是一个多层级、多学科的 AI 操作系统知识体系，用于指导 AIOS 的开发决策。

```
AI_OS_KNOWLEDGE_GRAPH/
├── meta/                          # 元数据
│   ├── taxonomy.json              # 学科分类树
│   ├── stats.json                 # 统计信息（论文数/项目数/总条目）
│   └── relationships.json         # 跨学科关联关系
│
├── discipline_01_os_kernels/      # 操作系统内核
│   ├── overview.md                # 该学科概述
│   ├── papers/                    # 论文摘要和关键发现
│   │   ├── paper_001.json
│   │   └── ...
│   ├── projects/                  # 开源项目分析  
│   └── insights/                  # AIOS 设计洞察
│       ├── scheduling_insights.md
│       ├── memory_management_insights.md
│       ├── filesystem_insights.md
│       └── ipc_insights.md
│
├── discipline_02_ml_dl/           # 机器学习/深度学习
│   ├── overview.md
│   ├── papers/
│   ├── projects/
│   └── insights/
│       ├── rl_for_os.md
│       ├── neural_prefetching.md
│       ├── model_quantization.md
│       └── transformer_architectures.md
│
├── discipline_03_comp_arch/       # 计算机体系结构
│   ├── overview.md
│   ├── papers/
│   ├── projects/
│   └── insights/
│       ├── cpu_architecture.md
│       ├── gpu_compute.md
│       ├── npu_acceleration.md
│       └── memory_hierarchy.md
│
├── discipline_04_distributed_sys/ # 分布式系统
│   ├── overview.md
│   ├── papers/
│   ├── projects/
│   └── insights/
│
├── discipline_05_compilers/       # 编译器设计
│   ├── overview.md
│   ├── papers/
│   ├── projects/
│   └── insights/
│
├── discipline_06_databases/       # 数据库系统
│   ├── overview.md
│   ├── papers/
│   ├── projects/
│   └── insights/
│
├── discipline_07_security_crypto/# 安全与密码学
│   ├── overview.md
│   ├── papers/
│   ├── projects/
│   └── insights/
│
├── discipline_08_formal_methods/  # 形式化方法
│   ├── overview.md
│   ├── papers/
│   ├── projects/
│   └── insights/
│       ├── hott_for_os.md
│       ├── category_theory_in_os.md
│       └── model_checking.md
│
├── discipline_09_programming_langs/# 编程语言
│   ├── overview.md
│   ├── papers/
│   ├── projects/
│   └── insights/
│
├── discipline_10_algorithms_ds/   # 算法与数据结构
│   ├── overview.md
│   ├── papers/
│   └── insights/
│
├── discipline_11_hci_ux/          # 人机交互/UI设计  
│   ├── overview.md
│   ├── papers/
│   └── insights/
│
├── discipline_12_robotics_control/# 机器人学与控制理论
│   ├── overview.md
│   ├── papers/
│   └── insights/
│
├── discipline_13_networking/      # 计算机网络
│   ├── overview.md
│   ├── papers/
│   └── insights/
│
├── discipline_14_web_platforms/   # Web平台与前端
│   ├── overview.md
│   ├── projects/
│   └── insights/
│
├── open_source_projects/          # 数百个开源项目深度分析
│   └── project_analysis.json      # 所有项目的结构化分析
│
├── ai_os_design_decisions/        # AIOS 设计决策记录
│   ├── decisions.md               # 所有决策及理由
│   ├── tradeoffs.md               # 权衡分析
│   └── references.md              # 每个决策的知识来源
│
└── skill/                         # Knowledge Graph Skill
    ├── KG_SEARCH_SKILL.md         # Skill 使用说明
    └── kg_query.py                # 知识检索脚本（可选）
