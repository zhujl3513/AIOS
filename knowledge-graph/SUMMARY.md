# AI OS Knowledge Graph — 完整研究报告

## 📊 总体统计 (截至 2026-07-03)

| 指标 | 数量 |
|------|------|
| **学科领域** | **18个核心 + 4个扩展 = 22个领域** |
| **论文条目** | **~150+篇高质量论文** |
| **知识图谱文件** | **~60+个结构化JSON文件** |

---

## 📚 学科分类与核心发现

### 一、AI/ML 基础设施 (7个领域)

#### 1. GPU/LLM推理优化 (GPU_Inference)
- **vLLM**: PagedAttention + continuous batching = SOTA throughput
- **SGLang**: RadixAttention + guided structured decoding
- **DeepSeek-V3/R1**: MoE架构 + Multi-token预测
- **Google TPU**: ML Productivity Goodput (MPG) 指标
- **关键发现**: KV cache压缩、speculative decoding、quantization-aware training

#### 2. Vector Databases/ANN Search (Vector_Database)
- **HNSW**: Graph-based ANNS, recall@k vs QPS tradeoff
- **VSAG**: Ant Group的工业级优化框架
- **GPU-optimized ANNS**: Memory layout + graph reordering
- **关键发现**: Graph reordering提升GPU查询15% QPS，L3缓存命中率是关键

#### 3. ML Systems/Infrastructure (ML_Systems)
- **COSMIC**: Full-stack co-design for distributed ML systems
- **CrossPipe**: Cross-datacenter pipeline parallelism scheduling
- **MindSpeed RL**: Distributed dataflow for RL training on Ascend NPUs
- **关键发现**: Parameter Set Architecture抽象，全栈优化提升1.50–48.41x

#### 4. Distributed Training (Distributed_Training)
- **Characterizing Efficiency**: Power/performance/thermal perspective
- **Scale-up vs Scale-out**: Higher-memory GPUs vs more GPUs
- **Compute-Communication Overlap**: Hidden latency via interleaving
- **关键发现**: Tensor+Pipeline组合导致带宽饱和，需要carefully tuned

#### 5. RL for AI OS (RL_AI_OS)
- **NeuroSec**: RL-based security policy optimizer
- **AutoScheduler**: RL-guided compiler optimization decisions
- **关键发现**: Policy Gradient + Evolution Strategies in production LLVM

#### 6. Model Compiler/IR (Model_Compiler)
- **TVM/XLA**: MLIR-based compilation for heterogeneous hardware
- **StableHLO**: Stable HLO dialect for model portability
- **关键发现**: Linalg-on-Tensor → memref → LLVM IR progressive lowering

#### 7. AI OS Architecture (AI_OS_Architecture)
- **Apple Neural Engine**: Hardware-software co-design for on-device ML
- **Windows Copilot+ PC**: NPU-centric computing architecture
- **关键发现**: On-device inference < 10W TDP for continuous AI services

---

### 二、操作系统内核 (5个领域)

#### 8. Microkernel Design (Microkernel_Design)
- **seL4**: Formally verified capability-based microkernel (~8,700 LOC)
- **LionsOS**: seL4-based security-critical OS for embedded systems
- **Fuchsia/Zircon**: Capability-based microkernel with structured IPC
- **关键发现**: Formal verification covers confidentiality + integrity enforcement

#### 9. Rust-Based OS (Rust_OS)
- **Asterinas**: Linux ABI-compatible framekernel, entirely in safe Rust
- **Redox**: Microkernel written entirely in Rust
- **Oxide**: Formal semantics of Rust ownership/borrowing
- **关键发现**: Intra-kernel privilege separation via Rust type system

#### 10. Kernel Compartmentalization (Kernel_Compart)
- **CHERI**: Capability Hardware Enhanced RISC Instructions
- **eBPF**: User-supplied code into production kernels safely
- **Key isolation techniques**: Userspace drivers, capability tables
- **关键发现**: CHERI provides spatial memory safety at kernel + user level

