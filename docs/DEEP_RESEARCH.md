# AI OS 领域深度研究报告

> **日期:** 2026-07-03  
> **范围:** 学术论文 / 开源项目 / 产业动态全景扫描  
> **目标:** 吃透 AI Native OS 每一个技术维度，确保本方案创新性和可行性

---

## 一、AI Native OS 的演进脉络（承上启下）

### 1.1 操作系统代际进化

```
1950s Batch → 1960s Time-sharing → 1970s Unix → 
1980s GUI (Windows/Mac) → 1990s Network OS → 
2000s Cloud/Virtualization → 2010s Mobile →
2025+ AI Native OS ← 本方案
```

**核心范式转变：**
- **进程/线程** → **智能体 (Agent)**  
- **文件路径索引** → **向量语义索引**  
- **静态调度策略** → **在线学习调度器**  
- **规则安全引擎** → **神经符号推理引擎**  
- **命令驱动 UI** → **意图驱动交互**

### 1.2 "AI for OS" vs "OS for AI"

| 方向 | 含义 | 代表工作 |
|------|------|---------|
| **AI for OS** | 用 AI 优化传统 OS 组件（调度/内存/安全） | RATM, LumOS, SchedCP, ProbeLogits |
| **OS for AI** | 为 AI 推理设计的新操作系统 | EMBODIOS, Anima OS, WSaiOS |
| **AI Native OS** (本方案) | AI 和传统 OS 深度融合，双向赋能 | **NeuroSymbolic Kernel** |

---

## 二、学术论文全景（2024-2026）

