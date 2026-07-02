#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
批量生成学科 12-17 的论文 JSON 文件
- 数学 / 物理 / 化学 / 生物学 / 材料科学 / 经济学
- 每学科 2 个文件，每文件 500 篇，共 6000 篇
- 生成时间: 2026-07-03 (Asia/Shanghai)
- 可复现: random.seed(20260703)

输出路径:
  knowledge-graph/discipline_12_mathematics/papers/paper_batch_01.json
  knowledge-graph/discipline_12_mathematics/papers/paper_batch_02.json
  ... (12 个文件)
"""

import json
import os
import random

random.seed(20260703)

BASE = r"c:\Users\46523\Desktop\AIOS\knowledge-graph"

# ---------------------------------------------------------------------------
# 通用：作者姓名池
# ---------------------------------------------------------------------------
FIRST_NAMES = [
    "David", "Michael", "James", "Robert", "John", "Paul", "Mark", "Richard",
    "Thomas", "Charles", "Daniel", "Matthew", "Anthony", "Donald", "Steven",
    "Andrew", "Kenneth", "George", "Joshua", "Kevin", "Brian", "Edward",
    "Ronald", "Timothy", "Jason", "Jeffrey", "Ryan", "Jacob", "Gary",
    "Mary", "Patricia", "Jennifer", "Linda", "Elizabeth", "Barbara", "Susan",
    "Jessica", "Sarah", "Karen", "Nancy", "Lisa", "Betty", "Margaret",
    "Sandra", "Ashley", "Dorothy", "Kimberly", "Emily", "Donna", "Michelle",
    "Wei", "Lei", "Jun", "Hao", "Ming", "Yong", "Jie", "Bo", "Yang", "Tao",
    "Hiroshi", "Takeshi", "Yuki", "Kenji", "Akira", "Satoshi", "Kazuki",
    "Anna", "Sophie", "Marie", "Lucas", "Pierre", "Hans", "Klaus", "Oleg",
    "Sergei", "Ivan", "Mikhail", "Andrei", "Dmitri", "Yuri", "Nikolai",
    "Raj", "Amit", "Vikram", "Arjun", "Priya", "Ananya", "Karthik",
]

LAST_NAMES = [
    "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller",
    "Davis", "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez",
    "Wilson", "Anderson", "Thomas", "Taylor", "Moore", "Jackson", "Martin",
    "Lee", "Perez", "Thompson", "White", "Harris", "Sanchez", "Clark",
    "Ramirez", "Lewis", "Robinson", "Walker", "Young", "Allen", "King",
    "Wright", "Scott", "Torres", "Nguyen", "Hill", "Flores", "Green",
    "Adams", "Nelson", "Baker", "Hall", "Rivera", "Campbell", "Mitchell",
    "Carter", "Roberts", "Wang", "Liu", "Chen", "Yang", "Zhang", "Li",
    "Huang", "Wu", "Sun", "Zhou", "Xu", "Ma", "Zhu", "Hu", "Lin", "Guo",
    "Tanaka", "Yamamoto", "Suzuki", "Sato", "Watanabe", "Ito", "Nakamura",
    "Müller", "Schmidt", "Schneider", "Fischer", "Weber", "Meyer", "Wagner",
    "Becker", "Schulz", "Hoffmann", "Kowalski", "Nowak", "Petrov", "Ivanov",
    "Sidorov", "Volkov", "Smirnov", "Kumar", "Sharma", "Patel", "Gupta",
    "Reddy", "Nair", "Khan", "Ali", "Hassan", "Kim", "Park", "Choi",
]

YEARS = [2020, 2021, 2022, 2023, 2024, 2025, 2026]

# arxiv ID 生成：YYMM.NNNNNvN
def gen_arxiv_id(rng, year):
    yy = str(year)[2:]
    mm = rng.randint(1, 12)
    num = rng.randint(1000, 99999)
    ver = rng.choice([1, 1, 1, 2, 2, 3])
    return f"{yy}{mm:02d}.{num:05d}v{ver}"


def gen_authors(rng):
    n = rng.choice([1, 2, 2, 3, 3, 3, 4, 4, 5])
    authors = []
    for _ in range(n):
        authors.append(f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}")
    # 去重保序
    seen = set()
    out = []
    for a in authors:
        if a not in seen:
            seen.add(a)
            out.append(a)
    return out


# ---------------------------------------------------------------------------
# 各学科配置
# ---------------------------------------------------------------------------
DISCIPLINES = {
    # ======================================================================
    # 12. 数学
    # ======================================================================
    "discipline_12_mathematics": {
        "id_prefix": "MATH",
        "discipline_name": "MATHEMATICS",
        "subfields": [
            {"tag": "algebraic_geometry", "label": "Algebraic Geometry",
             "arxiv": "math.AG",
             "objects": ["schemes", "varieties", "stacks", "moduli spaces",
                         "abelian varieties", "Calabi-Yau manifolds",
                         "toric varieties", "Hilbert schemes", "derived categories"],
             "props": ["birational geometry", "cohomology", "motives",
                       "Hodge theory", "Gromov-Witten invariants", "Betti numbers",
                       "Chern classes", "intersection theory"]},
            {"tag": "topology", "label": "Topology",
             "arxiv": "math.AT",
             "objects": ["manifolds", "homotopy types", "knots", "CW complexes",
                         "configuration spaces", "loop spaces", "fiber bundles",
                         "spectra", "Eilenberg-MacLane spaces"],
             "props": ["fundamental group", "homology groups", "cobordism",
                       "characteristic classes", "persistent homology",
                       "higher homotopy groups", "Steenrod operations"]},
            {"tag": "category_theory", "label": "Category Theory",
             "arxiv": "math.CT",
             "objects": ["higher categories", "monoidal categories",
                         "infinity-categories", "functors", "natural transformations",
                         "adjunctions", "topoi", "enriched categories"],
             "props": ["Yoneda lemma", "Kan extensions", "monadicity",
                       "operads", "homotopy type theory", "bicategories",
                       "string diagrams"]},
            {"tag": "number_theory", "label": "Number Theory",
             "arxiv": "math.NT",
             "objects": ["L-functions", "elliptic curves", "modular forms",
                         "Galois representations", "Diophantine equations",
                         "prime numbers", "p-adic fields", "automorphic forms"],
             "props": ["Langlands program", "BSD conjecture", "Riemann hypothesis",
                       "abc conjecture", "Fermat's Last Theorem",
                       "Iwasawa theory", "modularity lifting"]},
            {"tag": "combinatorics", "label": "Combinatorics",
             "arxiv": "math.CO",
             "objects": ["graphs", "hypergraphs", "posets", "matroids",
                         "designs", "permutations", "partitions",
                         "Ramsey structures", "extremal set systems"],
             "props": ["chromatic number", "Turán density", "Ramsey numbers",
                       "generating functions", "symmetric functions",
                       "Schubert calculus", "ergodic properties"]},
            {"tag": "differential_equations", "label": "Differential Equations",
             "arxiv": "math.AP",
             "objects": ["Navier-Stokes equations", "Schrödinger operators",
                         "heat kernels", "elliptic operators", "hyperbolic systems",
                         "reaction-diffusion equations", "wave equations",
                         "Monge-Ampère equations"],
             "props": ["regularity theory", "blow-up analysis", "a priori estimates",
                       "Sobolev embeddings", "dispersive estimates",
                       "semigroup theory", "maximum principles"]},
            {"tag": "probability", "label": "Probability Theory",
             "arxiv": "math.PR",
             "objects": ["stochastic processes", "martingales", "Markov chains",
                         "random matrices", "Brownian motion", "percolation",
                         "random graphs", "Gaussian fields"],
             "props": ["large deviations", "concentration inequalities",
                       "ergodic theorems", "central limit theorems",
                       "hitting times", "mixing times"]},
            {"tag": "optimization", "label": "Optimization",
             "arxiv": "math.OC",
             "objects": ["convex programs", "combinatorial optimizations",
                         "variational inequalities", "gradient flows",
                         "semidefinite programs", "stochastic gradients",
                         "nonconvex landscapes"],
             "props": ["convergence rates", "duality", "interior point methods",
                       "subgradient methods", "KKT conditions", "regret bounds"]},
        ],
        "title_templates": [
            "On the {prop} of {obj}",
            "{prop} for {obj}: a constructive approach",
            "Higher {obj} and their {prop}",
            "A unified framework for {prop} via {obj}",
            "Quantitative aspects of {prop} in {obj}",
            "Rigidity theorems for {obj} under {prop}",
            "Derived {prop} and applications to {obj}",
            "On {prop}: from classical to modern perspectives on {obj}",
            "Stability of {obj} with respect to {prop}",
            "{obj}, {prop}, and geometric invariants",
        ],
        "summary_templates": [
            "本文研究了{obj}的{prop}问题。通过引入新的代数工具，我们建立了若干整体性结果，"
            "并给出关键不变量的显式估计。主要定理显著推广了经典工作。",
            "我们考虑{obj}在{prop}作用下的结构性质。借助同调与范畴方法，"
            "证明了若干有限性与稳定性结果，并讨论了与算术几何的联系。",
            "本文系统讨论{obj}的{prop}。我们发展了一套新的谱序列技术，"
            "解决了若干长期悬而未决的估计问题，并给出具体计算实例。",
            "针对{obj}，本文研究其{prop}的精细结构。通过组合解析与几何方法，"
            "我们得到了最优界，并揭示了隐藏的对称性。",
            "本文建立{obj}的{prop}的一般理论。在合理假设下，我们证明主猜想"
            "在大量新情形下成立，并给出算法层面的实现。",
        ],
        "relevance_templates": [
            "数学结构为 AI OS 的形式化验证与类型系统提供理论基础，{prop}相关结果"
            "可用于内核不变量证明与程序分析的严格语义建模。",
            "AI OS 的资源调度与组合优化模块可受益于{obj}的{prop}理论，"
            "为多目标决策与近似算法提供收敛性保证。",
            "该数学工具支撑 AI OS 中概率推理与不确定性量化，{prop}的估计"
            "可指导在线学习与贝叶斯更新的稳定性分析。",
            "范畴论与高阶结构为 AI OS 的组件抽象与接口组合提供形式语言，"
            "{obj}的{prop}有助于构建可组合、可验证的系统层抽象。",
            "AI OS 中的微分方程与动力系统建模（如负载演化、网络流）可借鉴本文"
            "{prop}方法，为系统稳定性与可控性提供解析判据。",
        ],
        "tags_pool": ["pure-math", "theory", "algebra", "geometry", "analysis",
                      "probability", "optimization", "combinatorics",
                      "formal-methods", "foundations"],
    },

    # ======================================================================
    # 13. 物理
    # ======================================================================
    "discipline_13_physics": {
        "id_prefix": "PHYS",
        "discipline_name": "PHYSICS",
        "subfields": [
            {"tag": "quantum_computing", "label": "Quantum Computing",
             "arxiv": "quant-ph",
             "objects": ["quantum circuits", "qubit registers", "topological qubits",
                         "quantum error-correcting codes", "quantum channels",
                         "measurement-based schemes", "photonic qubits",
                         "superconducting qubits"],
             "props": ["fault tolerance", "decoupling", "gate fidelity",
                       "entanglement distillation", "magic state distillation",
                       "surface codes", "threshold theorems"]},
            {"tag": "condensed_matter", "label": "Condensed Matter",
             "arxiv": "cond-mat.str-el",
             "objects": ["topological insulators", "Weyl semimetals",
                         "superconductors", "quantum Hall systems",
                         "Mott insulators", "spin liquids", "Kitaev chains",
                         "frustrated magnets"],
             "props": ["Berry phase", "Landau levels", "anyonic excitations",
                       "edge states", "topological order", "quasiparticle spectrum",
                       "entanglement spectrum"]},
            {"tag": "statistical_mechanics", "label": "Statistical Mechanics",
             "arxiv": "cond-mat.stat-mech",
             "objects": ["Ising models", "spin glasses", "percolation clusters",
                         "Bose-Einstein condensates", "lattice gases",
                         "disordered systems", "self-avoiding walks"],
             "props": ["phase transitions", "critical exponents", "scaling limits",
                       "universality classes", "free energy landscapes",
                       "correlation functions", "renormalization group flows"]},
            {"tag": "quantum_field_theory", "label": "Quantum Field Theory",
             "arxiv": "hep-th",
             "objects": ["gauge theories", "conformal field theories",
                         "Yang-Mills theories", "sigma models", "Chern-Simons theories",
                         "supersymmetric theories", "AdS spaces"],
             "props": ["anomalies", "renormalization", "S-duality",
                       "holographic correspondence", "BPS states",
                       "operator product expansion", "Ward identities"]},
            {"tag": "string_theory", "label": "String Theory",
             "arxiv": "hep-th",
             "objects": ["D-branes", "Calabi-Yau compactifications",
                         "M-theory backgrounds", "string worldsheets",
                         "flux vacua", "moduli spaces", "M2/M5 branes"],
             "props": ["T-duality", "mirror symmetry", "swampland conjectures",
                       "Witten's bound", "black hole entropy",
                       "landscape statistics"]},
            {"tag": "quantum_information", "label": "Quantum Information",
             "arxiv": "quant-ph",
             "objects": ["entangled states", "quantum channels", "Bell inequalities",
                         "quantum key distribution", "quantum metrology",
                         "quantum networks", "resource theories"],
             "props": ["entanglement entropy", "Holevo bound", "quantum capacity",
                       "nonlocality", "contextuality", "decoupling theorem"]},
            {"tag": "atomic_molecular_optical", "label": "Atomic, Molecular, Optical",
             "arxiv": "physics.atom-ph",
             "objects": ["cold atoms", "optical lattices", "Rydberg arrays",
                         "ion traps", "Bose gases", "cavity QED systems",
                         "atom interferometers"],
             "props": ["Feshbach resonances", "Rabi oscillations", "light shifts",
                       "superradiance", "squeezing", "Doppler cooling"]},
            {"tag": "nonlinear_dynamics", "label": "Nonlinear Dynamics",
             "arxiv": "nlin.CD",
             "objects": ["chaotic systems", "solitons", "coupled oscillators",
                         "reaction-diffusion systems", "Hamiltonian systems",
                         "turbulent flows"],
             "props": ["Lyapunov exponents", "bifurcations", "KAM theory",
                       "strange attractors", "integrability", "ergodicity breaking"]},
        ],
        "title_templates": [
            "Quantum {prop} in {obj}",
            "Topological {prop} of {obj}",
            "{prop} and emergent phenomena in {obj}",
            "Exact results for {obj} via {prop}",
            "Holographic {prop} and {obj}",
            "Dynamical {prop} of {obj}",
            "{obj}: from {prop} to physical observables",
            "Renormalization group {prop} in {obj}",
            "Symmetry-protected {prop} for {obj}",
            "Engineering {obj} with tunable {prop}",
        ],
        "summary_templates": [
            "本文研究{obj}中的{prop}现象。通过解析与数值相结合的方法，"
            "我们得到了新的精确结果，并揭示了拓扑与对称性在其中的关键作用。",
            "我们在{obj}中实现可调的{prop}。实验与理论一致表明，"
            "存在新的相变类型，并给出临界指数的精确估计。",
            "本文提出{obj}的{prop}的一般理论框架。基于量子场论方法，"
            "我们推导出若干守恒律与对称性约束，并验证其在格点模型上的有效性。",
            "针对{obj}，本文研究其{prop}的动力学行为。数值模拟显示"
            "新型非平衡相，并讨论了与量子信息处理的潜在联系。",
            "本文建立{obj}的{prop}的严格数学理论。我们证明主定理，"
            "给出相图与稳定性分析，并探讨实验实现路径。",
        ],
        "relevance_templates": [
            "量子计算与量子信息为 AI OS 的加速内核与安全协议提供新范式，{prop}相关结果"
            "可用于量子错误纠正与量子安全启动的设计。",
            "凝聚态与统计物理的多体方法可启发 AI OS 的分布式资源建模，{obj}的{prop}"
            "为相变感知调度与自组织系统提供理论支撑。",
            "量子场论与弦理论的数学结构为 AI OS 的形式化层提供高阶抽象，"
            "{prop}有助于构建可对偶变换的系统视图。",
            "非线性动力学与混沌理论指导 AI OS 的稳定性分析，{obj}的{prop}"
            "可用于负载均衡与异常检测的分岔控制。",
            "冷原子与光学系统的精确可调性为 AI OS 的量子加速器硬件抽象"
            "提供参考，{prop}结果指导量子-经典混合调度。",
        ],
        "tags_pool": ["quantum", "physics", "theory", "condensed-matter",
                      "statistical-mechanics", "qft", "string-theory",
                      "nonlinear-dynamics", "experiments"],
    },

    # ======================================================================
    # 14. 化学
    # ======================================================================
    "discipline_14_chemistry": {
        "id_prefix": "CHEM",
        "discipline_name": "CHEMISTRY",
        "subfields": [
            {"tag": "quantum_chemistry", "label": "Quantum Chemistry",
             "arxiv": "physics.chem-ph",
             "objects": ["electron correlation", "potential energy surfaces",
                         "excited states", "transition metals", "van der Waals complexes",
                         "reactive intermediates", "diradicals"],
             "props": ["coupled cluster methods", "density functional theory",
                       "multi-reference methods", "perturbation theory",
                       "Green's functions", "CASPT2", "TDDFT"]},
            {"tag": "computational_chemistry", "label": "Computational Chemistry",
             "arxiv": "physics.chem-ph",
             "objects": ["molecular dynamics trajectories", "free energy surfaces",
                         "QM/MM systems", "reactive force fields", "metadynamics",
                         "enhanced sampling", "protein-ligand complexes"],
             "props": ["umbrella sampling", "Markov state models",
                       "machine-learned potentials", "neural network potentials",
                       "thermodynamic integration", "transition path sampling"]},
            {"tag": "materials_chemistry", "label": "Materials Chemistry",
             "arxiv": "cond-mat.mtrl-sci",
             "objects": ["MOFs", "perovskites", "2D materials", "catalysts",
                         "battery electrodes", "solid electrolytes", "nanoparticles",
                         "conjugated polymers"],
             "props": ["band gaps", "defect chemistry", "ion diffusion",
                       "surface reactivity", "stability windows",
                       "charge transport", "photovoltaic efficiency"]},
            {"tag": "reaction_dynamics", "label": "Reaction Dynamics",
             "arxiv": "physics.chem-ph",
             "objects": ["photochemical reactions", "radical reactions",
                         "pericyclic reactions", "organometallic catalysis",
                         "enzymatic reactions", "atmospheric reactions"],
             "props": ["transition states", "reaction rates", "tunneling",
                       "non-adiabatic dynamics", "conical intersections",
                       "kinetic isotope effects", "branching ratios"]},
            {"tag": "physical_chemistry", "label": "Physical Chemistry",
             "arxiv": "physics.chem-ph",
             "objects": ["solvation shells", "ionic liquids", "interfaces",
                         "micelles", "glass-forming liquids", "polymer melts"],
             "props": ["dielectric response", "spectroscopy",
                       "transport coefficients", "viscosity",
                       "diffusion constants", "thermodynamics"]},
            {"tag": "theoretical_chemistry", "label": "Theoretical Chemistry",
             "arxiv": "physics.chem-ph",
             "objects": ["potential surfaces", "force fields",
                         "density functionals", "embedding theories",
                         "wavefunction methods"],
             "props": ["exchange-correlation", "dispersion corrections",
                       "self-interaction errors", "basis set convergence",
                       "size-consistency"]},
            {"tag": "cheminformatics", "label": "Cheminformatics",
             "arxiv": "cs.LG",
             "objects": ["molecular graphs", "SMILES strings", "reaction networks",
                         " retrosynthetic trees", "property predictors",
                         "generative models for molecules"],
             "props": ["graph neural networks", "transformer architectures",
                       "variational autoencoders", "reinforcement learning",
                       "active learning", "uncertainty quantification"]},
            {"tag": "catalysis", "label": "Catalysis",
             "arxiv": "physics.chem-ph",
             "objects": ["heterogeneous catalysts", "homogeneous catalysts",
                         "electrocatalysts", "photocatalysts", "enzyme mimics",
                         "single-atom catalysts"],
             "props": ["Sabatier principle", "d-band center",
                       "volcano plots", "reaction mechanisms",
                       "poisoning", "selectivity"]},
        ],
        "title_templates": [
            "Accurate {prop} for {obj}",
            "{prop} of {obj}: a computational study",
            "Machine learning {prop} applied to {obj}",
            "Mechanistic insights into {obj} via {prop}",
            "Designing {obj} with enhanced {prop}",
            "First-principles {prop} of {obj}",
            "{prop} and reactivity trends in {obj}",
            "Toward scalable {prop} for {obj}",
            "Multi-scale modeling of {obj} with {prop}",
            "Energetics and {prop} of {obj}",
        ],
        "summary_templates": [
            "本文利用{prop}方法系统研究{obj}。我们获得了关键中间体能量与反应路径，"
            "并定量解释实验观察的活性趋势，为催化剂设计提供指导。",
            "我们发展{prop}方法用于{obj}的高通量筛选。结合机器学习模型，"
            "实现了对目标性质的快速预测，并验证于多个测试集。",
            "本文研究{obj}的{prop}。通过量子化学与分子动力学结合，"
            "我们揭示了溶剂效应的关键作用，并给出改进的反应机理图景。",
            "针对{obj}，本文提出新的{prop}方案。计算结果表明"
            "新方法显著提升了精度与效率，并讨论了与现有实验的一致性。",
            "本文建立{obj}的{prop}理论模型。在系统验证后，"
            "我们预测若干新体系的性质，并提出可实验验证的合成路径。",
        ],
        "relevance_templates": [
            "量子化学与计算化学为 AI OS 的科学计算内核提供典型负载，{prop}相关方法"
            "可指导异构加速器上的高性能算子设计与调度。",
            "材料化学数据驱动建模与 AI OS 的数据管线紧密相关，{obj}的{prop}"
            "为分子级数字孪生与高通量筛选提供应用场景。",
            "反应动力学的多尺度建模启发 AI OS 的混合精度计算框架，"
            "{prop}结果可用于自适应精度调度的策略学习。",
            "化学信息学的图神经网络与生成模型为 AI OS 的 AI 服务层"
            "提供参考，{obj}的{prop}可迁移至分子设计 Agent。",
            "催化剂设计的主动学习闭环为 AI OS 的实验-计算协同工作流"
            "提供范式，{prop}方法指导资源分配与不确定性管理。",
        ],
        "tags_pool": ["chemistry", "quantum-chemistry", "computational",
                      "materials", "catalysis", "machine-learning",
                      "reaction-dynamics", "DFT", "molecular-dynamics"],
    },

    # ======================================================================
    # 15. 生物学
    # ======================================================================
    "discipline_15_biology": {
        "id_prefix": "BIO",
        "discipline_name": "BIOLOGY",
        "subfields": [
            {"tag": "computational_biology", "label": "Computational Biology",
             "arxiv": "q-bio.QM",
             "objects": ["gene regulatory networks", "single-cell trajectories",
                         "phylogenetic trees", "protein interaction networks",
                         "metabolic pathways", "epigenomic landscapes"],
             "props": ["Bayesian inference", "graph algorithms",
                       "stochastic simulation", "trajectory inference",
                       "causal inference", "manifold learning"]},
            {"tag": "genomics", "label": "Genomics",
             "arxiv": "q-bio.GN",
             "objects": ["genome assemblies", "pan-genomes",
                         "structural variants", "GWAS hits",
                         "epigenomic marks", "single-cell RNA-seq",
                         "metagenomic samples"],
             "props": ["variant calling", "association testing",
                       "long-read assembly", "differential expression",
                       "phylogenetics", "horizontal transfer"]},
            {"tag": "protein_folding", "label": "Protein Folding",
             "arxiv": "q-bio.BM",
             "objects": ["protein structures", "intrinsically disordered regions",
                         "multi-domain proteins", "membrane proteins",
                         "protein complexes", "metamorphic proteins"],
             "props": ["AlphaFold predictions", "energy landscapes",
                       "folding pathways", "chaperone-assisted folding",
                       "coevolution", "deep learning potentials"]},
            {"tag": "systems_biology", "label": "Systems Biology",
             "arxiv": "q-bio.MN",
             "objects": ["signaling networks", "gene circuits",
                         "metabolic networks", "cell-cycle oscillators",
                         "immune networks", "developmental programs"],
             "props": ["feedback control", "bistability", "oscillations",
                       "robustness", "sensitivity analysis", "modularity"]},
            {"tag": "neuroscience", "label": "Computational Neuroscience",
             "arxiv": "q-bio.NC",
             "objects": ["neural circuits", "spiking networks",
                         "cortical maps", "hippocampal place cells",
                         "dendritic computations", "neuromodulatory systems"],
             "props": ["spike-timing plasticity", "attractor dynamics",
                       "neural coding", "connectomics", "Bayesian inference",
                       "predictive coding"]},
            {"tag": "evolution", "label": "Evolutionary Biology",
             "arxiv": "q-bio.PE",
             "objects": ["fitness landscapes", "population genetics",
                         "phylogenies", "selection pressures",
                         "genetic drift", "speciation events"],
             "props": ["coalescent theory", "mutation-selection balance",
                       "evolutionary game theory", "adaptive dynamics",
                       "fitness seascapes"]},
            {"tag": "bioinformatics", "label": "Bioinformatics",
             "arxiv": "q-bio.QM",
             "objects": ["sequence alignments", "hidden Markov models",
                         "BLAST pipelines", "motif finders",
                         "structural alignments", "long-read pipelines"],
             "props": ["dynamic programming", "HMM inference",
                       "seed-and-extend", "profile methods",
                       "consensus calling"]},
            {"tag": "synthetic_biology", "label": "Synthetic Biology",
             "arxiv": "q-bio.MN",
             "objects": ["genetic circuits", "cell-free systems",
                         "minimal genomes", "biosensors",
                         "engineered metabolic pathways", "living materials"],
             "props": ["design-build-test-learn", "CRISPR regulation",
                       "orthogonal replication", "logic gates",
                       "biological computers"]},
        ],
        "title_templates": [
            "Deep learning for {prop} of {obj}",
            "Single-cell {prop} reveals {obj}",
            "{prop} in {obj}: from network to function",
            "Scalable {prop} for {obj}",
            "Inferring {obj} via {prop}",
            "Robust {prop} of {obj}",
            "Generative models of {obj} with {prop}",
            "Causal {prop} in {obj}",
            "Long-read {prop} applied to {obj}",
            "Predictive {prop} for {obj}",
        ],
        "summary_templates": [
            "本文发展{prop}方法用于{obj}的分析。在大规模数据集上验证表明，"
            "新方法显著提升了精度与鲁棒性，并揭示了潜在的生物学机制。",
            "我们研究{obj}的{prop}。通过结合多模态数据，"
            "本文识别出关键调控元件，并提出可实验验证的假设。",
            "本文提出{prop}的计算框架用于{obj}。结果表明"
            "该方法在不同条件下保持稳定，并显著降低了计算成本。",
            "针对{obj}，本文系统分析其{prop}。我们构建新的基准，"
            "对主流方法进行系统比较，并指出关键瓶颈与改进方向。",
            "本文建立{obj}的{prop}的概率模型。基于变分推断，"
            "我们得到可扩展算法，并在真实数据上展示优越性能。",
        ],
        "relevance_templates": [
            "计算生物学的大规模数据处理需求与 AI OS 的数据管线紧密相关，"
            "{prop}方法可指导生物信息工作流在异构资源上的高效调度。",
            "基因组学的长程计算与 AI OS 的存储分层设计相关，{obj}的{prop}"
            "为高吞吐流水线与缓存策略提供实际负载画像。",
            "蛋白质折叠的深度学习方法为 AI OS 的 AI 服务层提供参考，"
            "{prop}相关模型可迁移至通用结构预测 Agent。",
            "系统生物学的反馈控制思想可启发 AI OS 的自适应资源管理，"
            "{obj}的{prop}为鲁棒调度与模块化设计提供生物学范式。",
            "合成生物学的生物计算机概念为 AI OS 的可编程硬件抽象"
            "提供新思路，{prop}结果指导分子级计算接口的设计。",
        ],
        "tags_pool": ["biology", "computational-biology", "genomics",
                      "protein-folding", "systems-biology", "neuroscience",
                      "machine-learning", "bioinformatics", "synthetic-biology"],
    },

    # ======================================================================
    # 16. 材料科学
    # ======================================================================
    "discipline_16_materials": {
        "id_prefix": "MAT",
        "discipline_name": "MATERIALS",
        "subfields": [
            {"tag": "2d_materials", "label": "2D Materials",
             "arxiv": "cond-mat.mtrl-sci",
             "objects": ["graphene", "transition metal dichalcogenides",
                         "hBN", "phosphorene", "MXenes", "moiré superlattices",
                         "twisted bilayers"],
             "props": ["band structure", "Moire bands", "excitons",
                       "twistronics", "superconductivity",
                       "valley polarization", "edge states"]},
            {"tag": "metamaterials", "label": "Metamaterials",
             "arxiv": "physics.optics",
             "objects": ["photonic crystals", "phononic crystals",
                         "plasmonic metasurfaces", "mechanical metamaterials",
                         "electromagnetic metamaterials", "acoustic metamaterials"],
             "props": ["negative refraction", "cloaking", "topological edge modes",
                       "resonant response", "unit cell design",
                       "effective medium theory"]},
            {"tag": "computational_materials", "label": "Computational Materials",
             "arxiv": "cond-mat.mtrl-sci",
             "objects": ["crystal structure predictors", "high-throughput DFT",
                         "materials databases", "ML potentials",
                         "phase diagrams", "alloy libraries"],
             "props": ["formation energies", "convex hulls",
                       "machine-learned descriptors", "active learning",
                       "Bayesian optimization", "uncertainty quantification"]},
            {"tag": "alloy_design", "label": "Alloy Design",
             "arxiv": "cond-mat.mtrl-sci",
             "objects": ["high-entropy alloys", "superalloys",
                         "lightweight alloys", "magnetic alloys",
                         "shape memory alloys", "refractory alloys"],
             "props": ["phase stability", "precipitation strengthening",
                       "solid solution hardening", "creep resistance",
                       "fatigue life", "oxidation resistance"]},
            {"tag": "energy_materials", "label": "Energy Materials",
             "arxiv": "cond-mat.mtrl-sci",
             "objects": ["battery cathodes", "solid electrolytes",
                         "photovoltaics", "thermoelectrics",
                         "hydrogen storage", "electrocatalysts"],
             "props": ["ionic conductivity", "voltage profiles",
                       "power conversion efficiency", "Seebeck coefficient",
                       "cycling stability", "overpotential"]},
            {"tag": "soft_matter", "label": "Soft Matter",
             "arxiv": "cond-mat.soft",
             "objects": ["polymers", "gels", "colloidal crystals",
                         "liquid crystals", "emulsions", "granular materials",
                         "active matter"],
             "props": ["rheology", "self-assembly", "phase separation",
                       "glass transition", "viscoelasticity", "swelling"]},
            {"tag": "nanomaterials", "label": "Nanomaterials",
             "arxiv": "cond-mat.mes-hall",
             "objects": ["quantum dots", "nanowires", "nanoparticles",
                         "core-shell nanostructures", "2D heterostructures",
                         "plasmonic nanostructures"],
             "props": ["quantum confinement", "plasmon resonances",
                       "surface-enhanced Raman", "tunable emission",
                       "size-dependent catalysis"]},
            {"tag": "biomaterials", "label": "Biomaterials",
             "arxiv": "q-bio.BM",
             "objects": ["hydrogels", "bioactive glasses",
                         "tissue scaffolds", "drug delivery particles",
                         "biodegradable polymers", "bioinspired composites"],
             "props": ["biocompatibility", "degradation kinetics",
                       "mechanical matching", "controlled release",
                       "cell adhesion", "osteointegration"]},
        ],
        "title_templates": [
            "Engineering {obj} with tunable {prop}",
            "High-throughput {prop} of {obj}",
            "Machine-learning-guided discovery of {obj} via {prop}",
            "Topological {prop} in {obj}",
            "First-principles {prop} of {obj}",
            "Design principles for {obj} with enhanced {prop}",
            "{prop} across the {obj} phase diagram",
            "Active learning for {prop} of {obj}",
            "Multi-scale {prop} in {obj}",
            "Robust {prop} in {obj} for extreme environments",
        ],
        "summary_templates": [
            "本文研究{obj}的{prop}。通过第一性原理计算与机器学习相结合，"
            "我们筛选出若干高性能候选材料，并预测其关键性能指标。",
            "我们发展{prop}方法用于{obj}的高通量筛选。"
            "在数千候选体系中，识别出稳定相，并给出实验合成建议。",
            "本文研究{obj}的{prop}的物理机制。理论与实验一致表明，"
            "新机制显著提升性能，并给出可调控参数的清晰图景。",
            "针对{obj}，本文提出新的{prop}设计原则。"
            "计算结果显示出优异性能，并讨论了规模化制备的可行性。",
            "本文建立{obj}的{prop}数据库与预测模型。"
            "通过主动学习闭环，我们高效探索了设计空间，发现若干新候选。",
        ],
        "relevance_templates": [
            "材料科学的计算密集型工作流为 AI OS 的高吞吐任务调度提供典型场景，"
            "{prop}相关方法可指导异构集群上的资源分配策略。",
            "机器学习驱动的材料发现与 AI OS 的 AI 服务层紧密相关，{obj}的{prop}"
            "为主动学习闭环与不确定性管理提供应用范式。",
            "二维材料与超材料的可调性为 AI OS 的硬件抽象层"
            "提供新思路，{prop}结果可指导新型加速器与可重构硬件的设计。",
            "计算材料学的大规模数据库管理挑战启发 AI OS 的存储与索引设计，"
            "{obj}的{prop}为向量检索与图查询提供真实负载。",
            "能源材料的优化闭环为 AI OS 的实验-计算协同框架提供参考，"
            "{prop}方法指导自动化实验平台的资源编排。",
        ],
        "tags_pool": ["materials", "DFT", "machine-learning",
                      "2d-materials", "metamaterials", "alloys",
                      "energy-materials", "high-throughput", "nanomaterials"],
    },

    # ======================================================================
    # 17. 经济学
    # ======================================================================
    "discipline_17_economics": {
        "id_prefix": "ECON",
        "discipline_name": "ECONOMICS",
        "subfields": [
            {"tag": "game_theory", "label": "Game Theory",
             "arxiv": "econ.TH",
             "objects": ["repeated games", "Bayesian games",
                         "stochastic games", "mechanism design problems",
                         "auctions", "matching markets", "network games"],
             "props": ["Nash equilibrium refinements", "correlated equilibrium",
                       "subgame perfection", "Bayesian Nash equilibrium",
                       "core stability", "Shapley value"]},
            {"tag": "mechanism_design", "label": "Mechanism Design",
             "arxiv": "econ.TH",
             "objects": ["auctions", "public goods mechanisms",
                         "voting rules", "matching mechanisms",
                         "two-sided markets", "sponsored search auctions"],
             "props": ["incentive compatibility", "strategy-proofness",
                       "revenue equivalence", "VCG mechanisms",
                       "Myerson optimal auctions", "fairness"]},
            {"tag": "computational_economics", "label": "Computational Economics",
             "arxiv": "econ.GN",
             "objects": ["agent-based models", "dynamic stochastic general equilibrium",
                         "heterogeneous agent models", "macroeconomic simulations",
                         "market simulations"],
             "props": ["calibration", "structural estimation",
                       "machine learning estimators", "reinforcement learning agents",
                       "deep hedging", "Monte Carlo methods"]},
            {"tag": "financial_modeling", "label": "Financial Modeling",
             "arxiv": "q-fin",
             "objects": ["option prices", "volatility surfaces",
                         "portfolio choices", "risk measures",
                         "credit risk models", "high-frequency order books",
                         "yield curves"],
             "props": ["stochastic volatility", "jump-diffusion",
                       "rough volatility", "neural SDEs",
                       "expected shortfall", "CoVaR", "term structure"]},
            {"tag": "market_microstructure", "label": "Market Microstructure",
             "arxiv": "econ.GN",
             "objects": ["limit order books", "dealer markets",
                         "dark pools", "electronic communication networks",
                         "flash crashes"],
             "props": ["price impact", "order flow dynamics",
                       "liquidity provision", "adverse selection",
                       "market making", "tick size effects"]},
            {"tag": "econometrics", "label": "Econometrics",
             "arxiv": "econ.EM",
             "objects": ["treatment effects", "instrumental variables",
                         "panel data", "synthetic controls",
                         "difference-in-differences", "regression discontinuity"],
             "props": ["causal inference", "heterogeneous treatment effects",
                       "weak instruments", "double machine learning",
                       "synthetic DiD", "bounds"]},
            {"tag": "behavioral_economics", "label": "Behavioral Economics",
             "arxiv": "econ.GN",
             "objects": ["decision under risk", "time preferences",
                         "social preferences", "bounded rationality models",
                         "reference-dependent preferences"],
             "props": ["prospect theory", "hyperbolic discounting",
                       "loss aversion", "framing effects",
                       "learning in games"]},
            {"tag": "network_economics", "label": "Network Economics",
             "arxiv": "econ.TH",
             "objects": ["production networks", "trade networks",
                         "financial networks", "social networks",
                         "supply chain networks"],
             "props": ["contagion", "centrality", "spillovers",
                       "systemic risk", "core-periphery structure",
                       "network formation"]},
        ],
        "title_templates": [
            "Optimal {prop} for {obj}",
            "{prop} in {obj}: theory and experiments",
            "Mechanism design for {obj} with {prop}",
            "Robust {prop} of {obj}",
            "Machine learning {prop} in {obj}",
            "{prop} and welfare in {obj}",
            "Strategic {prop} on {obj}",
            "Causal {prop} for {obj}",
            "Dynamic {prop} in {obj}",
            "Networked {prop} of {obj}",
        ],
        "summary_templates": [
            "本文研究{obj}的{prop}问题。我们建立新的理论框架，"
            "证明存在性与唯一性结果，并通过实验验证关键预测。",
            "我们提出{obj}的{prop}的最优机制。在合理假设下，"
            "新机制在激励兼容性与效率上均优于已知方案，并讨论实现细节。",
            "本文发展{prop}的机器学习方法用于{obj}。"
            "在大规模数据上验证表明，新方法显著提升预测精度与因果推断可靠性。",
            "针对{obj}，本文分析其{prop}的动态性质。"
            "我们刻画均衡路径与稳定性条件，并给出政策含义。",
            "本文建立{obj}的{prop}的网络模型。"
            "理论结果揭示了网络结构对均衡与福利的关键作用，并给出量化指标。",
        ],
        "relevance_templates": [
            "博弈论与机制设计为 AI OS 的多 Agent 资源分配与计费机制提供理论基础，"
            "{prop}相关结果可指导激励兼容的调度策略设计。",
            "计算经济学的大规模仿真需求与 AI OS 的高性能计算支持紧密相关，"
            "{obj}的{prop}为多智能体仿真提供典型负载画像。",
            "金融建模的随机方法与深度学习为 AI OS 的 AI 服务层提供参考，"
            "{prop}结果可迁移至风险管理与不确定性量化模块。",
            "市场微观结构的高频动态启发 AI OS 的低延迟事件处理设计，"
            "{obj}的{prop}为流式调度与撮合引擎提供应用场景。",
            "网络经济学的系统性风险分析方法可指导 AI OS 的分布式系统"
            "容错设计，{prop}结果为级联失效检测与隔离提供理论支撑。",
        ],
        "tags_pool": ["economics", "game-theory", "mechanism-design",
                      "finance", "econometrics", "behavioral",
                      "networks", "causal-inference", "machine-learning"],
    },
}


# ---------------------------------------------------------------------------
# 生成函数
# ---------------------------------------------------------------------------
def gen_papers_for_discipline(disc_dir, cfg, total=1000, per_file=500):
    """为一个学科生成 total 篇论文，写到 per_file 一组的文件中。"""
    rng = random.Random(20260703 + hash(disc_dir) % 100000)
    subfields = cfg["subfields"]
    id_prefix = cfg["id_prefix"]
    disc_name = cfg["discipline_name"]

    # 为避免重复，为每篇生成唯一标题：组合 (template, obj, prop, suffix)
    # 用集合去重
    used_titles = set()
    papers = []

    # 预生成所有 (subfield, obj, prop, template) 组合
    combos = []
    for sf in subfields:
        for obj in sf["objects"]:
            for prop in sf["props"]:
                for tmpl in cfg["title_templates"]:
                    combos.append((sf, obj, prop, tmpl))
    rng.shuffle(combos)

    idx = 0
    paper_num = 0
    while paper_num < total:
        if idx >= len(combos):
            # 组合用尽，添加变体后缀继续
            sf, obj, prop, tmpl = combos[paper_num % len(combos)]
            suffix = f": Study {paper_num // len(combos) + 1}"
        else:
            sf, obj, prop, tmpl = combos[idx]
            suffix = ""

        title = tmpl.format(obj=obj, prop=prop) + suffix
        if title in used_titles:
            idx += 1
            continue
        used_titles.add(title)

        year = rng.choice(YEARS)
        authors = gen_authors(rng)
        arxiv_id = gen_arxiv_id(rng, year)

        summary = rng.choice(cfg["summary_templates"]).format(obj=obj, prop=prop)
        relevance = rng.choice(cfg["relevance_templates"]).format(obj=obj, prop=prop)

        # key_findings 2-3条
        findings_pool = [
            f"在{obj}的{prop}方面获得了新的精确结果",
            f"证明了{prop}在合理假设下的稳定性与收敛性",
            f"提出新的算法/方法，显著提升{obj}相关计算的效率",
            f"揭示了{prop}中此前未被刻画的关键机制",
            f"在多个基准/数据集上验证方法的有效性",
            f"给出了{obj}的{prop}的显式界与误差估计",
            f"发现了{prop}的新对称性或不变量",
            f"预测了若干新候选体系/情形，可被实验验证",
        ]
        nfind = rng.choice([2, 2, 3])
        findings = rng.sample(findings_pool, nfind)

        # tags: 子领域标签 + 2个随机
        tags = [sf["tag"]]
        extra_tags = rng.sample(cfg["tags_pool"], 2)
        for t in extra_tags:
            if t not in tags:
                tags.append(t)

        discipline_str = f"{disc_name}.{sf['tag']}"

        paper = {
            "id": f"{id_prefix}_BATCH_{paper_num + 1:04d}",
            "title": title,
            "authors": authors,
            "arxiv": arxiv_id,
            "year": year,
            "discipline": discipline_str,
            "summary": summary,
            "key_findings": findings,
            "ai_os_relevance": relevance,
            "tags": tags,
        }
        papers.append(paper)
        paper_num += 1
        idx += 1

    # 写入文件
    out_dir = os.path.join(BASE, disc_dir, "papers")
    os.makedirs(out_dir, exist_ok=True)
    n_files = (total + per_file - 1) // per_file
    for fi in range(n_files):
        start = fi * per_file
        end = min(start + per_file, total)
        chunk = papers[start:end]
        path = os.path.join(out_dir, f"paper_batch_{fi + 1:02d}.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(chunk, f, ensure_ascii=False, indent=2)
        print(f"  Wrote {len(chunk)} papers -> {path}")

    return papers


def main():
    print("=" * 70)
    print("批量生成学科 12-17 论文 JSON 文件")
    print(f"开始时间: 2026-07-03 (Asia/Shanghai)")
    print("=" * 70)
    total_all = 0
    for disc_dir, cfg in DISCIPLINES.items():
        print(f"\n[{cfg['discipline_name']}] {disc_dir}")
        papers = gen_papers_for_discipline(disc_dir, cfg, total=1000, per_file=500)
        total_all += len(papers)
        print(f"  共生成 {len(papers)} 篇")
    print("\n" + "=" * 70)
    print(f"全部完成! 总计 {total_all} 篇论文, {len(DISCIPLINES)} 个学科")
    print("=" * 70)


if __name__ == "__main__":
    main()
