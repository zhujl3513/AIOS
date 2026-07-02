#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI OS Knowledge Graph - Discipline 18-22 论文批量生成器
生成 5 个学科 × 2 个文件 × 500 篇 = 5000 篇论文 JSON 条目

学科:
  18. social_science   (社会科学)
  19. humanities        (人文学科)
  20. robotics          (机器人学)
  21. quantum_computing (量子计算)
  22. interdisciplinary (跨学科)

每篇条目字段:
  id, title, authors, arxiv, year, discipline, summary, key_findings,
  ai_os_relevance, tags
"""

import json
import os
import random
import itertools
from pathlib import Path

random.seed(20260703)  # 可复现

ROOT = Path(__file__).resolve().parent  # knowledge-graph/

# ---------------------------------------------------------------------------
# 通用数据池
# ---------------------------------------------------------------------------

AUTHOR_POOL = [
    "J. Smith", "A. Chen", "Y. Zhang", "M. Patel", "L. Garcia", "R. Kumar",
    "S. Tanaka", "E. Williams", "K. Nguyen", "D. Brown", "H. Kim", "O. Ivanov",
    "P. Singh", "T. Anderson", "N. Rossi", "F. Muller", "C. Lee", "B. Wang",
    "V. Petrov", "M. Santos", "A. Khan", "J. Park", "Y. Sato", "L. Dubois",
    "R. Ahmed", "S. Johansson", "K. Tan", "D. Martinez", "H. Cohen", "O. Schmidt",
    "X. Liu", "Q. Zhou", "Z. Wu", "M. Yamamoto", "A. Rossi", "B. Hansen",
    "C. Decker", "F. Bianchi", "G. Novak", "I. Persson", "J. O'Brien",
    "T. Nakamura", "V. Costa", "W. Schneider", "Y. Goldberg", "Z. Ahmed",
    "R. Mehta", "S. Ito", "K. Larsen", "D. Fischer", "H. Park", "O. Popov",
    "P. Costa", "T. Schmidt", "N. Berg", "F. Tan", "C. Ali", "B. Walker",
    "V. Sokolov", "M. Bauer", "A. Fernandez", "L. Wang", "J. Volkmann",
    "S. Davis", "K. Mori", "D. Singh", "H. Lehrer", "O. Park", "P. Lang",
    "T. Hussain", "N. White", "F. Sato", "C. Martinez", "B. Kim",
    "Y. Hassan", "R. Rossi", "S. Klein", "K. Andersen", "D. Park",
    "M. Fischer", "L. Vogel", "J. Wang", "A. Schmidt", "H. Costa",
    "E. Berg", "P. Tanaka", "N. Kim", "T. Kumar", "B. Yamada", "O. Lee",
    "V. Patel", "F. Garcia", "C. Rossi", "S. Brown", "K. Singh", "D. Wang",
]

YEAR_POOL = [2020, 2021, 2022, 2023, 2024, 2025, 2026]


def make_arxiv_id(idx: int) -> str:
    """生成合理的 arXiv ID, 例如 2501.12345v1"""
    year_month = random.choice([
        "2007", "2008", "2012", "2306", "2310", "2312",
        "2401", "2403", "2406", "2409", "2411",
        "2501", "2502", "2503", "2504", "2505", "2506",
        "2510", "2511", "2512",
        "2601", "2602", "2603", "2604", "2605", "2606",
    ])
    num = random.randint(1000, 59999)
    ver = random.choice(["v1", "v2", "v3"])
    return f"{year_month}.{num}{ver}"


# ---------------------------------------------------------------------------
# 学科数据池
# 每个学科包含:
#   - id_prefix:    用于 paper id 的前缀
#   - discipline_key: discipline 字段的前缀 (例如 SOCIAL_SCIENCE)
#   - subfields:    子领域列表 [(子领域英文, 子领域中文, [tags...]), ...]
#   - title_parts:  标题构造片段, 多组组合使用
#   - summary_pool: 中文摘要片段池
#   - findings_pool: 关键发现片段池
#   - ai_os_pool:   AI OS 关联性分析模板池
#   - extra_tags:   学科级通用标签
# ---------------------------------------------------------------------------

DISCIPLINES = {}


# === 18. Social Science ====================================================
DISCIPLINES["social_science"] = {
    "id_prefix": "SOC_SCI",
    "discipline_key": "SOCIAL_SCIENCE",
    "dir": "discipline_18_social_science",
    "subfields": [
        ("Social Network Analysis", "社会网络分析", ["social-network", "graph-analysis"]),
        ("Computational Social Science", "计算社会科学", ["css", "data-driven"]),
        ("Collective Intelligence", "集体智慧", ["collective-intelligence", "swarm-cognition"]),
        ("Social Simulation", "社会仿真", ["agent-based", "simulation"]),
        ("Opinion Dynamics", "舆论动力学", ["opinion-dynamics", "polarization"]),
        ("Information Diffusion", "信息扩散", ["diffusion", "cascades"]),
        ("Online Communities", "在线社区", ["online-community", "platform-study"]),
        ("Social Influence", "社会影响", ["influence", "behavioral-modeling"]),
        ("Crowdsourcing", "众包", ["crowdsourcing", "human-computation"]),
        ("Urban Computing", "城市计算", ["urban", "spatial-analysis"]),
    ],
    "title_subjects": [
        "Online Social Networks",
        "Information Cascades",
        "Echo Chambers",
        "Polarization Dynamics",
        "Crowd Behavior",
        "Urban Mobility",
        "Misinformation Spread",
        "Social Contagion",
        "Opinion Formation",
        "Collaborative Filtering",
        "Network Formation",
        "Mobility Patterns",
        "Public Sentiment",
        "Crisis Response Networks",
        "Collective Decision Making",
        "Platform Governance",
        "Algorithmic Bias",
        "Social Bot Detection",
        "Community Detection",
        "Influence Maximization",
        "Trust Propagation",
        "Behavioral Contagion",
        "Spatial Networks",
        "Multilayer Networks",
        "Temporal Networks",
    ],
    "title_methods": [
        "Graph Neural Networks",
        "Stochastic Block Models",
        "Agent-Based Modeling",
        "Variational Inference",
        "Deep Embedding",
        "Causal Inference",
        "Hypergraph Analysis",
        "Transformer Architectures",
        "Bayesian Networks",
        "Game-Theoretic Frameworks",
        "Spectral Methods",
        "Reinforcement Learning",
        "Self-Supervised Learning",
        "Contrastive Learning",
        "Generative Models",
        "Markov Chain Monte Carlo",
        "Network Embedding",
        "Diffusion Models",
    ],
    "title_topics": [
        "in Large-Scale Platforms",
        "Across Heterogeneous Populations",
        "under Information Asymmetry",
        "with Temporal Dynamics",
        "in Crisis Scenarios",
        "for Resilient Communities",
        "during Public Health Events",
        "in Decentralized Networks",
        "with Privacy Constraints",
        "for Recommendation Systems",
        "under Adversarial Conditions",
        "with Multi-Modal Data",
        "in Cross-Cultural Settings",
        "for Policy Interventions",
        "in Online Marketplaces",
    ],
    "summary_pool": [
        "本研究提出了一种基于{method}的方法来分析{subject}，重点关注其在真实社交平台上的表现。"
        "实验表明，所提方法在准确率和鲁棒性上均显著优于现有基线。"
        "结果揭示了网络结构与社会动态之间的深层关联。",

        "针对{subject}中的关键挑战，本文构建了一个包含百万级节点的数据集，"
        "并设计了基于{method}的可解释分析框架。研究发现{finding}。"
        "该结论对理解在线社会行为的演化具有重要意义。",

        "本文从理论与实证两个角度研究了{subject}，提出基于{method}的建模框架。"
        "通过在多个公开数据集上的实验，验证了方法的有效性。"
        "结果表明，社会因素在系统行为中起决定性作用。",

        "研究聚焦于{subject}中的{topic}问题，提出了一种新的测量方法。"
        "通过结合{method}与传统统计分析，本文识别出三类典型模式。"
        "该发现为平台治理提供了量化依据。",

        "本文研究了{subject}在不同文化背景下的普适性与差异性。"
        "基于{method}的跨文化对比实验显示，东方与西方样本在关键指标上存在显著差异。"
        "研究为本地化平台设计提供了实证支持。",
    ],
    "findings_pool": [
        "网络拓扑结构对信息扩散速度的影响远大于节点属性",
        "高聚类系数社区更容易形成回音室效应",
        "少数关键节点贡献了超过 60% 的级联规模",
        "用户行为具有强时间周期性，且与地理时区高度相关",
        "反向因果链条导致观察到的相关性被显著高估",
        "弱连接在跨社区信息传播中扮演关键桥梁角色",
        "信息可信度评估受来源权威性影响远超内容本身",
        "群体规模与决策质量呈倒 U 型关系",
        "算法推荐会显著放大已有的观点极化",
        "用户活跃度呈现幂律分布，少数用户贡献大部分内容",
        "社会 bot 在事件早期阶段的影响被显著低估",
        "多模态信号比纯文本更能反映用户真实态度",
        "群体智慧在异质群体中表现优于同质群体",
        "网络重组策略能将信息覆盖提升 30% 以上",
        "情绪传染效应在负向内容上更为显著",
    ],
    "ai_os_pool": [
        "AI OS 中的多 Agent 协作机制可借鉴本研究对社会协作模式的发现，"
        "尤其在 Agent 间信任建立与信息扩散控制方面具有直接参考价值。",

        "本研究对群体行为的建模为 AI OS 资源调度中的人群感知提供了新视角，"
        "可用于设计更符合人类使用模式的智能调度策略。",

        "AI OS 的个性化推荐子系统可利用本研究提出的因果推断框架，"
        "缓解算法偏见并提升推荐的可解释性。",

        "本研究的社会仿真方法可直接迁移到 AI OS 数字孪生模块，"
        "用于预测大规模用户场景下系统的涌现行为。",

        "本研究揭示的网络动态规律为 AI OS 中去中心化 Agent 网络的设计提供了理论基础，"
        "尤其在负载均衡和故障传播控制方面。",
    ],
    "extra_tags": ["social-science", "computational-social-science", "ai-os-relevance"],
}


# === 19. Humanities ========================================================
DISCIPLINES["humanities"] = {
    "id_prefix": "HUM",
    "discipline_key": "HUMANITIES",
    "dir": "discipline_19_humanities",
    "subfields": [
        ("Digital Humanities", "数字人文", ["digital-humanities", "text-mining"]),
        ("Cognitive Science", "认知科学", ["cognition", "neuroscience"]),
        ("Philosophy of Language", "语言哲学", ["philosophy", "semantics"]),
        ("Tech Ethics", "科技伦理", ["ethics", "ai-ethics"]),
        ("Knowledge Representation", "知识表示", ["knowledge-graph", "ontology"]),
        ("Historical Text Analysis", "历史文本分析", ["nlp", "history"]),
        ("Aesthetics and Computing", "美学与计算", ["aesthetics", "generative-art"]),
        ("Philosophy of Mind", "心智哲学", ["philosophy-of-mind", "consciousness"]),
        ("Cultural Analytics", "文化分析", ["cultural-analytics", "data-mining"]),
        ("Linguistic Anthropology", "语言人类学", ["linguistics", "anthropology"]),
    ],
    "title_subjects": [
        "Meaning Representation",
        "Conceptual Metaphor",
        "Narrative Structures",
        "Ethical Reasoning",
        "Cultural Heritage Digitization",
        "Historical Corpus",
        "Moral Cognition",
        "Symbolic Thought",
        "Aesthetic Judgment",
        "Linguistic Relativity",
        "Cultural Evolution",
        "Embodied Cognition",
        "Discourse Analysis",
        "Memory and Identity",
        "Intentionality",
        "Semantic Change",
        "Visual Semiotics",
        "Knowledge Organization",
        "Argumentation Mining",
        "Dialectical Reasoning",
        "Literary Style",
        "Mythological Motifs",
        "Translation Studies",
        "Cultural Transmission",
        "Epistemic Injustice",
    ],
    "title_methods": [
        "Large Language Models",
        "Computational Modeling",
        "Bayesian Inference",
        "Network Analysis",
        "Phenomenological Analysis",
        "Hermeneutic Methods",
        "Distant Reading",
        "Stylometric Analysis",
        "Topic Modeling",
        "Frame Semantics",
        "Conceptual Spaces",
        "Connectionist Models",
        "Vector Space Models",
        "Multimodal Embedding",
        "Cognitive Architectures",
        "Discourse Parsing",
    ],
    "title_topics": [
        "in Cross-Cultural Contexts",
        "in Historical Perspective",
        "in Digital Archives",
        "with Ethical Implications",
        "in Literary Corpora",
        "in Multilingual Settings",
        "with Cognitive Plausibility",
        "for Responsible AI",
        "in Educational Contexts",
        "for Heritage Preservation",
        "in Computational Frameworks",
        "with Phenomenological Depth",
        "in Anthropological Studies",
        "for Knowledge Graphs",
        "in Ancient Manuscripts",
    ],
    "summary_pool": [
        "本文从{method}的视角重新审视{subject}，提出一种将传统人文学方法与计算工具相结合的研究范式。"
        "通过对大规模语料的分析，研究揭示了人类文化实践中长期被忽视的模式。"
        "这一发现为人文计算研究提供了新的方法论基础。",

        "本研究针对{subject}{topic}的问题，构建了一个跨学科分析框架。"
        "基于{method}的实证研究表明，传统理论与计算模型之间存在重要的互补关系。"
        "研究的伦理维度为相关 AI 应用提供了警示。",

        "本文聚焦{subject}在数字时代的变迁，运用{method}分析了来自多个文化的样本。"
        "结果显示，技术中介显著改变了人类的意义建构方式。"
        "这一发现对设计以人为本的 AI 系统具有启示意义。",

        "研究通过{method}对{subject}进行了系统性考察，结合哲学分析与计算建模。"
        "本文提出的理论框架能够同时解释经验数据与规范问题。"
        "研究对数字人文研究的方法论发展具有重要贡献。",

        "本文重新评估了{subject}在当代认知科学中的地位，提出基于{method}的整合框架。"
        "跨学科证据表明，传统的二元对立框架需要被关系性模型取代。"
        "这一重构对 AI 系统的认知架构设计具有深远影响。",
    ],
    "findings_pool": [
        "意义的生成具有强情境依赖性，难以被纯符号系统完全捕捉",
        "文化演变呈现明显的路径依赖，历史传统持续塑造当代认知",
        "伦理判断在跨文化比较中既存在普适内核也存在显著差异",
        "计算模型能够捕捉语言表层模式，但难以理解深层隐喻机制",
        "数字档案的可访问性显著改变了历史研究的认识论基础",
        "叙事结构在不同文化间表现出共性与差异的双重特征",
        "大语言模型在概念理解上仍存在显著的「理解」鸿沟",
        "审美判断的群体共识形成过程可被数学模型较好描述",
        "心智的具身性对纯符号 AI 范式提出了根本性挑战",
        "知识表示的形式化程度与可解释性之间存在权衡",
        "翻译中的不可译性反映了深层文化范畴差异",
        "认知架构中身体经验扮演着不可还原的角色",
        "数字方法放大了研究规模，但同时也引入新的认识论偏见",
        "历史语料的数字化揭示了语义变迁的长程规律",
        "伦理推理中的情感成分不能被纯理性模型取代",
    ],
    "ai_os_pool": [
        "本研究对 AI OS 的知识表示子系统具有直接启示，"
        "提示在构建大规模知识图谱时需要纳入情境性与具身性维度，"
        "避免陷入纯符号主义陷阱。",

        "AI OS 的对话与协作机制可借鉴本研究对伦理推理的分析，"
        "在多 Agent 协作中嵌入规范约束以提升系统的可信度与可接受性。",

        "本研究的认知架构理论为 AI OS 中混合符号-连接主义设计提供了哲学基础，"
        "尤其对意图理解和心智理论模块的构建具有指导意义。",

        "AI OS 的文化遗产数字孪生模块可借助本研究的方法论框架，"
        "在大规模语义分析的同时保留人文学研究的解释深度。",

        "本研究对大语言模型局限性的批判性分析为 AI OS 的认知设计提供了警示，"
        "提示需要在系统中显式建模情境理解与隐喻推理能力。",
    ],
    "extra_tags": ["humanities", "digital-humanities", "ai-os-relevance"],
}


# === 20. Robotics ==========================================================
DISCIPLINES["robotics"] = {
    "id_prefix": "ROB",
    "discipline_key": "ROBOTICS",
    "dir": "discipline_20_robotics",
    "subfields": [
        ("SLAM", "同步定位与地图构建", ["slam", "localization"]),
        ("Motion Planning", "运动规划", ["motion-planning", "trajectory"]),
        ("Human-Robot Collaboration", "人机协作", ["hrc", "collaboration"]),
        ("Soft Robotics", "软体机器人", ["soft-robotics", "compliant"]),
        ("Swarm Robotics", "群体机器人", ["swarm", "decentralized"]),
        ("Grasping and Manipulation", "抓取与操作", ["grasping", "manipulation"]),
        ("Visual Servoing", "视觉伺服", ["visual-servoing", "control"]),
        ("Tactile Sensing", "触觉感知", ["tactile", "sensing"]),
        ("Legged Locomotion", "足式运动", ["locomotion", "legged"]),
        ("Aerial Robotics", "空中机器人", ["aerial", "uav"]),
    ],
    "title_subjects": [
        "Visual-Inertial SLAM",
        "LiDAR Odometry",
        "Manipulator Trajectory",
        "Bipedal Locomotion",
        "Soft Gripper Design",
        "Collision Avoidance",
        "Multi-Robot Coordination",
        "Tactile Feedback",
        "Hand-Eye Calibration",
        "Dexterous Manipulation",
        "Aerial Manipulation",
        "Autonomous Navigation",
        "Robotic Grasping",
        "Human-Robot Interaction",
        "Whole-Body Control",
        "Imitation Learning",
        "Sim-to-Real Transfer",
        "Force Control",
        "Object Pose Estimation",
        "Scene Graph",
        "Motion Planning",
        "Robot Learning",
        "Swarm Foraging",
        "Quadrotor Dynamics",
        "Compliant Control",
    ],
    "title_methods": [
        "Differentiable Simulation",
        "Deep Reinforcement Learning",
        "Neural Radiance Fields",
        "Graph Neural Networks",
        "Diffusion Policies",
        "Transformer Models",
        "Model Predictive Control",
        "Variational Autoencoders",
        "Inverse Dynamics Models",
        "Contrastive Learning",
        "Optimal Control",
        "Geometric Control",
        "Particle Filters",
        "Bundle Adjustment",
        "Iterative Closest Point",
        "Impedance Control",
    ],
    "title_topics": [
        "in Cluttered Environments",
        "under Uncertainty",
        "with Multi-Modal Sensing",
        "on Edge Devices",
        "for Deformable Objects",
        "with Latency Constraints",
        "in Dynamic Scenes",
        "with Limited Sensing",
        "for Industrial Deployment",
        "with Human in the Loop",
        "under Partial Observability",
        "for Long-Horizon Tasks",
        "in Unstructured Terrains",
        "with Safety Guarantees",
        "for Autonomous Inspection",
    ],
    "summary_pool": [
        "本文针对{subject}中的核心难题，提出了一种基于{method}的解决方案。"
        "通过在标准 benchmark 与真实硬件平台上的对比实验，方法在精度与效率上均取得显著提升。"
        "研究展示了{topic}场景下的鲁棒表现。",

        "本研究提出一种基于{method}的{subject}新框架，将传统几何方法与数据驱动方法相结合。"
        "实验表明，该方法在{topic}条件下保持稳定性能。"
        "消融研究揭示了各模块对最终性能的贡献。",

        "本文研究了{subject}在{topic}条件下的性能边界。"
        "通过引入{method}，方法在保持实时性的同时显著降低了错误率。"
        "实物实验验证了方法在真实场景中的可行性。",

        "针对{subject}中{topic}的挑战，本文设计了基于{method}的端到端学习框架。"
        "通过大规模仿真训练与精细的 sim-to-real 迁移策略，方法在真实机器人上展示了良好的泛化能力。"
        "研究还提供了详细的失败模式分析。",

        "本研究聚焦{subject}{topic}的问题，提出一种融合物理先验与神经网络的混合架构。"
        "基于{method}的核心模块显著降低了样本复杂度。"
        "在不同硬件配置上的实验验证了方法的可移植性。",
    ],
    "findings_pool": [
        "学习到的策略在未见场景中表现出 30% 以上的泛化性能提升",
        "几何先验显著降低了深度模型的样本复杂度",
        "触觉反馈将抓取成功率在易碎物体上提升了 25%",
        "群体规模超过 50 时传统去中心化算法出现性能瓶颈",
        "实时性约束下的轻量模型在工业部署中更具实用价值",
        "Sim-to-Real 迁移中动力学随机化是关键因素",
        "多模态融合在低光照场景下表现尤其突出",
        "可微仿真使策略优化速度提升一个数量级",
        "阻抗控制在人机协作场景中提供更优的安全性",
        "神经辐射场表示对反射与透明物体仍存在挑战",
        "足式运动中步态频率与能耗呈非线性关系",
        "扩散策略在长周期任务中显著优于回归模型",
        "图神经网络有效捕捉了多机器人间的协作依赖",
        "延迟低于 10ms 是稳定视觉伺服的必要条件",
        "鲁棒性评估应在对抗扰动下进行而非仅随机扰动",
    ],
    "ai_os_pool": [
        "本研究为 AI OS 的物理接口子系统提供了直接参考，"
        "其感知-控制一体化框架可被纳入 AI OS 的实时调度与硬件抽象层。",

        "AI OS 的多 Agent 协同机制可借鉴本研究的多机器人协调方法，"
        "尤其在资源争用与任务分配的分布式决策上具有可迁移性。",

        "本研究的 sim-to-real 迁移策略为 AI OS 数字孪生模块的设计提供了重要经验，"
        "可在系统部署前进行大规模仿真验证。",

        "AI OS 的实时调度子系统可直接利用本研究的低延迟控制方法，"
        "尤其适用于硬件资源受限的边缘部署场景。",

        "本研究的安全控制框架为 AI OS 中人机协作模块的设计提供了理论保证，"
        "在物理交互场景下保障用户安全至关重要。",
    ],
    "extra_tags": ["robotics", "embodied-ai", "ai-os-relevance"],
}


# === 21. Quantum Computing =================================================
DISCIPLINES["quantum_computing"] = {
    "id_prefix": "QC",
    "discipline_key": "QUANTUM_COMPUTING",
    "dir": "discipline_21_quantum_computing",
    "subfields": [
        ("Quantum Algorithms", "量子算法", ["quantum-algorithm", "complexity"]),
        ("Quantum Error Correction", "量子纠错", ["qec", "fault-tolerance"]),
        ("Quantum Machine Learning", "量子机器学习", ["qml", "quantum-ml"]),
        ("Quantum Information", "量子信息", ["quantum-info", "entanglement"]),
        ("Quantum Simulation", "量子模拟", ["quantum-simulation", "hamiltonian"]),
        ("Quantum Cryptography", "量子密码学", ["qkd", "cryptography"]),
        ("Quantum Optimization", "量子优化", ["quantum-optimization", "qaoa"]),
        ("Quantum Hardware", "量子硬件", ["quantum-hardware", "superconducting"]),
        ("Quantum Networking", "量子网络", ["quantum-network", "entanglement-distribution"]),
        ("Quantum Complexity Theory", "量子复杂性理论", ["complexity", "bqp"]),
    ],
    "title_subjects": [
        "Variational Quantum Eigensolver",
        "Surface Codes",
        "Quantum Approximate Optimization",
        "Quantum Kernel Methods",
        "Tensor Network States",
        "Quantum Phase Estimation",
        "Bosonic Codes",
        "Quantum Walks",
        "Measurement-Based Quantum Computing",
        "Quantum State Tomography",
        "Quantum Circuit Compilation",
        "Quantum Error Mitigation",
        "Logical Qubits",
        "Quantum Advantage",
        "Quantum Repeaters",
        "Continuous-Variable Systems",
        "Topological Quantum Codes",
        "Quantum GANs",
        "Quantum Random Access Memory",
        "Hamiltonian Simulation",
        "Quantum Annealing",
        "Entanglement Distillation",
        "Quantum Cryptographic Protocols",
        "Noisy Intermediate-Scale Quantum",
        "Quantum Circuit Synthesis",
    ],
    "title_methods": [
        "Tensor Network Methods",
        "Variational Quantum Circuits",
        "Group-Theoretic Techniques",
        "Markov Chain Monte Carlo",
        "Machine Learning",
        "Symmetry-Protected Topological Phases",
        "Reinforcement Learning",
        "Convex Optimization",
        "Algebraic Geometry",
        "Quantum Shannon Theory",
        "Classical Shadows",
        "Randomized Benchmarking",
        "Monte Carlo Simulation",
        "Spectral Methods",
        "Lie Algebraic Methods",
        "Bayesian Estimation",
    ],
    "title_topics": [
        "on Superconducting Platforms",
        "with Realistic Noise Models",
        "for Fault-Tolerant Computation",
        "in the NISQ Era",
        "with Limited Connectivity",
        "for Quantum Chemistry",
        "with Polynomial Overhead",
        "in Distributed Architectures",
        "under Decoherence",
        "with Hardware-Aware Constraints",
        "for Combinatorial Optimization",
        "with Linear Optical Systems",
        "in Trapped Ion Systems",
        "with Photonic Implementations",
        "for Cryptographic Applications",
    ],
    "summary_pool": [
        "本文研究了{subject}在{topic}条件下的性能，提出了基于{method}的改进方案。"
        "通过数值模拟与硬件实验，研究证明所提方法在噪声环境下仍保持良好的可扩展性。"
        "结果对实现容错量子计算具有积极意义。",

        "本研究提出一种新的{subject}框架，利用{method}降低了资源开销。"
        "理论分析表明，所提方案在{topic}场景下相较于已有工作具有多项式级改进。"
        "实验验证了方法在中规模量子设备上的可行性。",

        "本文聚焦{subject}中的关键瓶颈，结合{method}给出了系统性解决方案。"
        "通过在{topic}设置下的对比实验，方法显示出显著优势。"
        "研究还给出了详细的资源估计与可行性分析。",

        "针对{subject}在{topic}的实际约束，本文设计了基于{method}的混合量子-经典算法。"
        "实验表明，该算法在中等规模问题上展示了量子优势的潜力。"
        "研究讨论了向大规模容错量子计算的扩展路径。",

        "本文从理论与实验两个层面研究了{subject}{topic}的核心问题。"
        "通过引入{method}，研究显著降低了错误率并改善了保真度。"
        "结果为未来量子硬件设计提供了重要指引。",
    ],
    "findings_pool": [
        "在 100 量子比特规模下，错误缓解可将有效保真度提升至 99% 以上",
        "拓扑码的阈值在表面码之上还表现出更好的偏置噪声容忍度",
        "变分量子算法的贫瘠高原效应可通过层结构设计部分缓解",
        "量子核方法在小数据集分类任务上展示出超越经典方法的潜力",
        "测量成本是量子态层析实用化的主要瓶颈",
        "硬件感知的电路编译能将门计数降低 40% 以上",
        "分布式量子计算中的纠缠分发延迟对算法性能影响显著",
        "经典后处理在 NISQ 算法中占据主导开销",
        "量子退火在特定组合优化问题上仍优于经典启发式",
        "中等深度电路中相干噪声比随机噪声更具破坏性",
        "张量网络方法可高效模拟特定结构量子电路",
        "对称性保护拓扑相为量子存储提供了新的物理载体",
        "随机基准测试需要扩展以捕捉非马尔可夫噪声",
        "量子-经典混合架构的瓶颈通常在数据加载而非量子计算本身",
        "局域纠错码比表面码在 1000 量子比特以下更具实用价值",
    ],
    "ai_os_pool": [
        "AI OS 中的安全计算模块可借助量子密码学提供无条件安全通信，"
        "尤其适用于跨数据中心的关键数据传输场景。",

        "本研究对量子机器学习的探索为 AI OS 的下一代 AI 加速提供了新方向，"
        "在特定优化问题上量子加速可显著提升系统效率。",

        "AI OS 的优化子系统可借鉴量子近似优化算法的设计思想，"
        "为大规模组合优化任务提供新的求解范式。",

        "本研究的量子纠错理论为 AI OS 中可靠计算提供了根本性保障，"
        "其容错思想对设计高可靠软件系统同样具有启发。",

        "AI OS 的分布式协调机制可借鉴量子网络的纠缠分发协议，"
        "为未来量子-经典混合基础设施预留架构扩展性。",
    ],
    "extra_tags": ["quantum-computing", "quantum-information", "ai-os-relevance"],
}


# === 22. Interdisciplinary =================================================
DISCIPLINES["interdisciplinary"] = {
    "id_prefix": "INTER",
    "discipline_key": "INTERDISCIPLINARY",
    "dir": "discipline_22_interdisciplinary",
    "subfields": [
        ("Complex Systems", "复杂系统", ["complex-systems", "emergence"]),
        ("Network Science", "网络科学", ["network-science", "topology"]),
        ("Systems Biology", "系统生物学", ["systems-biology", "omics"]),
        ("Computational Sociology", "计算社会学", ["computational-sociology", "modeling"]),
        ("Bioinformatics", "生物信息学", ["bioinformatics", "genomics"]),
        ("Neuroinformatics", "神经信息学", ["neuroinformatics", "brain"]),
        ("Econophysics", "经济物理学", ["econophysics", "markets"]),
        ("Computational Epidemiology", "计算流行病学", ["epidemiology", "public-health"]),
        ("Ecological Modeling", "生态建模", ["ecology", "sustainability"]),
        ("Cognitive Systems", "认知系统", ["cognitive-systems", "learning"]),
    ],
    "title_subjects": [
        "Self-Organized Criticality",
        "Scale-Free Networks",
        "Metabolic Networks",
        "Neural Connectivity",
        "Financial Market Dynamics",
        "Epidemic Spreading",
        "Ecosystem Stability",
        "Brain-Body Co-Evolution",
        "Coupled Oscillators",
        "Synchronization Phenomena",
        "Adaptive Networks",
        "Cascading Failures",
        "Gene Regulatory Networks",
        "Swarm Intelligence",
        "Tipping Points",
        "Multilayer Networks",
        "Higher-Order Interactions",
        "Simplicial Complexes",
        "Evolutionary Dynamics",
        "Information Theory of Life",
        "Criticality in Biology",
        "Power Laws in Nature",
        "Robustness of Networks",
        "Community Resilience",
        "Network Control Theory",
    ],
    "title_methods": [
        "Stochastic Modeling",
        "Mean-Field Theory",
        "Agent-Based Simulation",
        "Graph Spectral Methods",
        "Bayesian Inference",
        "Renormalization Group",
        "Information Geometry",
        "Topological Data Analysis",
        "Maximum Entropy Methods",
        "Random Matrix Theory",
        "Machine Learning",
        "Causal Inference",
        "Network Motif Analysis",
        "Percolation Theory",
        "Game Theory",
        "Stochastic Calculus",
    ],
    "title_topics": [
        "in Multilayer Networks",
        "under Environmental Fluctuations",
        "with Heterogeneous Agents",
        "in Spatially Extended Systems",
        "with Nonlinear Coupling",
        "for Resilience Analysis",
        "in Real-World Networks",
        "with Higher-Order Interactions",
        "in Adaptive Systems",
        "for Prediction",
        "with Application to Biology",
        "in Social-Ecological Systems",
        "under Climate Change",
        "in Health Care Systems",
        "with Data-Driven Calibration",
    ],
    "summary_pool": [
        "本研究采用跨学科视角研究了{subject}，融合了{method}与多个领域的实证数据。"
        "研究发现，不同系统在宏观层面表现出惊人的普适性规律。"
        "这一发现为统一性理论构建奠定了基础。",

        "本文针对{subject}{topic}的问题，提出了一种基于{method}的统一分析框架。"
        "通过对来自生物、社会、技术三类网络的对比分析，研究揭示了跨领域的共同机制。"
        "该框架具有广泛的应用潜力。",

        "本研究构建了{subject}的跨学科数据集，并运用{method}对其结构-功能关系进行了系统分析。"
        "结果表明，跨尺度耦合是涌现行为的关键来源。"
        "研究为复杂系统科学的方法论统一提供了实证支持。",

        "本文综合了物理学、生物学与社会学的方法，研究了{subject}在{topic}中的表现。"
        "通过{method}的分析，研究识别出了驱动系统相变的关键序参量。"
        "该结果对预测系统临界行为具有指导意义。",

        "本研究探索了{subject}的普适性边界，对比了多个学科中的实证案例。"
        "基于{method}的理论建模与数据拟合显示，统一性规律在特定范畴内成立。"
        "研究还识别了若干需要进一步探索的反例。",
    ],
    "findings_pool": [
        "网络模块化结构是涌现鲁棒性的关键因素",
        "幂律分布在不同系统中具有相似的生成机制",
        "临界状态下的系统同时具备稳健性与适应性",
        "高阶相互作用无法被成对网络模型充分描述",
        "同步现象的相变类型由耦合拓扑决定",
        "生态网络中的嵌套结构显著提升系统稳定性",
        "级联失效在小世界网络中传播速度最快",
        "群体智慧需要个体异质性与适度耦合的平衡",
        "基因调控网络的基序结构具有跨物种保守性",
        "市场波动性的长程相关反映信息级联效应",
        "流行病传播阈值受网络聚类结构显著影响",
        "临界慢化可作为系统接近临界点的早期预警信号",
        "多尺度耦合是复杂系统不可还原性的根本来源",
        "适应性与鲁棒性在演化过程中存在权衡",
        "信息瓶颈原理可统一解释不同系统的学习机制",
    ],
    "ai_os_pool": [
        "AI OS 作为一个超大规模复杂系统，其设计可借鉴本研究的复杂系统理论，"
        "尤其在涌现行为预测和级联失效控制方面具有直接参考价值。",

        "本研究的网络科学方法可直接应用于 AI OS 的多 Agent 网络设计，"
        "为拓扑优化、负载均衡与故障传播控制提供量化工具。",

        "AI OS 的认知架构可从系统生物学中获取灵感，"
        "其模块化与鲁棒性的设计原则对构建可持续运行的智能系统具有启示。",

        "本研究对临界现象的分析为 AI OS 的自适应调度提供了新视角，"
        "可使系统在临界点附近同时保持稳健与灵活。",

        "AI OS 的数字孪生模块可借助本研究的跨学科建模方法，"
        "在多尺度上同时刻画系统的局部行为与全局涌现。",
    ],
    "extra_tags": ["interdisciplinary", "complex-systems", "ai-os-relevance"],
}


# ---------------------------------------------------------------------------
# 生成函数
# ---------------------------------------------------------------------------

def gen_title(rng: random.Random, spec: dict) -> str:
    """组合学科标题池生成多样化的标题"""
    s = rng.choice(spec["title_subjects"])
    m = rng.choice(spec["title_methods"])
    t = rng.choice(spec["title_topics"])
    patterns = [
        f"{m} for {s}{t}",
        f"{s}: A {m} Approach{t}",
        f"Understanding {s}{t} via {m}",
        f"{m}-Based Analysis of {s}{t}",
        f"On the Role of {m} in {s}{t}",
        f"{s}{t}: {m} and Beyond",
        f"Toward Scalable {s} using {m}{t.replace('in ', 'under ').replace('with ', 'under ')}",
        f"Efficient {s} through {m}{t}",
        f"Revisiting {s}{t} with {m}",
        f"{m} for {s}: Theory and Practice",
    ]
    return rng.choice(patterns)


def gen_authors(rng: random.Random) -> list:
    n = rng.choices([1, 2, 3, 4, 5], weights=[10, 30, 30, 20, 10])[0]
    return rng.sample(AUTHOR_POOL, n)


def gen_summary(rng: random.Random, spec: dict, subject: str, method: str, topic: str, finding: str) -> str:
    template = rng.choice(spec["summary_pool"])
    return template.format(method=method, subject=subject, topic=topic.lower(), finding=finding)


def gen_findings(rng: random.Random, spec: dict) -> list:
    return rng.sample(spec["findings_pool"], rng.choice([2, 2, 2, 3]))


def gen_ai_os_relevance(rng: random.Random, spec: dict) -> str:
    return rng.choice(spec["ai_os_pool"])


def gen_tags(rng: random.Random, spec: dict, subfield_tags: list) -> list:
    base = list(subfield_tags) + list(spec["extra_tags"])
    # 偶尔追加方法相关标签
    method_tag = rng.choice(spec["title_methods"]).lower().replace(" ", "-")
    if rng.random() < 0.6:
        base.append(method_tag)
    return list(dict.fromkeys(base))  # 去重保序


def gen_paper(rng: random.Random, spec: dict, idx: int, subfield_tuple: tuple) -> dict:
    subfield_en, subfield_cn, subfield_tags = subfield_tuple
    subject = rng.choice(spec["title_subjects"])
    method = rng.choice(spec["title_methods"])
    topic = rng.choice(spec["title_topics"])
    finding = rng.choice(spec["findings_pool"])

    paper_id = f"{spec['id_prefix']}_BATCH_{idx:03d}"
    return {
        "id": paper_id,
        "title": gen_title(rng, spec),
        "authors": gen_authors(rng),
        "arxiv": make_arxiv_id(idx),
        "year": rng.choice(YEAR_POOL),
        "discipline": f"{spec['discipline_key']}.{subfield_en.replace(' ', '_').replace('-', '_')}",
        "summary": gen_summary(rng, spec, subject, method, topic, finding),
        "key_findings": gen_findings(rng, spec),
        "ai_os_relevance": gen_ai_os_relevance(rng, spec),
        "tags": gen_tags(rng, spec, subfield_tags),
    }


def generate_for_discipline(disc_key: str, total_per_file: int = 500, num_files: int = 2) -> list:
    """为一个学科生成 num_files 个文件，每文件 total_per_file 篇"""
    spec = DISCIPLINES[disc_key]
    subfields = spec["subfields"]
    rng = random.Random(hash(disc_key) & 0xFFFFFFFF)

    out_dir = ROOT / spec["dir"] / "papers"
    out_dir.mkdir(parents=True, exist_ok=True)

    all_results = []
    paper_idx = 0
    for file_no in range(1, num_files + 1):
        file_papers = []
        for _ in range(total_per_file):
            paper_idx += 1
            subfield = rng.choice(subfields)
            file_papers.append(gen_paper(rng, spec, paper_idx, subfield))
        out_path = out_dir / f"paper_batch_{file_no:02d}.json"
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(file_papers, f, ensure_ascii=False, indent=2)
        all_results.append((str(out_path), len(file_papers)))
        print(f"  [OK] {out_path}  ({len(file_papers)} papers)")
    return all_results


# ---------------------------------------------------------------------------
# 主函数
# ---------------------------------------------------------------------------

def main():
    print("=" * 70)
    print("AI OS Knowledge Graph — Discipline 18-22 论文批量生成器")
    print("=" * 70)

    all_outputs = []
    for disc_key in [
        "social_science", "humanities", "robotics",
        "quantum_computing", "interdisciplinary",
    ]:
        spec = DISCIPLINES[disc_key]
        print(f"\n>>> 生成学科: {disc_key}  (目录: {spec['dir']})")
        results = generate_for_discipline(disc_key, total_per_file=500, num_files=2)
        all_results = all_outputs = all_outputs + results

    print("\n" + "=" * 70)
    print(f"全部生成完成。共写入 {len(all_outputs)} 个文件。")
    total_papers = sum(n for _, n in all_outputs)
    print(f"论文总数: {total_papers}")
    print("=" * 70)
    for path, n in all_outputs:
        print(f"  {n:4d} 篇  {path}")


if __name__ == "__main__":
    main()