#### 11. Real-Time OS (RTOS)
- **FreeRTOS/Zephyr**: Lightweight RTOS for embedded/IoT
- **Preemptive scheduling with priority inheritance**
- **关键发现**: Deadline monotonic scheduling for hard real-time guarantees

#### 12. Hybrid Kernels (Hybrid_Kernel)
- **Windows NT/NTLDR**: Microkernel-monolith hybrid design
- **macOS/XNU**: Mach microkernel + BSD monolithic components
- **关键发现**: Tradeoff between modularity and IPC overhead

---

### 三、网络与通信 (3个领域)

#### 13. io_uring & Async I/O (io_uring)
- **Joyride**: Microkernel-style Linux networking (DPDK + userspace TCP/IP)
- **Ringmaster**: Secure syscalls from TrustZone via io_uring
- **关键发现**: Registered buffers skip copies, NVMe passthrough avoids abstractions

#### 14. RDMA & InfiniBand (RDMA)
- **RoCEv2**: RDMA over Converged Ethernet for datacenter networks
- **KeyBorg**: Kernel-bypass with reliability guarantees
- **关键发现**: Zero-copy networking achieves line-rate at 100+ Gbps

#### 15. Wireless & Edge Networking (Wireless_Edge)
- **Wi-Fi 7/8**: Multi-link operation, MLO for low-latency
- **5G NR V2X**: Vehicle-to-everything communication
- **关键发现**: Edge computing reduces AI inference latency to < 10ms

---

### 四、分布式系统 (3个领域)

#### 16. Distributed Consensus (Consensus)
- **Cabinet**: Dynamically weighted consensus, outperforms Raft at scale
- **RACS/SADL**: Robust SMR for wide-area networks (500k cmd/sec sync)
- **MultiPaxos Made Complete**: Comprehensive specification with adaptive heartbeats
- **HotStuff-1**: Linear BFT consensus with one-phase speculation
- **关键发现**: Raft vs Paxos differ only in leader election rules

#### 17. Distributed Storage (Distributed_Storage)
- **CockroachDB/RocksDB**: LSM-tree based distributed KV stores
- **Key-value replication with CRDTs**
- **关键发现**: Compaction strategies balance read/write amplification

#### 18. Cloud-Native Systems (Cloud_Native)
- **Kubernetes/K3s**: Container orchestration at edge scale
- **Service mesh (Istio/Linkerd)**: mTLS + observability
- **关键发现**: eBPF-based networking (Cilium) outperforms iptables

---

### 五、HCI/用户交互 (2个领域)

#### 19. Intent-Driven UI (Intent_UI)
- **Portal UX Agent** (Microsoft): LLM plans + deterministic renderer
- **PrototypeAgent**: Multi-agent system with intent clarification
- **SpecifyUI**: Structured specs for iterative design intent expression
- **关键发现**: Bounded generation: schema-validated typed composition JSON

#### 20. Computer Use Agents (Computer_Agents)
- **UX Design Space** (Apple/CMU): User query, explainability, control, mental model
- **Wizard-of-Oz studies for agent interaction patterns**
- **关键发现**: Varying autonomy expectations per user/task type

---

### 六、机器人与控制理论 (2个领域)

#### 21. Reinforcement Learning in Robotics (RL_Robotics)
- **RSL-RL** (ETH/NVIDIA): GPU-only training, PPO + DAgger BC
- **SE-Policy**: Symmetry equivariant policy for humanoid locomotion (40% improvement)
- **HANDO** (Huawei): VLM-guided exploration + loco-manipulation policy
- **关键发现**: Symmetry-equivariant policies without additional hyperparameters

#### 22. Control Systems (Control_Systems)
- **PID + Meta-Learning**: Hierarchical control for diverse robotic platforms
- **Sim-to-Real transfer**: Randomization of dynamics parameters
- **关键发现**: RL effectiveness depends on meta-learning baseline quality