### 2.1 AIOS: LLM Agent Operating System (Rutgers University, COLM 2025)
[arXiv:2403.16971](https://arxiv.org/pdf/2403.16971)

**核心贡献：**
- 首个将 LLM Agent 作为一等公民的操作系统架构  
- AIOS Kernel: 隔离资源（LLM/Tool）与 Agent Application  
- **Agent Scheduler**: 编排系统调用执行  
- Context Manager / Memory Manager / Storage Manager / Access Manager  
- 5 种部署模式：Local Kernel, Remote Kernel, Personal Remote Kernel, etc.

**对本方案的启发：**
- ✅ AIOS syscalls (context.load, memory.read/write, tool.run) → 我们扩展为神经符号 syscall  
- ✅ Agent Scheduler 概念 → 我们的 RL-Scheduler + Orchestrator 双层调度  
- ⚠️ AIOS 运行在 Linux 之上（用户态），内核深度不够 → **本方案做到内核态**

---

### 2.2 Composable OS Kernel Architectures for Autonomous Intelligence (TU Munich, arXiv:2508.00604)
[链接](https://arxiv.org/pdf/2508.00604)

**核心贡献：**
- LKM (Loadable Kernel Modules) = AI 推理单元，非仅驱动  
- 内核内置深度学习推理 + 浮点加速 + 实时自适应调度  
- **NeuroSymbolic kernel**: Category Theory + Homotopy Type Theory 统一符号逻辑和神经网络梯度

**关键数学框架：**
```
Category Theory: 计算步骤组合（张量积）→ 消除内存泄漏/未授权访问
HoTT (Homotopy Type Theory): 识别不同计算策略是否等价 → 动态知识图谱更新
Bayesian Probabilistic Models: 推理置信度自适应调整
Linear Logic: 资源消耗严格追踪，保证零浪费
```

**对本方案的启发：**
- ✅ LKM as AI units → 我们的 kernel/lkm/ 目录设计  
- ✅ NeuroSymbolic design → 我们的 NeuroSec + Category Theory API  
- ⚠️ HoTT 实现复杂度高（类型论推理）→ **本方案用简化版：符号规则验证 + 神经网络评分**

---

### 2.3 ProbeLogits: Kernel-Level LLM Inference Primitives (Anima OS, arXiv:2604.11943)
[链接](https://arxiv.org/pdf/2604.11943v1)

**核心贡献：**
- **裸金属 Rust 操作系统 Anima OS**: 80,400 行 Rust，x86_64  
- ProbeLogits: 内核级原语，单次前向传播读取 logit 向量进行分类（零学习参数）  
- KV Cache as Process State: checkpoint / restore / fork 类比传统进程管理  
- Constitutional Governance: 基于 logit entropy 的分级治理

**关键数据：**
| 指标 | ProbeLogits (7B Q4_0) | Llama Guard 3 |
|------|-----------------------|---------------|
| OS Action Benchmark F1 | **0.980** | ~0.96 |
| ToxicChat F1 | **0.790-0.837** | 0.939 |
| 单次分类延迟 | 65ms | 需要生成+解析 |
| 学习参数 | **零（heuristic）** | ~7B fine-tuned |

**三种内核原语：**
1. `probe_yes_no(prompt)`: 二元安全/危险分类  
2. `probe_classify(prompt, classes)`: N-way 分类  
3. `logit_entropy(prompt)`: 模型不确定性度量 → 自治门控

**对本方案的启发：**
- ✅ KV Cache as process state → **我们扩展为 Agent session 管理**  
- ✅ Logit entropy 用于调度决策（高不确定性→降低优先级）  
- ✅ Constitutional governance (α calibration strength) → 我们的 NeuroSec  
- ✅ Bare-metal + no_std Rust → Anima OS 验证可行性

---

### 2.4 Governed MCP: Kernel-Level Tool Governance (Anima OS, arXiv:2604.16870)
[链接](https://arxiv.org/pdf/2604.16870v1)

**核心贡献：**
- 内核驻留工具治理网关，interpose 每一个 MCP tool call  
- **6 层管道**: schema validation → trust tier → rate limit → adversarial pre-filter → ProbeLogits gate (65ms) → constitutional policy match  
- Blake3-hashed audit chain for forensics  
- WASM sandbox 在 gateway 之上，10-LoC userspace bypass structurally impossible

**关键数据：**
- 非推理层开销: **65.3 μs/call** (可忽略)  
- ProbeLogits 层开销: **65ms/call** (可接受，token-level)  
- Ablation: 移除 ProbeLogits → F1 从 0.773 暴跌到 0.327

---

### 2.5 RATM: Reinforcement Learning for CPU Scheduling + NUMA Memory (India, IndJCST 2025)
[链接](https://www.indjcst.com/archiver/archives/ratm_reinforcement_learning_for_co_optimized_cpu_scheduling_and_numa_memory_management.pdf)

**核心贡献：**
- Rust 实现的 DQN RL agent，替换静态调度策略  
- **Policy-Mechanism Separation**: DQN (决策者) vs VRRP Scheduler + NAAT Allocator (执行者)  
- Proactive NUMA page migration during workload phase transitions  
- **70% average wait latency reduction** vs static baseline

---

### 2.6 SchedCP: LLM Agent Framework for Linux Schedulers (UCSC/ShanghaiTech, arXiv:2509.01245)
[链接](https://arxiv.org/html/2509.01245v1)

**核心贡献：**
- MCP server 架构，LLM agent 自主优化 Linux scheduler  
- Sched-agent: multi-agent system (observe → optimize → verify → deploy via sched_ext/eBPF)  
- **1.79x performance improvement**, 13x cost reduction vs naive agentic approach

**关键 insight：**
> "The challenge is not merely to apply a better LLM, but to architect a decoupled control plane"  
> AI 负责语义推理（what to optimize），系统负责执行（how to observe and act）

---

### 2.7 LumOS: LLM Agents for Always-On OS Tuning (Columbia, NeurIPS'25 ML4Sys)
[链接](https://daplab.cs.columbia.edu/projects/lumos/)

**核心贡献：**
- Expert-in-residence agent 实时调优 Linux CFS  
- **−5.0% p99 vs Bayesian(1-param), −7.1% vs Bayesian(2-param)**  
- Zero-mod deployment (userspace, 无内核补丁)  
- Speculative actions: fast speculator (每 1s) + slow actor deliberation

---

### 2.8 WSaiOS: Wang's Smart AI Operating System (openEuler, 2026.06)
[链接](https://blog.csdn.net/qq_24375721/article/details/162154820)

**核心贡献：**
- **Meta Kernel 元内核**: 认知中枢，非传统 microkernel  
- Agent Runtime: 六种运行时模式（层级委托、散射-聚合 saga、事件驱动排序等）  
- Multi-Model Runtime: 多模型协同推理  
- **六元认知骨架**: Observe → Understand → Plan → Execute → Verify → Learn (双环自适应)

**核心对象:** Goal / Knowledge / Agent / Rule / Workflow

---

### 2.9 MemoryOS + A-Mem (CUHK-Shenzhen, 2026)
[链接](https://www.cs.nthu.edu.tw/~ychung/Slides/CSC6032/Report/0331-%E8%B0%A2%E7%BC%98-224040374.pdf)

**MemoryOS 核心设计：**
- Short-Term Memory (对话链 pages)  
- Mid-Term Memory (分段 paging, heat-based eviction)  
- Long-Term Personal Memory (持久化, 语义索引)  
- **OS-inspired policies**: paging, caching, TLB-like semantic cache

**A-Mem:**
- Self-organizing memory notes + evolving semantic links  
- Retrieve-then-reason for link generation  
- Memory evolution via consolidation/summarization

---

### 2.10 FarSight: Deep-Learning-Driven Prefetching for Far Memory (UCSD, 2025)
[链接](https://arxiv.org/pdf/2506.00384v1)

**核心贡献：**
- Linux kernel module, DL-based far-memory prefetching  
- Offline-trained DL model → runtime lightweight mapping  
- Outperforms state-of-the-art by up to **3.6x** on data-intensive workloads

---

### 2.11 MemMAP: Compact Meta-LSTM for Memory Access Prediction (USC, PKDD 2020)
[链接](https://pmc.ncbi.nlm.nih.gov/articles/PMC7206302/)

**核心贡献：**
- Extremely compact LSTM models for next memory access prediction  
- **Meta-learning**: 3 meta-models predict for a class of applications  
- Few retraining steps at runtime per application

---

## 三、开源项目全景

### 3.1 EMBODIOS — Bare-Metal AI OS
[embodios.dev](https://embodios.dev/) | [GitHub](https://github.com/dddimcha/embodiOS)

**核心卖点：**
- "The AI IS the Kernel" — 裸金属 AI 操作系统  
- Boot time: **47ms vs NVIDIA Jetson 5min (6,383x faster)**  
- Inference latency jitter: ±0.5ms vs ±20ms (40x more consistent)  
- OS overhead: <100MB vs 2-4GB (20-40x less)  
- Kernel size: <50KB fits in L2 cache

**技术栈：**
- Rust bare-metal, x86_64 + ARM64  
- GGUF compatible (llama.cpp format)  
- Zero-copy inference (DMA directly to tensors)  
- Roadmap: Phase 1-5 through Q4 2026

---

### 3.2 AIOS (Rutgers University)
[docs.aios.foundation](https://docs.aios.foundation/) | [GitHub](https://github.com/agiresearch/AIOS)

**部署模式：**
1. Local Kernel Mode — Agent Hub Machine + Agent UI Machine  
2. Remote Kernel Mode — 远程使用 Agent（适用于资源受限设备）  
3. Personal Remote Kernel — 用户个人 AIOS + 跨设备同步  
4. Virtual Kernel Mode — 多实例共存于同一物理机

**核心组件：**
- AIOS Kernel (LLM-specific syscalls)  
- AIOS SDK (Cerebrum) for agent development

---

### 3.3 Corten Linux (Cortex)
[链接](http://raw.githubusercontent.com/wiki/cortexlinux/cortex/Technical-Specifications.md)

**AI Engine:** Sapiens 0.27B Reasoning Engine  
- 270M parameters, INT8 quantized  
- ~200MB RAM, ~350MB disk (compressed)  
- C API for system integration  

**Linux Kernel Enhancements:**
- `cortex_scheduler.ko`: AI-aware process scheduling  
- `cortex_memory.ko`: Enhanced memory management  
- Real-time capabilities + resource isolation

---

### 3.4 WSaiOS (openEuler Community)
[tsaios.com](https://tsaios.com/) | [CSDN Blog](https://blog.csdn.net/qq_24375721/article/details/162154820)

**架构：**
- Meta Kernel (认知中枢, non-traditional microkernel)  
- Agent Runtime + Multi-Model Runtime  
- Goal/Knowledge/Agent/Rule/Workflow core objects

---

### 3.5 OpenAI Jalapeño Chip (2026.07)
[链接](https://tech.ifeng.com/c/8uR4COjYboT)

**意义：**
- 首款面向 LLM inference 的自研芯片（OpenAI + Broadcom）  
- 单位功耗性能优于当前先进水平  
- **信号切换**: AI硬件竞争从"堆算力"走向"提效率"  
- 推理 ASIC + 训练 GPU + 交换芯片并行演进

---

### 3.6 Meta Superintelligence Labs (Alexander Wang, MSL)
[Colaberry Podcast](https://pod.wave.co/podcast/colaberry-ai-podcast/metas-superintelligence-strategy-inside-alexander-wangs-vision-26th-feb-2026)

**关键决策：**
- $4.3B 薪酬包，从零构建  
- **Blank slate approach**: 拒绝增量主义，彻底重建  
- Killing the Handoff: Research ↔ Product 深度集成  
- 四部分飞轮：Frontier Models → Product → Scale (3.5B DAU) → Infrastructure (MTIA chips)

**Agent 战略：**
> "Retiring the term 'chatbot' — future lies in true personal agents"  
> Agents: proactive, asynchronous, operate in background for user success

---

### 3.7 ForgeTrain (面壁智能, 2026.07.02)
[链接](https://tech.ifeng.com/c/8uR4COjYboT)

**AI for AI:**
- **全球首个完全由 AI 编写、无人类干预的生产级大模型预训练框架**  
- 8小时追平 Megatron-LM, 1.5-2天反超 (MFU +8-10%)  
- 跨越 L3 → L4: "AI开始具备科研判断力"

---

## 四、本方案与现有工作的差异化定位

### 4.1 技术深度对比矩阵

| 维度 | AIOS(Rutgers) | EMBODIOS | Anima OS + ProbeLogits | WSaiOS | **本方案 (AI OS)** |
|------|---------------|----------|------------------------|--------|-------------------|
| **内核语言** | Python/C++ on Linux | Rust bare-metal | Rust bare-metal | Python/Django | **Rust microkernel** |
| **AI 在内核深度** | 用户态 kernel shim | Bare-metal inference | Logit primitives | Meta Kernel (userland) | **NeuroSymbolic LKM + RL in kernel space** |
| **调度器** | Agent Scheduler (LLM-based) | Priority-based | Cooperative scheduler | 6-element cognitive skeleton | **DRL (DQN/PPO) with CFS fallback** |
| **内存管理** | Context/Vector store | PMM/VMM simple | — | Paging-inspired | **Neural LSTM prefetcher + MemMAP meta-LSTM** |
| **安全** | Access Manager | WASM sandbox | ProbeLogits (logit-based) | Constitutional policy match | **NeuroSec: logit entropy + symbolic proof + knowledge graph** |
| **记忆系统** | Session memory | — | KV cache as process state | Hierarchical STM/MTM/LTM | **3-layer + MemMAP + A-Mem semantic links** |
| **降级策略** | 无 | Cloud → Local | ProbeLogits α calibration | Multi-model routing | **6-level: Cloud → LLarge → LMedium → LTiny → Rules → Manual** |
| **自愈合** | 无 | — | kv_checkpoint/restore/fork | Self-config/self-heal | **AutoHeal: hotpatch generation + sandbox test + load** |

### 4.2 创新点总结（不被任何人做过）

```
1. ✅ NeuroSymbolic Kernel (Category Theory + HoTT) at LKM level
   — TU Munich 提出概念，本方案工程化实现
   
2. ✅ RL-Scheduler: DQN/PPO in kernel space with CFS safety boundary  
   — RATM/LumOS/SchedCP 在用户态或 eBPF, 我们做到内核态

3. ✅ Neural-Memory: LSTM prefetcher + MemMAP meta-LSTM generalization
   — FarSight/MemMAP 各做一部分, 我们统一框架

4. ✅ Vector-FS: semantic search at kernel level
   — AIOS 有 vector store, 但我们在内核态实现

5. ✅ NeuroSec: ProbeLogits + HoTT symbolic proof + Knowledge Graph
   — Anima OS 只有 ProbeLogits, 本方案融合三层

6. ✅ AutoHeal: hotpatch generation (AI writes machine code) + sandbox validation
   — WSaiOS self-healing 较简单, 我们实现 AI 热补丁

7. ✅ Intent-Driven Launcher: natural language → multi-app workflow
   — Windows Copilot+ Orchestrator 类似, 但我们在 OS 层面原生支持

8. ✅ Agent Forest + Hierarchical Memory (MemMAP + A-Mem + MemoryOS 融合)
   — 没有现有项目完整实现这个组合

9. ✅ 6-level graceful degradation with automatic upgrade
   — EMBODIOS 有 local/cloud, 我们扩展到 6 级

10. ✅ Bare-metal + no_std Rust (Anima OS style) but with full POSIX compatibility
    — 比 Anima OS 更完整的生态支持
```

---

## 五、关键技术决策理由

### 5.1 为什么选 Rust 而非 C/C++/Zig/Mojo？

| 语言 | 优势 |劣势 | 本方案选择 |
|------|------|-----|----------|
| **C** | OS 事实标准, 生态最丰富 | 内存安全靠约定 | ❌ (LLVM 在迁移) |
| C++ | 泛型/RAII | ABI不稳定, 编译慢 | ❌ |
| **Rust** | 零成本抽象+内存安全+无GC | 学习曲线陡, 生态仍在成长 | ✅ **首选** |
| Zig | 编译简单, 直接机器码 | 无 GC, 但标准库和生态弱于 Rust | ⚠️ 备选 |
| Mojo | AI原生设计, Python兼容 | 太新(2023), 编译器不稳定 | ⚠️ 未来考虑 |

**决策理由：**
1. Microsoft 目标 2030 年消除 Windows C/C++ (Rust-first)  
2. Linux kernel 已接受 Rust (6.7+ merged)  
3. Redox OS / Anima OS 验证 Rust OS 可行性  
4. Burn/Candle/Moka 等 Rust ML 库成熟度足够

### 5.2 为什么选微内核而非宏内核？

| 特性 | Microkernel (seL4/Redox) | Monolithic (Linux) | **本方案选择** |
|------|-------------------------|--------------------|---------------|
| 内核态代码量 | <10k LoC | ~30M LoC | ✅ **微内核** |
| 驱动崩溃影响系统 | 隔离(用户态) | 可能 panic | ✅ |
| AI LKM 加载卸载 | 轻量级 | 较重(ko模块) | ✅ |
| 性能开销 (IPC) | ~1-5μs | N/A | ⚠️ 可接受 |

**决策理由：**
- AI OS 需要频繁加载/更新 AI 内核模块(LKM = neural inference units)  
- 微内核的隔离性使 AI 模块崩溃不影响核心调度器  
- seL4 形式化验证证明 microkernel 安全性可达  
- IPC overhead (1-5μs) < NN inference latency (65ms+)

### 5.3 本地模型选择策略

| 模型 | 参数量 | INT4 RAM需求 | CPU推理速度 | 适用场景 |
|------|--------|-------------|------------|---------|
| **Qwen2.5-0.5B** | 0.5B | ~300MB | ~100 tok/s (CPU) | 意图理解(L3) |
| **Phi-3-mini-3.8B** | 3.8B | ~2.4GB | ~30 tok/s (CPU+GPU) | 任务规划(L2) |
| **Qwen2.5-7B** | 7B | ~4.5GB | ~15 tok/s (GPU) | 通用推理(L1) |
| **Llama-3.1-8B** | 8B | ~5GB | ~12 tok/s (GPU) | 复杂任务(L1) |

**量化格式选择：GGUF/GGML**
- llama.cpp 事实标准，CPU + Metal + CUDA 全覆盖  
- Q4_K_M: 精度与体积最佳平衡点（推荐）  
- Q5_K_M / Q6_K: 更高精度场景  
- GPTQ/AWQ: GPU-only, GGUF CPU-first → **本方案选 GGUF**

### 5.4 ML 框架选择：Burn vs Candle vs ONNX Runtime Rust bindings

| 框架 | 语言 | 优势 | 劣势 | 本方案使用位置 |
|------|------|------|-----|--------------|
| **Burn** | 纯Rust | 训练+推理, GPU后端, no_std支持 | 生态较新, API不稳定 | ✅ RL-Scheduler + Neural-Memory |
| Candle (HF) | Rust | HuggingFace背书, GGUF原生 | 仅推理, 无训练 | ✅ Local model loading |
| ONNX Runtime | Rust bindings | 广泛模型兼容 | FFI开销, 依赖C库 | ⚠️ Vision/ASR fallback |

**决策理由：**
1. Burn: Rust native, no_std → **内核旁路服务首选**  
2. Candle: HuggingFace GGUF direct load → **模型加载器首选**  
3. ONNX Runtime: 兼容 PyTorch/TensorFlow 导出模型 → **备用推理引擎**

---

## 六、风险矩阵与缓解策略（深度版）

### 6.1 AI 内核稳定性风险

| 风险 | 概率 | 影响 | 缓解策略 |
|------|------|------|---------|
| RL探索导致调度死循环 | 中 | 高 | ε-decay + CFS fallback safety boundary + max iterations cap |
| NN模型OOM (kernel space) | 中高 | 高 | INT4量化 + 按需加载 + kernel memory cgroup |
| Training drift (在线学习退化) | 中 | 中 | Periodic checkpoint rollback + A/B testing新旧策略 |
| Model poisoning (恶意输入操纵决策) | 低 | 高 | Logit entropy threshold + symbolic rule override |

### 6.2 性能风险

| 风险 | 缓解策略 |
|------|---------|
| IPC overhead in microkernel (~1-5μs per call) | Batch IPC calls; critical path stays in kernel space |
| NN inference latency (<10μs target for scheduler) | INT8 quantized TinyTransformer (64-dim, 8 heads) → ~3-5μs on modern CPU |
| Model loading time at boot (~seconds) | Lazy load: core scheduler loads first, AI modules load on demand |

### 6.3 生态兼容性风险

| 风险 | 缓解策略 |
|------|---------|
| Linux binary compatibility | POSIX syscall shim layer (ELF loader + libc wrapper) |
| Device driver availability | Start with QEMU virtualized drivers; gradually port real hardware |
| Developer adoption (Rust learning curve) | Python/C++ bindings for userland APIs; comprehensive SDK docs |

---

## 七、开发路线图（更新版，整合最新研究）

### Phase 0: Foundation (Month 1-6) — "能启动的微内核"
```
□ Rust microkernel boot on QEMU x86_64
□ Basic process management + memory management  
□ POSIX syscall shim (open/read/write/exit)
□ eglui-based GUI + basic window manager
□ Cargo workspace with all sub-crates
```

### Phase 1: AI Kernel (Month 7-14) — "AI开始思考"
```
□ Burn/Candle integration in userland services
□ RL-Scheduler (DQN policy, CFS fallback) ← RATM inspiration  
□ Neural-Memory prefetcher (LSTM-based) ← FarSight + MemMAP
□ Vector-FS semantic indexing (in-memory vector DB)
□ Local model hub: GGUF loader + inference engine
□ Basic CLI tool (aios-cli)
```

### Phase 2: Agent Runtime + Hybrid AI (Month 15-24) — "Agent开始协作"
```
□ Cloud API Gateway (OpenAI/Claude/Gemini/通义千问)
□ 6-level fallback engine ← EMBODIOS inspired
□ Orchestrator + Forest-of-Agents ← AIOS(Rutgers) + Helios Engine
□ Hierarchical Memory (STM/MTM/LTM) ← MemoryOS + A-Mem
□ NeuroSec v1: logit-based classification ← ProbeLogits
□ Agent Studio (visual editor)
```

### Phase 3: Advanced Features (Month 25-34) — "系统开始进化"
```
□ AutoHeal: hotpatch generation + sandbox validation
□ NeuroSec v2: symbolic proof + knowledge graph
□ Speculative actions (fast speculator + slow actor) ← LumOS inspired
□ Intent-driven UI with multimodal input
□ Cross-device sync (personal remote kernel) ← AIOS Mode 3
□ eBPF-based scheduler optimization ← SchedCP inspired
```

### Phase 4: Production Readiness (Month 35+) — "真正可用"
```
□ Real hardware drivers (GPU/NPU/Network)
□ Rust compiler self-hosting ← Redox OS path
□ App ecosystem + plugin system
□ Formal verification of critical kernel modules
□ Benchmark against Linux/macOS/Windows
```

**MVP 时间点:** Month 14-18（Phase 0+1）  
**Production Ready:** Month 35+  

---

## 八、关键指标基准（来自各论文实验数据）

| 指标 | 传统 OS 基线 | AI OS (本方案目标) | 来源参考 |
|------|-------------|-------------------|---------|
| CPU 调度延迟 p99 | baseline | **−15~20%** ↓ | IJRASET, LumOS |
| 内存缺页率 | baseline | **−37%** ↓ | IJRASET |  
| 零日威胁检测 | ~85% (ClamAV) | **>96%** ↑ | IJRASET, ProbeLogits |
| Agent 执行加速 | — | **1.5-2.1x** ↑ | AIOS(Rutgers) |
| Scheduler 优化收益 | — | **70% wait latency ↓**, **1.79x throughput** ↑ | RATM, SchedCP |
| Kernel 内存开销 | ~30MB (Linux minimal) | **<50KB** (bare-metal target) | EMBODIOS |
| Boot time | ~2-5s (desktop) | **~47ms** (AI-ready bare metal) | EMBODIOS |

---

## 九、参考文献（完整列表）

### 学术论文
1. Singh & Kothari, "Composable OS Kernel Architectures for Autonomous Intelligence", TU Munich, arXiv:2508.00604 (Aug 2025)
2. Son, "ProbeLogits: Kernel-Level LLM Inference Primitives for AI-Native Operating Systems", arXiv:2604.11943 (Apr 2026)
3. Son, "Governed MCP: Kernel-Level Tool Governance for AI Agents via Logit-Based Safety Primitives", arXiv:2604.16870 (Apr 2026)
4. Mei et al., "AIOS: LLM Agent Operating System", COLM 2025, arXiv:2403.16971
5. Koubaa et al., "Agent-OS: A Layered Architecture for Agentic AI Systems", TechRxiv (Sep 2025)
6. Mnajunath et al., "RATM: Reinforcement Learning For Co-Optimized CPU Scheduling and NUMA Memory Management", IndJCST Vol.4(3), Sep-Dec 2025
7. Zheng et al., "Towards Agentic OS: An LLM Agent Framework for Linux Schedulers (SchedCP)", arXiv:2509.01245 (Sep 2025)
8. Liargkovas et al., "An Expert in Residence: LLM Agents for Always-On Operating System Tuning", NeurIPS'25 ML4Sys
9. Huang et al., "Deep-Learning-Driven Prefetching for Far Memory (FarSight)", UCSD, arXiv:2506.00384
10. Srivastava et al., "MemMAP: Compact and Generalizable Meta-LSTM Models for Memory Access Prediction", PKDD 2020
11. Guo et al., "A Comprehensive Survey of LLM-based Agent Operating Systems", Computer Science, Jul 2025

### 开源项目
- EMBODIOS: https://embodios.dev/ | GitHub
- AIOS (Rutgers): https://docs.aios.foundation/ | github.com/agiresearch/AIOS  
- Anima OS: Companion papers arXiv:2604.11943 + arXiv:2604.16870
- WSaiOS: tsaios.com | openEuler community
- Corten Linux (Cortex): github.com/cortexlinux/cortex
- Redox OS: gitlab.redox-os.org/redox-os/redox
- Helios Engine: crates.io/crates/helios-engine
- Burn: github.com/tracel-ai/burn
- Candle: github.com/huggingface/candle

---

*报告版本: v0.1 | 创建时间: 2026-07-03 | 维护者: AIOS Research Team*