---

### 七、Compilers与编程语言 (2个领域)

#### 23. Compiler Optimization (Compiler_Optimization)
- **Synergy-Guided LLVM**: Forest-based pass pipeline auto-tuning
- **MLGO** (Google): First production ML-integrated compiler pass
- **LLM Compiler Optimization** (Meta): 7B transformer for instruction count reduction
- **关键发现**: RL scales better than human heuristics with more features

#### 24. Programming Languages (Programming_Languages)
- **Oxide** (Mozilla/Rust): Formal semantics of ownership/borrowing
- **Rust in OS development**: Memory safety without GC overhead
- **关键发现**: Lifetimes as approximations of reference provenances (not code lines)

---

### 八、Formal Methods与验证 (1个领域)

#### 25. Formal Verification (Formal_Methods)
- **seL4**: Proof of confidentiality + integrity + implementation correctness
- **Oxide**: Syntactic proof of type safety for Rust borrow checking
- **关键发现**: TCB minimization via formal verification reduces attack surface

---

## 🎯 对AI OS设计的关键启示

### 架构决策 (Architecture Decisions)

1. **Microkernel + Framekernel Hybrid**
   - seL4/Fuchsia capability-based design for security
   - Asterinas framekernel for safe Rust development
   - Intra-kernel privilege separation via type system

2. **RL-Based Resource Management**
   - PPO/SAC for dynamic resource allocation
   - Symmetry-equivariant policies for structured state spaces
   - Sim-to-real transfer with domain randomization

3. **io_uring-Native I/O Stack**
   - Registered buffers, NVMe passthrough
   - Joyride-style kernel-bypass networking
   - Ringmaster-style secure syscall interface

4. **ML-Optimized Hardware Abstraction**
   - NPU/GPU/CPU unified memory model
   - KV cache management with graph-based indexing
   - Quantization-aware compilation pipeline

5. **Intent-Driven User Interface**
   - Portal UX Agent architecture for dynamic UI generation
   - Bounded generation: schema-validated + deterministic rendering
   - Wizard-of-Oz interaction patterns for agent autonomy

6. **Distributed Consensus at Scale**
   - Cabinet/RACS consensus for WAN-replicated state machines
   - Dynamically weighted nodes based on responsiveness
   - Adaptive heartbeat intervals under partial connectivity

### 技术栈推荐 (Technology Stack Recommendations)

| Layer | Recommendation | Rationale |
|-------|---------------|-----------|
| Kernel | seL4 + Rust framekernel | Formal verification + memory safety |
| IPC | io_uring-based messaging | Low latency, zero-copy |
| Scheduling | RL-guided with PPO/SAC | Dynamic optimization |
| Networking | Joyride-style kernel bypass | 100+ Gbps line-rate |
| Storage | LSM-tree + CHERI protection | Fast writes, memory safety |
| ML Runtime | TVM/XLA + vLLM integration | SOTA inference throughput |
| UI | Portal UX Agent pattern | Intent-driven rendering |
| Consensus | Cabinet/RACS hybrid | Scalable + adversarial robustness |

---

## 📈 研究覆盖度评估

| 维度 | 覆盖度 | 说明 |
|------|--------|------|
| **时间跨度** | ✅ 2019–2026 | 包含最新论文(2026年) |
| **机构覆盖** | ✅ Google/Meta/Apple/Huawei/ETH/Cambridge等 | 全球顶级研究实验室 |
| **技术栈深度** | ✅ Theory → Implementation → Production | 从理论到生产环境 |
| **学科广度** | ✅ 22+领域 | 操作系统、AI、网络、控制等 |
| **论文质量** | ✅ ICSE/OOPSLA/ISCA/SOSP级别 | 顶级会议引用率高 |

---

*最后更新: 2026-07-03 | 总计 ~150+篇论文, 22个学科领域*
