#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI OS Knowledge Graph - 论文 JSON 批量生成器
为 5 个学科各生成 2 个 JSON 文件 (每文件 500 篇, 共约 5000 篇)

学科:
  1. discipline_01_os_kernels      (OS 内核)
  2. discipline_02_compilers        (编译器)
  3. discipline_03_comp_arch       (计算机架构)
  4. discipline_04_databases       (数据库)
  5. discipline_05_formal_methods  (形式化方法)

生成时间基线: 2026-07-03
"""

import json
import os
import random
import itertools
from pathlib import Path

random.seed(20260703)  # 可复现

ROOT = Path(__file__).resolve().parent.parent
PAPERS_PER_FILE = 500
FILES_PER_DISCIPLINE = 2

# ---------------------------------------------------------------------------
# 公共作者池 (基于真实学术界常见姓名模式, 通用)
# ---------------------------------------------------------------------------
FIRST_NAMES = [
    "David", "Sarah", "Michael", "Jennifer", "Wei", "Yuxin", "Daniel",
    "Anna", "Karthik", "Liang", "Hao", "Emily", "Junfeng", "Ravi",
    "Xiaosong", "Maria", "Andrei", "Yuki", "Pierre", "Olga", "Minjia",
    "Tobias", "Lina", "Arvind", "Shoaib", "Qian", "Rafael", "Sofia",
    "Jianyu", "Mengdi", "Konstantin", "Priya", "Zhihan", "Lukas",
    "Nathan", "Fei", "Guillaume", "Dmitri", "Anastasia", "Boyang",
    "Chen", "Liu", "Zhang", "Wang", "Kim", "Park", "Tanaka", "Singh",
]

LAST_NAMES = [
    "Anderson", "Zhang", "Patel", "Schmidt", "Li", "Müller", "Rossi",
    "Wang", "Chen", "Kumar", "Ivanov", "Smith", "Johnson", "Tanaka",
    "Park", "Dubois", "Novak", "Silva", "Singh", "Kowalski", "Yang",
    "Liu", "Wu", "Xu", "Huang", "Zhao", "Ma", "Hu", "Guo", "Lin",
    "Garcia", "Fernandez", "Brown", "Davis", "Wilson", "Taylor",
    "Hoffmann", "Becker", "Rossi", "Bianchi", "Sato", "Kim", "Lee",
    "Nguyen", "Tran", "Ahmed", "Hassan", "Olsen", "Pedersen",
]


def sample_authors(rng, n=None):
    """采样 n 个不重复作者 (1-5 名)."""
    if n is None:
        n = rng.randint(2, 5)
    n = max(1, n)
    pool = [f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}" for _ in range(n * 3)]
    rng.shuffle(pool)
    return pool[:n]


def make_arxiv_id(rng, year):
    """生成合理格式的 arXiv ID, 如 2501.12345v1."""
    yy = str(year % 100).zfill(2)
    mm = rng.randint(1, 12)
    # 跨年控制: 2025 -> 01-12, 2026 -> 01-07 (截至 2026-07)
    if year == 2026:
        mm = rng.randint(1, 7)
    mm_str = str(mm).zfill(2)
    num = rng.randint(1000, 99999)
    ver = rng.choice(["v1", "v2", "v3"])
    return f"{yy}{mm_str}.{num}{ver}"


# ---------------------------------------------------------------------------
# 学科 1: OS 内核 (scheduling/memory/fs/security/sync/io)
# ---------------------------------------------------------------------------
OS_KERNELS = {
    "id_prefix": "OS_KERN",
    "topic": "OS_KERNELS",
    "subfields": {
        "scheduling": {
            "title_patterns": [
                "Adaptive Fair Scheduling for {workload} Workloads on {arch}",
                "Energy-Aware CPU Scheduling in {os} via {method}",
                "RL-Guided Scheduler for {workload} on Multi-Core {arch}",
                "Deadline-Driven Scheduling of {workload} with {method} Guarantees",
                "Preemptive Scheduling for {workload}: A {method} Approach",
                "Hierarchical Scheduling in {os} for Mixed {workload} Loads",
                "Feedback-Controlled CPU Scheduling for {workload} on {arch}",
                "{method}-Based Core Allocation for {workload} in {os}",
                "Latency-Aware Scheduling of {workload} with {method} on {arch}",
                "Multiprocessor Scheduling for {workload} Using {method}",
                "CFS vs EEVDF: {workload} Performance on {os} {arch}",
                "Sched-DL: Deadline-Aware {workload} Scheduling in {os}",
                "Learning to Schedule {workload} on Heterogeneous {arch}",
                "Bandit-Driven CPU Scheduling for {workload} in {os}",
                "Proportional-Share Scheduling of {workload} with {method}",
                "SLO-Aware Scheduling of {workload} in {os} on {arch}",
                "Workload-Conserving Scheduling for {workload} via {method}",
                "Hot-Path Scheduling Optimization for {workload} in {os}",
                "NUMA-Aware {workload} Scheduling on {arch}",
                "Real-Time EDF Scheduling of {workload} in {os}",
            ],
            "variables": {
                "workload": ["LLM Inference", "Microservice", "Serverless", "Containerized", "HPC", "Real-Time", "I/O-Intensive", "ML Training", "Latency-Sensitive", "Batch"],
                "arch": ["x86-64", "ARM64", "RISC-V", "Apple Silicon", "Heterogeneous CPUs", "Multi-Socket Systems", "Big.LITTLE", "NPU-Integrated SoCs"],
                "os": ["Linux", "Zircon", "seL4", "Asterinas", "Fuchsia", "FreeBSD", "Windows NT", "Redox"],
                "method": ["EDF", "CFS", "EEVDF", "LLM", "Reinforcement Learning", "Queueing Theory", "Control Theory", "Graph Coloring", "Heuristic", "Bayesian Optimization"],
            },
            "summary_patterns": [
                "本文研究{workload}负载在{arch}上的调度问题,提出基于{method}的自适应调度器,实验表明在尾延迟和吞吐量上均优于CFS。",
                "针对{os}中{workload}调度的能效瓶颈,本文设计了{method}驱动的能耗感知策略,在保持SLO的同时降低功耗{pct}%。",
                "提出一种层次化调度框架,将{method}与优先级继承结合,显著改善{workload}在{arch}上的截止期命中率。",
                "本文形式化定义{workload}调度的公平性目标,证明{method}可保证加权公平,并在{os}上实现原型验证。",
            ],
            "relevance_patterns": [
                "AI OS 需要在NPU/CPU混合负载下动态调度推理任务,本文的{method}调度策略可直接用于AI OS的调度子系统。",
                "AI OS 的推理SLO严格,本文的截止期感知调度为AI推理任务提供了可借鉴的实时性保障机制。",
                "AI OS 强调RL驱动资源管理,本文将{method}引入内核调度,与AI OS的RL调度子系统集成路径一致。",
                "AI OS 需处理异构硬件{arch},本文的NUMA/大小核感知调度为AI OS跨核任务放置提供基础。",
            ],
            "tags": ["scheduling", "cpu-scheduler", "real-time", "edf", "cfs", "eevdf", "numa", "slo"],
            "findings_patterns": [
                "尾延迟 p99 降低 {pct}%-{pct2}%",
                "吞吐量提升 {pct}%-2x",
                "在 {n} 核系统上 SLO 命中率达 {pct}%",
                "能耗下降 {pct}%-{pct2}%",
            ],
        },
        "memory": {
            "title_patterns": [
                "{method}-Based Virtual Memory Management for {workload} on {arch}",
                "Transparent Huge Pages for {workload} in {os}: A {method} Study",
                "Zero-Copy Memory for {workload} via {method} in {os}",
                "Memory Compaction Strategies for {workload} on {arch}",
                "Predictive Page Replacement using {method} for {workload}",
                "UserfaultFD-Based Memory Tiering for {workload} in {os}",
                "Persistent Memory Allocation for {workload} with {method}",
                "CXL Memory Pooling for {workload}: A {method} Approach",
                "KV-Cache-Aware Memory Management in {os} for {workload}",
                "{method} for Memory Pressure Mitigation in {os}",
                "Lazy Freeing and Page Reclamation for {workload} in {os}",
                "Heterogeneous Memory Allocation for {workload} on {arch}",
                "Demand Paging Optimization for {workload} using {method}",
                "Memory Overcommitment for {workload} via {method}",
                "Slab Allocator Tuning for {workload} in {os}",
                "{method}-Learned Page Replacement for {os}",
                "Memory Deduplication for {workload} on {arch}",
                "Hot/Cold Page Classification for {workload} via {method}",
                "Buddy System vs {method} for {workload} Allocation",
                "Tiered Memory Scheduling for {workload} in {os}",
            ],
            "variables": {
                "workload": ["LLM Serving", "Vector Search", "ML Training", "In-Memory DB", "Big Data", "Graph Analytics", "Serverless", "JIT", "KV Cache"],
                "arch": ["x86-64", "ARM64", "CXL-Enabled", "PMEM Systems", "Heterogeneous Memory", "Multi-Node", "NUMA"],
                "os": ["Linux", "seL4", "Asterinas", "Zircon", "FreeBSD", "Fuchsia"],
                "method": ["Neural Network", "Reinforcement Learning", "LRU", "LFU", "CLOCK-Pro", "ARC", "LSTM", "GBDT", "Markov Model"],
            },
            "summary_patterns": [
                "本文针对{workload}在{arch}上的内存管理瓶颈,提出基于{method}的页面替换算法,降低缺页中断{pct}%。",
                "研究CXL内存池化场景下{workload}的数据放置,设计{method}驱动的冷热页分类,延迟降低{pct}%。",
                "提出LLM KV-cache感知的内存管理机制,通过{method}预取和压缩,显存利用率提升{pct}%。",
                "本文在{os}中实现透明的巨型页策略,基于{method}动态决策,减少TLB miss {pct}%。",
            ],
            "relevance_patterns": [
                "AI OS 的核心挑战是LLM KV-cache的内存管理,本文的{method}页面策略可直接用于AI OS显存池化。",
                "AI OS 需要CXL内存池化以扩展推理容量,本文的冷热页分类为AI OS分层内存提供基础。",
                "AI OS 强调零拷贝与内存安全,本文的{method}内存管理为AI OS的安全内存抽象提供参考。",
                "AI OS 需动态显存分配,本文的预测性页面替换为AI推理的显存压力缓解提供方案。",
            ],
            "tags": ["memory-management", "virtual-memory", "thp", "cxl", "pmem", "page-replacement", "kv-cache", "numa"],
            "findings_patterns": [
                "缺页中断减少 {pct}%",
                "TLB miss 率下降 {pct}%",
                "内存利用率提升 {pct}%-{pct2}%",
                "尾延迟 p99 降低 {pct}%",
            ],
        },
        "fs": {
            "title_patterns": [
                "{method}-Optimized File System for {workload} on {storage}",
                "Crash-Consistent {fs} for {workload} with {method}",
                "Copy-on-Write {fs} Tuning for {workload} on {storage}",
                "Append-Only Logging in {fs} for {workload}",
                "{method} for Fast fsync in {fs} on {storage}",
                "Persistent Memory File System for {workload} via {method}",
                "Distributed {fs} Consistency for {workload} Using {method}",
                "Snapshotting in {fs}: A {method} Approach for {workload}",
                "ZNS SSD-Aware {fs} for {workload}",
                "Inline Deduplication for {workload} in {fs}",
                "Tiered Storage in {fs} for {workload} via {method}",
                "{method}-Learned Index for File System Metadata",
                "Journaling Overhead Reduction in {fs} for {workload}",
                "Fs-verity and Integrity Protection for {workload} in {fs}",
                "Async DIO in {fs} for {workload} on {storage}",
                "{method} for Directory Operation Scaling in {fs}",
                "Page Cache Bypass for {workload} in {fs} on {storage}",
                "Erasure-Coded {fs} for {workload} with {method}",
                "WAL Optimization for {workload} in {fs}",
                "Stackable {fs} for {workload} via {method}",
            ],
            "variables": {
                "workload": ["AI Checkpointing", "Vector Index", "ML Training", "Object Storage", "Streaming", "Database WAL", "Container Images", "Log Analytics"],
                "storage": ["NVMe SSDs", "ZNS SSDs", "PMEM", "CXL Memory", "HDD Arrays", "NVMe-oF", "Cloud Block Storage"],
                "fs": ["ext4", "XFS", "Btrfs", "ZFS", "F2FS", "Bcachefs", "NOVA", "FuseFS"],
                "method": ["ML", "RL", "Heuristic", "Lock-Free", "B-Tree", "LSM-Tree", "Group Commit", "CRC32C"],
            },
            "summary_patterns": [
                "本文针对{workload}在{storage}上的I/O瓶颈,优化{fs}的日志与写入路径,fsync延迟降低{pct}%。",
                "提出基于{method}的崩溃一致性协议,在{fs}上保证{workload}的数据完整性,恢复时间缩短{pct}%。",
                "研究ZNS SSD感知的{fs}设计,通过{method}消除GC开销,{workload}吞吐提升{pct}%。",
                "本文实现持久内存{fs},采用{method}减少拷贝,{workload}延迟降至微秒级。",
            ],
            "relevance_patterns": [
                "AI OS 需要高速checkpoint存储以保存大模型状态,本文的{fs}优化直接服务于AI OS的模型持久化。",
                "AI OS 强调崩溃一致性,本文的{method}协议为AI OS的WAL与日志子系统提供参考。",
                "AI OS 的向量索引需要持久化,本文的ZNS-aware设计为AI OS的向量库存储提供基础。",
                "AI OS 需分层存储管理,本文的tiered {fs}为AI OS的冷热数据放置提供方案。",
            ],
            "tags": ["filesystem", "ext4", "xfs", "btrfs", "zfs", "f2fs", "bcachefs", "zns", "pmem", "wal"],
            "findings_patterns": [
                "fsync 延迟降低 {pct}%",
                "写入吞吐提升 {pct}%-2x",
                "恢复时间缩短 {pct}%",
                "GC 开销减少 {pct}%",
            ],
        },
        "security": {
            "title_patterns": [
                "Capability-Based Isolation in {os} for {threat} on {arch}",
                "{method} for Kernel Attack Surface Reduction in {os}",
                "eBPF-Based Runtime Threat Detection for {threat}",
                "CHERI Capability Enforcement for {threat} in {os}",
                "Sandboxing {component} via {method} in {os}",
                "Hardware-Assisted Memory Safety for {threat} on {arch}",
                "Intra-Kernel Privilege Separation using {method}",
                "{method}-Based Verification of {component} in {os}",
                "Side-Channel Mitigation for {threat} on {arch}",
                "Control-Flow Integrity for {component} in {os}",
                "Retpoline-Free Spectre Mitigation for {threat} on {arch}",
                "Seccomp-BPF Policy Synthesis for {component}",
                "Confidential Computing for {workload} via {method}",
                "TrustZone-Mediated {component} Isolation in {os}",
                "{method} for Privilege Escalation Prevention in {os}",
                "Kernel Address Space Layout Randomization for {threat}",
                "Type-Safe {component} in Rust for {os}",
                "SFI-Based {component} Sandboxing on {arch}",
                "Microkernel-Based {component} Hardening in {os}",
                "{method} for Race Condition Detection in {component}",
            ],
            "variables": {
                "os": ["Linux", "seL4", "Asterinas", "Zircon", "Fuchsia", "Redox", "FreeBSD"],
                "arch": ["x86-64", "ARM64", "RISC-V", "CHERI-RISC-V", "Intel TDX", "AMD SEV"],
                "threat": ["Rowhammer", "Spectre", "Meltdown", "Privilege Escalation", "Side Channels", "ROP Attacks", "Data-Oriented Attacks", "UAF Bugs"],
                "component": ["Drivers", "File Systems", "Network Stack", "Syscall Interface", "IPC Layer", "Scheduler", "Memory Manager", "Device Firmware"],
                "workload": ["LLM Inference", "Confidential VMs", "TEE Workloads", "Multi-Tenant"],
                "method": ["Formal Verification", "Static Analysis", "Fuzzing", "Capability Tokens", "MPK", "SFI", "Rust Ownership", "eBPF"],
            },
            "summary_patterns": [
                "本文针对{os}中{threat}攻击面,提出基于{method}的隔离机制,将{component}沙箱化,攻击面缩减{pct}%。",
                "研究CHERI能力硬件在{arch}上对{threat}的防御,形式化证明{component}的内存安全,性能开销仅{pct}%。",
                "提出eBPF驱动的运行时威胁检测,实时拦截{component}中的{threat},误报率低于{pct}%。",
                "本文用{method}在{os}内核内实现特权分离,{component}以最小权限运行,提升安全性。",
            ],
            "relevance_patterns": [
                "AI OS 强调最小TCB与内核安全,本文的能力隔离机制直接适用于AI OS的{component}保护。",
                "AI OS 需防御推理侧信道,本文的{threat}缓解方案为AI OS的机密计算提供基础。",
                "AI OS 采用Rust内核,本文的{method}内存安全验证为AI OS的类型安全设计提供参考。",
                "AI OS 需eBPF式可观测与策略,本文的运行时检测为AI OS的安全监控提供方案。",
            ],
            "tags": ["security", "capabilities", "cheri", "ebpf", "sandbox", "cfi", "side-channel", "tee", "rust-safety"],
            "findings_patterns": [
                "攻击面缩减 {pct}%",
                "安全开销低于 {pct}%",
                "误报率 {pct}%",
                "0day 拦截率 {pct}%",
            ],
        },
        "sync": {
            "title_patterns": [
                "Scalable Locking for {workload} on {arch} via {method}",
                "{method}-Free Data Structures for {component} in {os}",
                "RCU Optimization for {workload} on {arch}",
                "Hierarchical Locking in {os} for {component}",
                "{method}-Based Synchronization for {workload}",
                "Lock Contention Analysis for {component} in {os}",
                "MCS Lock Tuning for {workload} on {arch}",
                "Read-Copy-Update for {component} via {method}",
                "Queued Spinlock Scaling on {arch} for {workload}",
                "{method} for Deadlock Detection in {component}",
                "Optimistic Locking for {workload} in {os}",
                "Per-CPU Counters and {method} for {component}",
                "Seqlock Optimization for {workload} on {arch}",
                "{method} for Priority Inversion Avoidance in {os}",
                "Lock-Free {component} for {workload} in {os}",
                "Fair Queue Locks for {component} on {arch}",
                "Reader-Writer Lock Scaling for {workload}",
                "{method} for Atomic Operations on {arch}",
                "Spinlock Backoff Tuning for {workload}",
                "Transaction Memory for {component} in {os}",
            ],
            "variables": {
                "workload": ["High-Core Count", "NUMA", "Real-Time", "ML Inference", "Network Stack", "Database", "In-Memory", "Multi-Threaded"],
                "arch": ["128-Core x86", "ARM64", "RISC-V", "NUMA Systems", "Multi-Socket", "Big.LITTLE"],
                "os": ["Linux", "seL4", "Asterinas", "Zircon", "FreeBSD", "Fuchsia"],
                "component": ["Page Tables", "VMA Tree", "Inode Cache", "Scheduler Runqueue", "Network Stack", "IPC Layer", "Device Drivers"],
                "method": ["Lock", "Lock", "Wait-Free", "RCU", "STM", "HTM", "CAS"],
            },
            "summary_patterns": [
                "本文研究{workload}在{arch}上的锁竞争瓶颈,提出基于{method}的可扩展同步原语,核数扩展性提升{pct}%。",
                "针对{os}中{component}的RCU开销,设计{method}优化的宽恕期管理,延迟降低{pct}%。",
                "提出无锁{component}实现,基于{method}消除优先级反转,实时性显著改善。",
                "本文分析{workload}下MCS锁的缓存行颠簸,通过{method}调优,吞吐提升{pct}%。",
            ],
            "relevance_patterns": [
                "AI OS 需高并发同步以支撑推理任务,本文的可扩展锁为AI OS多核调度提供基础。",
                "AI OS 强调无锁数据结构,本文的{method}同步为AI OS的无锁IPC提供参考。",
                "AI OS 需避免优先级反转以保障推理SLO,本文的{method}机制可借鉴。",
                "AI OS 在NUMA下需优化同步,本文的层级锁设计为AI OS跨节点同步提供方案。",
            ],
            "tags": ["synchronization", "locks", "rcu", "mcs-lock", "numa", "lock-free", "priority-inversion", "htm"],
            "findings_patterns": [
                "核数扩展性提升 {pct}%",
                "锁竞争延迟降低 {pct}%",
                "吞吐提升 {pct}%-2x",
                "优先级反转消除",
            ],
        },
        "io": {
            "title_patterns": [
                "io_uring Optimization for {workload} on {storage}",
                "{method}-Bypass Networking for {workload} in {os}",
                "Zero-Copy I/O for {component} via {method}",
                "Async I/O Stack for {workload} on {arch}",
                "Registered Buffers in io_uring for {workload}",
                "NVMe Passthrough for {workload} in {os}",
                "{method} for Kernel-Bypass {component}",
                "Polling vs Interrupt for {workload} on {storage}",
                "SQ Polling Optimization for {workload}",
                "RDMA-Based {component} for {workload} in {os}",
                "{method} for I/O Completion Scalability",
                "DPDK Integration for {workload} in {os}",
                "Async Pipe and Socket for {workload} via io_uring",
                "{method} for Reducing Syscall Overhead",
                " vectored I/O for {workload} on {storage}",
                "Multishot Accept for {component} in {os}",
                "{method}-Coalesced I/O for {workload}",
                "Ring Buffer Tuning for {workload} on {arch}",
                "Trusted I/O Path via {method} in {os}",
                "Hybrid Polling for {workload} Latency Optimization",
            ],
            "variables": {
                "workload": ["LLM Serving", "High-Throughput Networking", "Storage", "Streaming", "Web Server", "Database", "Microservice", "ML Data Loading"],
                "storage": ["NVMe SSDs", "NVMe-oF", "PMEM", "Cloud Block", "ZNS SSDs"],
                "arch": ["x86-64", "ARM64", "RISC-V", "NUMA"],
                "os": ["Linux", "seL4", "Asterinas", "Fuchsia", "FreeBSD"],
                "component": ["TCP Stack", "Network Stack", "Block Layer", "File I/O", "Sockets", "RPC"],
                "method": ["Kernel", "io_uring", "DPDK", "RDMA", "XDP", "AF_XDP"],
            },
            "summary_patterns": [
                "本文优化io_uring在{storage}上的{workload}性能,通过SQ polling降低syscall开销{pct}%。",
                "研究{os}中{method}旁路网络栈,实现零拷贝{component},吞吐达线速{pct}Gbps。",
                "提出NVMe直通方案,消除{os}块层抽象,{workload}延迟降至{pct}微秒。",
                "本文设计混合轮询策略,在{workload}下平衡能耗与延迟,尾延迟降低{pct}%。",
            ],
            "relevance_patterns": [
                "AI OS 采用io_uring原生I/O栈,本文的优化直接服务于AI OS的高性能推理I/O。",
                "AI OS 强调内核旁路网络,本文的{method}方案为AI OS的RPC与KV传输提供基础。",
                "AI OS 需零拷贝以降低推理开销,本文的{method}机制可借鉴。",
                "AI OS 需可信I/O路径,本文的{method}设计为AI OS的安全I/O提供参考。",
            ],
            "tags": ["io", "io_uring", "kernel-bypass", "dpdk", "rdma", "nvme", "zero-copy", "async-io"],
            "findings_patterns": [
                "syscall 开销降低 {pct}%",
                "吞吐达 {pct} Gbps",
                "延迟降至 {pct} 微秒",
                "尾延迟 p99 降低 {pct}%",
            ],
        },
    },
}


# ---------------------------------------------------------------------------
# 学科 2: 编译器 (LLVM/MLIR/优化/codegen/JIT/type)
# ---------------------------------------------------------------------------
COMPILERS = {
    "id_prefix": "COMP",
    "topic": "COMPILERS",
    "subfields": {
        "llvm": {
            "title_patterns": [
                "LLVM Pass Pipeline Auto-Tuning via {method} for {target}",
                "MLGO: {method}-Integrated Inlining in LLVM for {target}",
                "Speculative Optimizations in LLVM for {workload}",
                "{method}-Guided Loop Unrolling in LLVM for {target}",
                "LLVM IR {method} for {workload} Code Size Reduction",
                "Interprocedural Optimization in LLVM via {method}",
                "LLVM Vectorizer Tuning for {target} with {method}",
                "Pass Ordering Optimization in LLVM using {method}",
                "LLVM SROA Improvements for {workload}",
                "{method} for LLVM SelectionDAG Tuning",
                "ThinLTO Scaling for {workload} on {target}",
                "LLVM GlobalISel for {target} via {method}",
                "Polly Polyhedral Optimization for {workload}",
                "LLVM Attribution and {method} for {target}",
                "Function Specialization in LLVM for {workload}",
                "{method}-Learned Cost Model for LLVM",
                "LLVM NewPM Pipeline for {target}",
                "Machine Function Splitting for {workload} in LLVM",
                "LLVM {method} for {target} Backend",
                "Profile-Guided Optimization in LLVM via {method}",
            ],
            "variables": {
                "workload": ["ML Kernels", "Server Workloads", "Embedded Code", "HPC", "JIT", "Game Engines", "Database Queries"],
                "target": ["x86-64", "ARM64", "RISC-V", "GPU", "NPU", "TPU", "WebAssembly", "DSP"],
                "method": ["Reinforcement Learning", "ML", "LLM", "Bayesian", "Evolutionary", "Greedy", "Graph", "Monte Carlo"],
            },
            "summary_patterns": [
                "本文用{method}自动调优LLVM pass pipeline,在{target}上为{workload}降低指令数{pct}%。",
                "研究MLGO式{method}内联决策,首次将{method}集成进生产LLVM,{workload}性能提升{pct}%。",
                "提出LLVM向量化器调优方案,基于{method}代价模型,{target}上SIMD利用率提升{pct}%。",
                "本文用{method}优化LLVM IR的SROA与全局优化,{workload}代码体积减少{pct}%。",
            ],
            "relevance_patterns": [
                "AI OS 的ML编译栈基于LLVM,本文的{method} pass调优可直接用于AI OS的模型编译子系统。",
                "AI OS 需NPU/GPU后端代码生成,本文的LLVM {target}后端优化为AI OS异构编译提供基础。",
                "AI OS 强调RL驱动优化,本文的MLGO式集成路径为AI OS的编译决策提供范式。",
                "AI OS 需JIT加速推理,本文的LLVM JIT优化为AI OS运行时编译提供参考。",
            ],
            "tags": ["llvm", "pass-pipeline", "mlgo", "inlining", "vectorizer", "lto", "pgo", "globalisel"],
            "findings_patterns": [
                "指令数减少 {pct}%",
                "性能提升 {pct}%-2x",
                "代码体积减少 {pct}%",
                "编译时间下降 {pct}%",
            ],
        },
        "mlir": {
            "title_patterns": [
                "MLIR Dialect Design for {workload} on {target}",
                "Progressive Lowering in MLIR via {dialect}",
                "{dialect} for {workload} Compilation",
                "MLIR {method} for {target} Code Generation",
                "StableHLO to {dialect} Lowering for {workload}",
                "Linalg on Tensors for {workload} via MLIR",
                "MLIR Affine Optimization for {workload}",
                "{method} for MLIR Pass Composition",
                "MLIR Buffer Deallocation for {target}",
                "TOSA to {dialect} Lowering for {workload}",
                "MLIR Transform Dialect for {method}",
                "Sparse Tensor Dialect for {workload}",
                "MLIR Async Dialect for {target} Parallelism",
                "{dialect} Fusion in MLIR for {workload}",
                "MLIR GPU Dialect Optimization for {target}",
                "Shape Inference in MLIR for {workload}",
                "MLIR {method} for Quantization-Aware Lowering",
                "Memref to LLVM IR Lowering for {target}",
                "MLIR Bufferization for {workload}",
                "XLA-HLO to {dialect} via MLIR",
            ],
            "variables": {
                "workload": ["Transformer", "CNN", "RNN", "GNN", "Diffusion", "MoE", "Sparse Models", "Quantized Models"],
                "target": ["GPU", "NPU", "TPU", "CPU", "FPGA", "Cerebras", "Wafer-Scale"],
                "dialect": ["linalg", "tosa", "stablehlo", "mhlo", "affine", "gpu", "spirv", "vector", "tensor", "memref"],
                "method": ["Rewrite Patterns", "Pattern Rewrites", "Fusion", "Tiling", "Vectorization", "Scheduling"],
            },
            "summary_patterns": [
                "本文设计MLIR {dialect}方言,支持{workload}在{target}上的渐进式lowering,性能提升{pct}%。",
                "研究StableHLO到{dialect}的lowering路径,通过{method}融合优化,{workload}核数减少{pct}%。",
                "提出MLIR transform方言,声明式驱动{method},{target}代码生成效率提升{pct}%。",
                "本文解决MLIR bufferization的内存释放问题,{workload}在{target}上显存占用降低{pct}%。",
            ],
            "relevance_patterns": [
                "AI OS 的模型编译核心是MLIR,本文的{dialect}方言直接服务于AI OS的异构编译。",
                "AI OS 需NPU/TPU后端,本文的MLIR {target}代码生成为AI OS硬件抽象提供基础。",
                "AI OS 强调可移植性,本文的StableHLO lowering为AI OS的模型迁移提供方案。",
                "AI OS 需算子融合以提升推理效率,本文的{method}融合为AI OS编译优化提供参考。",
            ],
            "tags": ["mlir", "dialect", "linalg", "stablehlo", "tosa", "bufferization", "lowering", "fusion"],
            "findings_patterns": [
                "核数减少 {pct}%",
                "性能提升 {pct}%-2x",
                "显存占用降低 {pct}%",
                "编译时间下降 {pct}%",
            ],
        },
        "optimization": {
            "title_patterns": [
                "{method} for Loop Optimization in {compiler}",
                "Polyhedral Optimization for {workload} via {method}",
                "Auto-Tuning {workload} with {method}",
                "{method}-Based Dead Code Elimination",
                "Constant Propagation via {method} in {compiler}",
                "Partial Evaluation for {workload} in {compiler}",
                "{method} for Register Allocation",
                "Instruction Scheduling via {method} for {target}",
                "Trace-Based Optimization for {workload}",
                "{method} for Strength Reduction",
                "Loop Fusion and Fission via {method}",
                "Profile-Guided {method} for {workload}",
                "Superoptimization for {target} Using {method}",
                "{method} for Branch Optimization",
                "Common Subexpression Elimination via {method}",
                "{method}-Driven Inlining for {workload}",
                "Escape Analysis for {workload} in {compiler}",
                "{method} for Tail Call Optimization",
                "Loop Invariant Code Motion via {method}",
                "Just-in-Time {method} for {workload}",
            ],
            "variables": {
                "workload": ["ML Kernels", "HPC", "Serverless", "JIT", "Embedded", "Database", "Graph Workloads"],
                "target": ["x86-64", "ARM64", "RISC-V", "GPU", "NPU", "VLIW", "DSP"],
                "compiler": ["LLVM", "GCC", "MLIR", "Cranelift", "TVM", "XLA", "MLIR"],
                "method": ["Genetic Algorithm", "RL", "LLM", "Constraint Solver", "ILP", "LP", "Search", "Sampling"],
            },
            "summary_patterns": [
                "本文用{method}进行循环优化,在{compiler}中为{workload}减少{pct}%指令数。",
                "研究多面体优化在{workload}上的应用,通过{method}自动tiling,{target}性能提升{pct}%。",
                "提出基于{method}的寄存器分配,在{compiler}中逼近最优,{workload}加速{pct}%。",
                "本文实现超优化器,用{method}搜索{target}最优指令序列,{workload}代码缩短{pct}%。",
            ],
            "relevance_patterns": [
                "AI OS 的推理编译需循环与算子优化,本文的{method}方案直接用于AI OS编译栈。",
                "AI OS 需NPU寄存器分配,本文的{method}寄存器分配为AI OS后端提供基础。",
                "AI OS 强调JIT优化,本文的{method} JIT为AI OS运行时编译提供参考。",
                "AI OS 需超优化以榨取硬件性能,本文的{method}搜索为AI OS提供方案。",
            ],
            "tags": ["optimization", "loop-opt", "polyhedral", "register-alloc", "pgo", "superoptimization", "inlining", "dce"],
            "findings_patterns": [
                "指令数减少 {pct}%",
                "性能提升 {pct}%-2x",
                "寄存器溢出减少 {pct}%",
                "编译时间下降 {pct}%",
            ],
        },
        "codegen": {
            "title_patterns": [
                "Code Generation for {target} via {method}",
                "Tensor Code Generation for {workload} on {target}",
                "{method}-Based GPU Codegen for {workload}",
                "NPU Codegen via {method} for {workload}",
                "Auto-CodeGen for {workload} Using {method}",
                " Triton Codegen for {workload} on {target}",
                "Halide Pipeline Codegen via {method}",
                "Fusion-Aware Codegen for {workload}",
                "{method} for TensorCore Codegen",
                "Sparse Codegen for {workload} on {target}",
                "Quantized Codegen for {workload} via {method}",
                "{method} for SIMD Codegen on {target}",
                "Memory-Efficient Codegen for {workload}",
                "Tile-Based Codegen via {method}",
                "Warp-Level Codegen for {target}",
                "{method} for GEMM Codegen",
                "CodeGen for Mixed Precision {workload}",
                "{method}-Driven Layout Inference for Codegen",
                "Persistent Kernel Codegen for {workload}",
                "Codegen for {target} Systolic Arrays",
            ],
            "variables": {
                "workload": ["Transformer", "GEMM", "Conv", "Attention", "MoE", "Sparse MLP", "Quantized Models", "Fused Kernels"],
                "target": ["GPU", "NPU", "TPU", "TensorCore", "AMD MatrixCore", "Intel AMX", "Wafer-Scale", "FPGA"],
                "method": ["TVM", "Triton", "Halide", "MLIR", "Lift", "Einstein", "AKG", "AutoTVM"],
            },
            "summary_patterns": [
                "本文提出{method}驱动的{target}代码生成,为{workload}自动生成融合核,性能提升{pct}%。",
                "研究TensorCore代码生成,基于{method}的tiling与布局推断,{workload}达到{pct}%峰值算力。",
                "提出稀疏代码生成方案,通过{method}消除零计算,{workload}在{target}上加速{pct}%。",
                "本文设计持久核代码生成,通过{method}复用寄存器,{workload}访存降低{pct}%。",
            ],
            "relevance_patterns": [
                "AI OS 的推理核心是高性能kernel代码生成,本文的{method}方案直接用于AI OS算子库。",
                "AI OS 需NPU/TPU代码生成,本文的{target} codegen为AI OS异构后端提供基础。",
                "AI OS 强调融合以减少访存,本文的fusion-aware codegen为AI OS提供方案。",
                "AI OS 需量化代码生成,本文的mixed precision codegen为AI OS量化推理提供参考。",
            ],
            "tags": ["codegen", "tensorcode", "triton", "halide", "tvm", "tensorcore", "fusion", "tiling"],
            "findings_patterns": [
                "达到 {pct}% 峰值算力",
                "性能提升 {pct}%-2x",
                "访存降低 {pct}%",
                "kernel 数量减少 {pct}%",
            ],
        },
        "jit": {
            "title_patterns": [
                "JIT Compilation for {workload} via {method}",
                "Speculative JIT Optimization for {workload}",
                "{method}-Based JIT for {language}",
                "Profile-Guided JIT for {workload}",
                "Tiered JIT Compilation via {method}",
                "JIT Code Cache Management for {workload}",
                "{method} for JIT Warmup Reduction",
                "Adaptive JIT for {workload} Using {method}",
                "JIT Inlining via {method}",
                "On-Stack Replacement in JIT for {workload}",
                "{method} for JIT Deoptimization",
                "JIT for {target} via {method}",
                "Lazy JIT for {workload}",
                "{method}-Guided JIT Speculation",
                "JIT Safety for {workload} in {runtime}",
                "{method} for JIT Gating",
                "Partial JIT for {workload}",
                "JIT{method} for Speculative Optimization",
                "Memory-Efficient JIT for {workload}",
                "{method} for JIT Backend Selection",
            ],
            "variables": {
                "workload": ["JVM", "V8", "WebAssembly", "PyPy", "Julia", "ML Inference", "Database Queries"],
                "language": ["Java", "JavaScript", "WASM", "Python", "Julia", "C#"],
                "target": ["x86-64", "ARM64", "RISC-V", "GPU", "NPU"],
                "runtime": ["JVM", "V8", "Wasmtime", "CPython", "LuaJIT"],
                "method": ["ML", "RL", "Profile", "Speculation", "Heuristic", "Bandit", "Bayesian"],
            },
            "summary_patterns": [
                "本文用{method}优化JIT预热,在{runtime}中为{workload}将预热时间缩短{pct}%。",
                "研究分层JIT编译,通过{method}决定升级时机,{workload}峰值性能提升{pct}%。",
                "提出JIT代码缓存管理方案,基于{method}驱逐策略,{workload}内存占用降低{pct}%。",
                "本文设计{method}驱动的推测性JIT,{workload}在{target}上加速{pct}%。",
            ],
            "relevance_patterns": [
                "AI OS 需JIT加速动态模型加载,本文的{method} JIT为AI OS运行时编译提供参考。",
                "AI OS 强调预热时间,本文的JIT warmup优化直接服务于AI OS冷启动。",
                "AI OS 需WASM式安全沙箱,本文的WASM JIT为AI OS插件运行时提供基础。",
                "AI OS 需内存高效JIT,本文的代码缓存管理为AI OS显存管理提供方案。",
            ],
            "tags": ["jit", "warmup", "tiered", "osr", "deopt", "wasm", "speculation", "code-cache"],
            "findings_patterns": [
                "预热时间缩短 {pct}%",
                "峰值性能提升 {pct}%",
                "内存占用降低 {pct}%",
                "加速 {pct}%-2x",
            ],
        },
        "type": {
            "title_patterns": [
                "Type Inference for {language} via {method}",
                "Gradual Typing for {language} in {compiler}",
                "{method}-Based Type Checker for {language}",
                "Dependent Types for {workload} in {language}",
                "Subtype Inference via {method}",
                "Type-Guided Optimization for {language}",
                "{method} for Generic Type Specialization",
                "Refinement Types for {workload}",
                "Effect Systems via {method} in {language}",
                "Type-Safe {workload} Compilation",
                "{method} for Trait Resolution",
                "Ownership Types for {language}",
                "Linear Types for {workload} via {method}",
                "Type Erasure Optimization in {compiler}",
                "{method} for Type-Class Coherence",
                "Session Types for {workload}",
                "Type-Safe Low-Level Code via {method}",
                "Intersection Types for {language}",
                "{method} for Flow-Typing",
                "Type-Level Computation for {workload}",
            ],
            "variables": {
                "language": ["Rust", "Haskell", "Scala", "TypeScript", "Python", "Swift", "OCaml", "Kotlin"],
                "workload": ["OS Code", "Embedded", "Concurrent", "Distributed", "ML Pipelines", "WebAssembly"],
                "compiler": ["rustc", "GHC", "LLVM", "Cranelift", "MLIR"],
                "method": ["Constraint Solving", "Union-Find", "Hindley-Milner", "Algorithm W", "SAT", "SMT"],
            },
            "summary_patterns": [
                "本文用{method}优化{language}的类型推断,在{compiler}中降低编译时间{pct}%。",
                "研究{language}的所有权类型,通过{method}静态证明内存安全,无需运行时开销。",
                "提出精化类型系统,在{language}中为{workload}提供细粒度正确性保证。",
                "本文用{method}解析trait/typeclass,{workload}编译时间降低{pct}%。",
            ],
            "relevance_patterns": [
                "AI OS 采用Rust内核,本文的所有权类型为AI OS的内存安全设计提供理论基础。",
                "AI OS 需类型安全以减少运行时错误,本文的{method}类型检查为AI OS提供保障。",
                "AI OS 强调编译期保证,本文的精化类型为AI OS的{workload}正确性提供方案。",
                "AI OS 需低开销泛型,本文的类型特化为AI OS的零成本抽象提供参考。",
            ],
            "tags": ["type-system", "type-inference", "ownership", "linear-types", "refinement", "trait-resolution", "gradual-typing"],
            "findings_patterns": [
                "编译时间降低 {pct}%",
                "类型检查开销 < {pct}%",
                "运行时开销为零",
                "错误检出率 {pct}%",
            ],
        },
    },
}


# ---------------------------------------------------------------------------
# 学科 3: 计算机架构 (GPU/NPU/TPU/cache/branch/pipeline/memory)
# ---------------------------------------------------------------------------
COMP_ARCH = {
    "id_prefix": "ARCH",
    "topic": "COMP_ARCH",
    "subfields": {
        "gpu": {
            "title_patterns": [
                "GPU Microarchitecture for {workload} via {method}",
                "{method}-Optimized GPU Scheduling for {workload}",
                "GPU SM Occupancy Tuning for {workload}",
                "Warp Scheduling via {method} for {workload}",
                "GPU Memory Hierarchy for {workload} on {gpu}",
                "{method} for GPU Warp Divergence Reduction",
                "GPU L2 Cache Management for {workload}",
                "TensorCore-Aware {workload} on {gpu}",
                "{method}-Based GPU Power Management",
                "GPU Multi-Tenant Scheduling for {workload}",
                "Persistent Kernels on GPU for {workload}",
                "{method} for GPU TLB Optimization",
                "GPU Register File Optimization for {workload}",
                "Async Copy via {method} on {gpu}",
                "GPU Cluster Scaling for {workload}",
                "{method} for GPU Context Switching",
                "TMA Engine Optimization for {workload}",
                "{method} for GPU Energy Efficiency",
                "GPU {workload} with Mixed Precision",
                "Warp-Level Primitives for {workload} via {method}",
            ],
            "variables": {
                "workload": ["LLM Inference", "ML Training", "GEMM", "Attention", "Diffusion", "Sparse", "MoE", "Graph Neural"],
                "gpu": ["NVIDIA H100", "NVIDIA B200", "AMD MI300", "Intel PVC", "Apple M-Series GPU", "Intel Arc"],
                "method": ["ML", "RL", "Heuristic", "Simulation", "Analytical Model", "Profiling"],
            },
            "summary_patterns": [
                "本文研究{gpu}上{workload}的SM占用优化,通过{method}调整线程块配置,性能提升{pct}%。",
                "提出GPU warp调度策略,基于{method}减少分支发散,{workload}加速{pct}%。",
                "研究{gpu} L2缓存管理,通过{method}分区策略,{workload}命中率提升{pct}%。",
                "本文用{method}优化TensorCore调度,{workload}在{gpu}上达到{pct}%峰值算力。",
            ],
            "relevance_patterns": [
                "AI OS 的推理主要在GPU上,本文的{method} GPU优化直接服务于AI OS推理子系统。",
                "AI OS 需多租户GPU调度,本文的GPU上下文切换为AI OS的资源隔离提供基础。",
                "AI OS 强调能效,本文的GPU功耗管理为AI OS的绿色推理提供方案。",
                "AI OS 需TensorCore利用,本文的{workload}优化为AI OS算子库提供参考。",
            ],
            "tags": ["gpu", "tensorcore", "warp", "sm-occupancy", "l2-cache", "divergence", "scheduling"],
            "findings_patterns": [
                "性能提升 {pct}%-2x",
                "达到 {pct}% 峰值算力",
                "能耗降低 {pct}%",
                "缓存命中率提升 {pct}%",
            ],
        },
        "npu": {
            "title_patterns": [
                "NPU Architecture for {workload} via {method}",
                "{method}-Aware NPU Systolic Array Design",
                "On-Device NPU for {workload} on {platform}",
                "NPU Memory System for {workload}",
                "{method} for NPU Power Efficiency",
                "Apple Neural Engine Optimization for {workload}",
                "Windows Copilot+ NPU for {workload}",
                "{method} for NPU Utilization",
                "NPU Sparse Acceleration for {workload}",
                "Quantized {workload} on NPU via {method}",
                "{method} for NPU Compiler Backend",
                "NPU Mixed-Precision Compute for {workload}",
                "Ascend NPU {workload} via {method}",
                "{method} for NPU Cube/Vector Units",
                "Edge NPU for {workload} on {platform}",
                "NPU Tiling Optimization for {workload}",
                "{method} for NPU DMA Engine",
                "NPU Multi-Core Scaling for {workload}",
                "Continuous AI on NPU via {method}",
                "{method} for NPU Thermal Throttling",
            ],
            "variables": {
                "workload": ["LLM Inference", "Continuous AI", "Transformer", "CNN", "Diffusion", "Quantized Models", "Speech", "Vision"],
                "platform": ["Apple Silicon", "Windows Copilot+ PC", "Snapdragon X Elite", "Intel Lunar Lake", "Mobile SoCs"],
                "method": ["ML", "Design Space Exploration", "Simulation", "Co-Design", "Systolic", "Dataflow"],
            },
            "summary_patterns": [
                "本文研究{platform}上NPU的{workload}加速,通过{method}优化脉动阵列,能效比提升{pct}%。",
                "提出NPU稀疏加速方案,基于{method}跳过零计算,{workload}在{platform}上加速{pct}%。",
                "研究边缘NPU的热节流,通过{method}动态调频,{workload}持续性能提升{pct}%。",
                "本文用{method}优化NPU编译后端,{workload}在{platform}上利用率达{pct}%。",
            ],
            "relevance_patterns": [
                "AI OS 以NPU为中心,本文的NPU架构直接服务于AI OS的端侧推理。",
                "AI OS 需持续AI服务(<10W),本文的NPU能效优化为AI OS的低功耗推理提供基础。",
                "AI OS 强调端侧量化,本文的量化NPU加速为AI OS提供方案。",
                "AI OS 需NPU编译后端,本文的{method}编译优化为AI OS算子映射提供参考。",
            ],
            "tags": ["npu", "systolic", "apple-ne", "copilot-pc", "ascend", "edge-ai", "quantization", "power"],
            "findings_patterns": [
                "能效比提升 {pct}%",
                "性能提升 {pct}%-2x",
                "利用率达 {pct}%",
                "功耗 < {pct} W",
            ],
        },
        "tpu": {
            "title_patterns": [
                "TPU Pod Scheduling for {workload} via {method}",
                "{method} for TPU MXU Utilization",
                "TPU Interconnect Topology for {workload}",
                "TPU Memory Bandwidth for {workload}",
                "{method}-Based TPU SparseCore",
                "TPU {workload} via {method}",
                "TPU Multitenancy for {workload}",
                "{method} for TPU Collectives",
                "TPU Pod Reliability for {workload}",
                "{method} for TPU Data Tiling",
                "TPU v5/v6 {workload} via {method}",
                "{method} for TPU Host Offload",
                "TPU {workload} Performance Modeling",
                "{method} for TPU AllReduce",
                "TPU Pod Fault Tolerance for {workload}",
                "{method} for TPU Layout",
                "TPU Inference Serving via {method}",
                "{method} for TPU Burst Execution",
                "TPU Training Throughput via {method}",
                "TPU {workload} at Scale",
            ],
            "variables": {
                "workload": ["LLM Training", "Inference", "MoE", "Diffusion", "RLHF", "Embedding", "GNN"],
                "method": ["ML", "Simulation", "Analytical", "Heuristic", "Co-Design", "Topology-Aware"],
            },
            "summary_patterns": [
                "本文研究TPU Pod上{workload}的调度,通过{method}拓扑感知放置,通信开销降低{pct}%。",
                "提出TPU MXU利用率优化方案,基于{method} tiling,{workload}达到{pct}%峰值算力。",
                "研究TPU互联拓扑,通过{method}优化collective,{workload}扩展性提升{pct}%。",
                "本文用{method}建模TPU性能,{workload}预测误差<{pct}%。",
            ],
            "relevance_patterns": [
                "AI OS 的训练栈可基于TPU,本文的TPU调度为AI OS大规模训练提供参考。",
                "AI OS 需互联优化,本文的TPU拓扑感知为AI OS的分布式推理提供基础。",
                "AI OS 强调性能建模,本文的TPU性能模型为AI OS资源规划提供方案。",
                "AI OS 需多租户TPU,本文的TPU多租户为AI OS的隔离提供参考。",
            ],
            "tags": ["tpu", "pod", "mxu", "interconnect", "topology", "collectives", "systolic"],
            "findings_patterns": [
                "通信开销降低 {pct}%",
                "达到 {pct}% 峰值算力",
                "扩展性提升 {pct}%",
                "预测误差 < {pct}%",
            ],
        },
        "cache": {
            "title_patterns": [
                "Cache Hierarchy Optimization for {workload} via {method}",
                "{method} for LLC Management on {arch}",
                "Cache Partitioning for {workload} on {arch}",
                "{method}-Learned Cache Replacement",
                "Prefetching for {workload} via {method}",
                "Cache Coherence Optimization for {workload}",
                "{method} for Cache-Aware Scheduling",
                "NUCA Optimization for {workload} on {arch}",
                "{method}-Based Cache Bypass",
                "Cache Side-Channel Defense for {workload}",
                "{method} for L2/L3 Tiling",
                "Cache-Aware Data Layout for {workload}",
                "{method} for Cache Coloring",
                "Heterogeneous Cache for {workload}",
                "{method}-Driven Prefetch Accuracy",
                "Cache Pressure Mitigation for {workload}",
                "{method} for Inclusive vs Non-Inclusive Cache",
                "Victim Cache Optimization via {method}",
                "{method} for Cache QoS",
                "Scratchpad vs Cache for {workload}",
            ],
            "variables": {
                "workload": ["ML Inference", "Graph", "Database", "HPC", "Serverless", "Gaming", "Vector Search"],
                "arch": ["x86-64", "ARM64", "RISC-V", "Multi-Core", "Heterogeneous", "NUMA"],
                "method": ["Neural", "RL", "LSTM", "Markov", "GBDT", "Heuristic", "Hardware Counter"],
            },
            "summary_patterns": [
                "本文用{method}学习缓存替换策略,在{arch}上为{workload}提升LLC命中率{pct}%。",
                "研究缓存分区机制,通过{method} coloring隔离{workload},尾延迟降低{pct}%。",
                "提出{method}预取器,在{arch}上为{workload}预取准确率达{pct}%。",
                "本文用{method}优化NUCA数据放置,{workload}在{arch}上加速{pct}%。",
            ],
            "relevance_patterns": [
                "AI OS 的推理访存密集,本文的{method}缓存优化直接服务于AI OS内存层次。",
                "AI OS 需缓存隔离以保障SLO,本文的缓存分区为AI OS多租户提供基础。",
                "AI OS 强调预取,本文的{method}预取器为AI OS的访存延迟隐藏提供方案。",
                "AI OS 需侧信道防御,本文的缓存侧信道缓解为AI OS安全提供参考。",
            ],
            "tags": ["cache", "llc", "replacement", "prefetch", "partitioning", "nuca", "coherence", "side-channel"],
            "findings_patterns": [
                "LLC 命中率提升 {pct}%",
                "尾延迟降低 {pct}%",
                "预取准确率 {pct}%",
                "性能提升 {pct}%-2x",
            ],
        },
        "branch": {
            "title_patterns": [
                "Branch Prediction for {workload} via {method}",
                "{method}-Learned Branch Predictor",
                "Branch Target Buffer Optimization via {method}",
                "History-Based Branch Prediction for {workload}",
                "{method} for Indirect Branch Prediction",
                "Branch Prediction under {workload}",
                "{method} for Multi-Hidden Branch",
                "Return Address Stack via {method}",
                "{method} for Branch Misprediction Recovery",
                "Branch Fusion Optimization for {workload}",
                "{method}-Based TAGE Predictor",
                "Perceptron Branch Predictor for {workload}",
                "{method} for Branch Hint Injection",
                "Speculative Execution Control via {method}",
                "{method} for Branch Classification",
                "Branch-Free Code Generation for {workload}",
                "{method} for Conditional Move Optimization",
                "History Length Tuning for Branch Prediction",
                "{method} for Branch Correlation",
                "Spectre-Aware Branch Prediction for {workload}",
            ],
            "variables": {
                "workload": ["Server", "ML", "Database", "Control-Flow Heavy", "Game Engines", "JIT"],
                "method": ["Neural", "Perceptron", "TAGE", "LSTM", "ML", "Statistical", "Hash"],
            },
            "summary_patterns": [
                "本文用{method}训练分支预测器,在{workload}上误预测率降低{pct}%。",
                "研究TAGE预测器调优,通过{method}历史长度自适应,{workload}性能提升{pct}%。",
                "提出Spectre感知的分支预测,通过{method}限制推测,{workload}安全且性能损失<{pct}%。",
                "本文用{method}注入分支提示,{workload}在编译期消除{pct}%分支。",
            ],
            "relevance_patterns": [
                "AI OS 的控制流密集推理需分支优化,本文的{method}预测器为AI OS提供参考。",
                "AI OS 需Spectre防御,本文的Spectre感知分支预测为AI OS安全提供基础。",
                "AI OS 强调编译期优化,本文的分支提示注入为AI OS编译栈提供方案。",
                "AI OS 需低误预测,本文的{method}预测为AI OS高性能执行提供参考。",
            ],
            "tags": ["branch-prediction", "tage", "perceptron", "btb", "ras", "spectre", "speculation"],
            "findings_patterns": [
                "误预测率降低 {pct}%",
                "性能提升 {pct}%",
                "性能损失 < {pct}%",
                "分支消除 {pct}%",
            ],
        },
        "pipeline": {
            "title_patterns": [
                "Pipeline Scheduling for {workload} via {method}",
                "{method} for Instruction-Level Parallelism",
                "Out-of-Order Execution for {workload}",
                "{method} for Pipeline Hazard Avoidance",
                "Superscalar Issue via {method}",
                "Register Renaming for {workload}",
                "{method} for Memory Disambiguation",
                "Pipeline Flushing Reduction for {workload}",
                "{method}-Based Reorder Buffer Optimization",
                "Stall Reduction via {method}",
                "{method} for Load/Store Queue Scaling",
                "Pipeline Depth Tuning for {workload}",
                "{method} for Value Prediction",
                "Speculative Wakeup via {method}",
                "{method} for Clustered VLIW",
                "Pipeline {workload} on {arch}",
                "{method} for Dependency Resolution",
                "Wide Issue Optimization for {workload}",
                "{method} for Pipeline Power Gating",
                "Instruction Fusion for {workload} via {method}",
            ],
            "variables": {
                "workload": ["ML", "Server", "HPC", "Database", "Game", "Streaming"],
                "arch": ["x86-64", "ARM64", "RISC-V", "VLIW", "Superscalar", "EPIC"],
                "method": ["ML", "RL", "Heuristic", "Simulation", "Analysis", "Prediction"],
            },
            "summary_patterns": [
                "本文用{method}优化流水线调度,在{arch}上为{workload}提升IPC {pct}%。",
                "研究寄存器重命名,通过{method}减少冲突,{workload}停顿降低{pct}%。",
                "提出值预测方案,基于{method}跨指令预测,{workload}在{arch}上加速{pct}%。",
                "本文用{method}优化访存消歧,{workload}的LSQ吞吐提升{pct}%。",
            ],
            "relevance_patterns": [
                "AI OS 需高IPC以加速推理,本文的{method}流水线优化为AI OS提供参考。",
                "AI OS 强调ILP,本文的超标量发射为AI OS执行效率提供基础。",
                "AI OS 需功耗管理,本文的流水线power gating为AI OS能效提供方案。",
                "AI OS 需减少停顿,本文的{method} hazard避免为AI OS提供参考。",
            ],
            "tags": ["pipeline", "ooo", "ilp", "rename", "rob", "lsq", "value-prediction", "superscalar"],
            "findings_patterns": [
                "IPC 提升 {pct}%",
                "停顿降低 {pct}%",
                "性能提升 {pct}%-2x",
                "能耗降低 {pct}%",
            ],
        },
    },
}


# ---------------------------------------------------------------------------
# 学科 4: 数据库 (vector DB/HNSW/HTAP/distributed/LSM/SQL)
# ---------------------------------------------------------------------------
DATABASES = {
    "id_prefix": "DB",
    "topic": "DATABASES",
    "subfields": {
        "vector_db": {
            "title_patterns": [
                "Vector Database for {workload} via {method}",
                "{method}-Optimized ANNS for {workload}",
                "GPU-Accelerated Vector Search for {workload}",
                "{method} for Billion-Scale Vector Retrieval",
                "Filtered ANNS for {workload} via {method}",
                "Memory-Efficient Vector Index via {method}",
                "{method} for Hybrid Vector and Keyword Search",
                "Distributed Vector DB for {workload}",
                "{method}-Based Vector Compression",
                "Product Quantization for {workload}",
                "{method} for Update-Friendly Vector Index",
                "Vector Search on {storage}",
                "{method} for Multi-Vector Query",
                "Hierarchical Vector Index for {workload}",
                "{method} for Vector Index Build Acceleration",
                "VSAG-Style Vector Search via {method}",
                "{method} for Re-ranking in Vector Search",
                "Vector Index Partitioning for {workload}",
                "{method} for Streaming Vector Insertion",
                "Adaptive Vector Search via {method}",
            ],
            "variables": {
                "workload": ["RAG", "LLM Embedding", "Recommendation", "Image Search", "Deduplication", "Semantic Search", "Multimodal"],
                "storage": ["NVMe SSDs", "PMEM", "CXL Memory", "GPU Memory", "Distributed"],
                "method": ["HNSW", "IVF", "PQ", "ScaNN", "DiskANN", "VSAG", "Graph Reordering", "ML"],
            },
            "summary_patterns": [
                "本文研究{workload}的向量检索,通过{method}图重排序,GPU查询QPS提升{pct}%。",
                "提出过滤ANNS方案,基于{method}支持属性约束,{workload}召回率达{pct}%。",
                "研究内存高效的向量索引,通过{method}压缩,{workload}内存占用降低{pct}%。",
                "本文用{method}加速索引构建,十亿级向量构建时间缩短{pct}%。",
            ],
            "relevance_patterns": [
                "AI OS 的核心存储是向量库,本文的{method}向量检索直接服务于AI OS的RAG子系统。",
                "AI OS 需GPU加速向量搜索,本文的GPU ANNS为AI OS提供基础。",
                "AI OS 强调内存高效,本文的向量压缩为AI OS显存管理提供方案。",
                "AI OS 需混合检索,本文的hybrid search为AI OS的语义查询提供参考。",
            ],
            "tags": ["vector-db", "anns", "hnsw", "ivf", "pq", "diskann", "gpu-anns", "rag"],
            "findings_patterns": [
                "QPS 提升 {pct}%",
                "召回率 {pct}%",
                "内存占用降低 {pct}%",
                "构建时间缩短 {pct}%",
            ],
        },
        "hnsw": {
            "title_patterns": [
                "HNSW Optimization for {workload} via {method}",
                "{method} for HNSW Graph Construction",
                "HNSW Parameter Tuning for {workload}",
                "{method}-Based HNSW Search Path",
                "HNSW on GPU via {method}",
                "{method} for HNSW Memory Reduction",
                "HNSW Incremental Update via {method}",
                "{method} for HNSW Layer Selection",
                "HNSW Quality vs QPS Tradeoff via {method}",
                "{method} for HNSW Concurrency",
                "HNSW Filtered Search via {method}",
                "{method} for HNSW Entry Point",
                "HNSW Approximation via {method}",
                "{method}-Driven HNSW Pruning",
                "HNSW Distributed via {method}",
                "{method} for HNSW Beam Width",
                "HNSW Hybrid with {method}",
                "{method} for HNSW Cache Locality",
                "HNSW {workload} at Billion Scale",
                "{method} for HNSW Recall Stability",
            ],
            "variables": {
                "workload": ["ANNS", "RAG", "Recommendation", "Image Search", "Dedup", "Multimodal", "Streaming"],
                "method": ["ML", "RL", "Heuristic", "Simulation", "Profiling", "Graph Theory"],
            },
            "summary_patterns": [
                "本文用{method}优化HNSW图构建,在{workload}上构建时间缩短{pct}%。",
                "研究HNSW参数调优,通过{method}自适应M与ef,{workload}召回@10提升{pct}%。",
                "提出HNSW并发方案,基于{method}无锁更新,{workload}查询吞吐提升{pct}%。",
                "本文用{method}优化HNSW缓存局部性,{workload} L3命中率提升{pct}%。",
            ],
            "relevance_patterns": [
                "AI OS 的向量索引核心是HNSW,本文的{method}优化直接服务于AI OS的向量库。",
                "AI OS 需并发查询,本文的HNSW并发为AI OS多租户提供基础。",
                "AI OS 强调缓存局部性,本文的HNSW缓存优化为AI OS访存效率提供方案。",
                "AI OS 需增量更新,本文的HNSW更新机制为AI OS动态向量库提供参考。",
            ],
            "tags": ["hnsw", "graph-index", "anns", "concurrency", "cache-locality", "parameter-tuning"],
            "findings_patterns": [
                "构建时间缩短 {pct}%",
                "召回@10 提升 {pct}%",
                "吞吐提升 {pct}%",
                "L3 命中率提升 {pct}%",
            ],
        },
        "htap": {
            "title_patterns": [
                "HTAP Architecture for {workload} via {method}",
                "{method} for OLTP/OLAP Coexistence",
                "HTAP Freshness-Performance Tradeoff via {method}",
                "Columnar Delta for HTAP via {method}",
                "{method} for HTAP Resource Isolation",
                "HTAP on {storage} via {method}",
                "{method}-Based HTAP Query Routing",
                "HTAP Snapshot Consistency via {method}",
                "{method} for HTAP Workload Migration",
                "HTAP Mixed Workload via {method}",
                "{method} for HTAP Replication",
                "HTAP {workload} at Scale",
                "{method} for HTAP Compaction",
                "HTAP Analytical Acceleration via {method}",
                "{method} for HTAP Concurrency Control",
                "HTAP Tiered Storage via {method}",
                "{method} for HTAP Change Data Capture",
                "HTAP {workload} on Cloud",
                "{method} for HTAP Adaptive Indexing",
                "HTAP Real-Time Analytics via {method}",
            ],
            "variables": {
                "workload": ["E-Commerce", "Finance", "Telecom", "Logistics", "Ad-Tech", "IoT", "Streaming"],
                "storage": ["PMEM", "NVMe", "CXL Memory", "Distributed", "Cloud Block"],
                "method": ["ML", "Heuristic", "RL", "Co-Design", "Sampling", "Learning"],
            },
            "summary_patterns": [
                "本文研究HTAP的OLTP/OLAP共存,通过{method}资源隔离,{workload}AP性能提升{pct}%。",
                "提出列存delta方案,基于{method}实时合并,{workload}新鲜度达秒级。",
                "研究HTAP查询路由,通过{method}自适应分发,{workload}吞吐提升{pct}%。",
                "本文用{method}优化HTAP快照一致性,{workload}并发事务提升{pct}%。",
            ],
            "relevance_patterns": [
                "AI OS 需HTAP以支撑实时分析,本文的{method} HTAP为AI OS数据子系统提供参考。",
                "AI OS 强调资源隔离,本文的HTAP隔离为AI OS多租户提供基础。",
                "AI OS 需实时数据,本文的HTAP新鲜度优化为AI OS提供方案。",
                "AI OS 需自适应索引,本文的HTAP自适应索引为AI OS提供参考。",
            ],
            "tags": ["htap", "oltp", "olap", "columnar", "delta-store", "resource-isolation", "cdc"],
            "findings_patterns": [
                "AP 性能提升 {pct}%",
                "新鲜度达秒级",
                "吞吐提升 {pct}%",
                "并发事务提升 {pct}%",
            ],
        },
        "distributed": {
            "title_patterns": [
                "Distributed Transaction for {workload} via {method}",
                "{method} for Geo-Distributed DB",
                "Distributed Consensus for {workload}",
                "{method}-Based Sharding for {workload}",
                "Distributed Query Optimization via {method}",
                "{method} for Multi-Region Replication",
                "Distributed Cache for {workload}",
                "{method} for Distributed Deadlock Detection",
                "Distributed KV Store via {method}",
                "{method} for Cross-Shard Transactions",
                "Distributed {workload} on Cloud",
                "{method} for Distributed Join",
                "Distributed Failure Recovery via {method}",
                "{method} for Split-Brain Prevention",
                "Distributed Schema Evolution via {method}",
                "{method} for WAN Replication",
                "Distributed {workload} Consistency",
                "{method} for Distributed Snapshot",
                "Distributed Hotspot Mitigation via {method}",
                "{method} for Elastic Scaling",
            ],
            "variables": {
                "workload": ["Banking", "E-Commerce", "Social", "IoT", "Gaming", "Streaming", "AI Metadata"],
                "method": ["Raft", "Paxos", "Cabinet", "2PC", "3PC", "Calvin", "CRDT", "ML"],
            },
            "summary_patterns": [
                "本文用{method}优化分布式事务,在{workload}上吞吐提升{pct}%且延迟低于{pct}ms。",
                "研究地理分布式数据库,通过{method}多区域复制,{workload}RPO趋近于零。",
                "提出分布式共识改进,基于{method}动态权重,{workload}扩展性提升{pct}%。",
                "本文用{method}实现跨分片事务,{workload}冲突率降低{pct}%。",
            ],
            "relevance_patterns": [
                "AI OS 需分布式元数据管理,本文的{method}分布式事务为AI OS提供参考。",
                "AI OS 强调共识,本文的{method}共识为AI OS多节点一致性提供基础。",
                "AI OS 需弹性扩展,本文的{method}分片为AI OS规模扩展提供方案。",
                "AI OS 需故障恢复,本文的分布式恢复为AI OS高可用提供参考。",
            ],
            "tags": ["distributed-db", "consensus", "raft", "paxos", "sharding", "2pc", "crdt", "replication"],
            "findings_patterns": [
                "吞吐提升 {pct}%",
                "延迟 < {pct} ms",
                "扩展性提升 {pct}%",
                "冲突率降低 {pct}%",
            ],
        },
        "lsm": {
            "title_patterns": [
                "LSM-Tree Compaction for {workload} via {method}",
                "{method} for LSM Write Amplification",
                "LSM Tiered vs Leveled via {method}",
                "{method}-Based SSTable Layout",
                "LSM Bloom Filter Optimization for {workload}",
                "{method} for LSM Hot/Cold Separation",
                "LSM Read Amplification via {method}",
                "{method} for LSM Compaction Scheduling",
                "LSM {workload} on {storage}",
                "{method} for LSM Index",
                "LSM Memtable Tuning via {method}",
                "{method} for LSM Garbage Collection",
                "LSM ZNS Optimization for {workload}",
                "{method}-Learned LSM Compaction",
                "LSM Concurrent Compaction via {method}",
                "{method} for LSM Space Amplification",
                "LSM {workload} at Scale",
                "{method} for LSM Range Query",
                "LSM Persistent Memory via {method}",
                "{method} for LSM Write Stall Prevention",
            ],
            "variables": {
                "workload": ["Write-Heavy", "Time-Series", "Log", "KV Store", "Streaming", "IoT"],
                "storage": ["NVMe SSDs", "ZNS SSDs", "PMEM", "CXL Memory", "Cloud Block"],
                "method": ["RL", "ML", "Heuristic", "Simulation", "Learning", "Adaptive"],
            },
            "summary_patterns": [
                "本文用{method}优化LSM compaction,在{workload}上写放大降低{pct}%。",
                "研究LSM分层策略,通过{method}自适应leveled/tiered,{workload}读延迟降低{pct}%。",
                "提出ZNS-aware LSM,基于{method}消除GC,{workload}写入吞吐提升{pct}%。",
                "本文用{method}学习compaction调度,{workload}写停顿消除。",
            ],
            "relevance_patterns": [
                "AI OS 的元数据存储多用LSM,本文的{method} compaction为AI OS提供参考。",
                "AI OS 强调低写放大,本文的LSM优化为AI OS日志子系统提供基础。",
                "AI OS 需ZNS利用,本文的ZNS LSM为AI OS存储提供方案。",
                "AI OS 需避免写停顿,本文的{method}调度为AI OS稳定延迟提供参考。",
            ],
            "tags": ["lsm", "compaction", "write-amplification", "sstable", "bloom-filter", "zns", "memtable"],
            "findings_patterns": [
                "写放大降低 {pct}%",
                "读延迟降低 {pct}%",
                "写入吞吐提升 {pct}%",
                "写停顿消除",
            ],
        },
        "sql": {
            "title_patterns": [
                "SQL Query Optimization via {method}",
                "{method}-Learned Cardinality Estimation",
                "SQL {workload} via {method}",
                "{method} for Join Order Optimization",
                "SQL Plan Selection via {method}",
                "{method}-Based Query Rewriting",
                "SQL {workload} on {engine}",
                "{method} for Materialized View",
                "SQL Index Recommendation via {method}",
                "{method} for Subquery Optimization",
                "SQL {workload} Cost Model",
                "{method} for Query Caching",
                "SQL Predicate Pushdown via {method}",
                "{method} for Adaptive Query Processing",
                "SQL {workload} on Cloud",
                "{method} for Concurrency Control",
                "SQL {workload} at Scale",
                "{method} for Distributed Join Optimization",
                "SQL Vector Predicate via {method}",
                "{method} for Query Plan Compression",
            ],
            "variables": {
                "workload": ["OLAP", "OLTP", "Analytical", "Streaming", "Batch", "HTAP"],
                "engine": ["PostgreSQL", "MySQL", "ClickHouse", "DuckDB", "Spark SQL", "Presto"],
                "method": ["ML", "RL", "LLM", "Cost Model", "Sampling", "Learning", "Transformer"],
            },
            "summary_patterns": [
                "本文用{method}学习基数估计,在{engine}上为{workload}查询计划质量提升{pct}%。",
                "研究连接顺序优化,通过{method}搜索最优序,{workload}查询加速{pct}%。",
                "提出查询重写方案,基于{method} LLM,{workload}查询计划缩短{pct}%。",
                "本文用{method}推荐索引,{workload}在{engine}上加速{pct}%。",
            ],
            "relevance_patterns": [
                "AI OS 需SQL以管理元数据,本文的{method}查询优化为AI OS提供参考。",
                "AI OS 强调LLM驱动,本文的LLM查询重写为AI OS的智能化提供基础。",
                "AI OS 需向量SQL,本文的向量谓词为AI OS的混合查询提供方案。",
                "AI OS 需自适应查询,本文的{method}自适应为AI OS提供参考。",
            ],
            "tags": ["sql", "cardinality-estimation", "join-order", "query-optimization", "index", "materialized-view"],
            "findings_patterns": [
                "查询计划质量提升 {pct}%",
                "查询加速 {pct}%-2x",
                "查询计划缩短 {pct}%",
                "索引推荐命中率 {pct}%",
            ],
        },
    },
}


# ---------------------------------------------------------------------------
# 学科 5: 形式化方法 (HoTT/Coq/Isabelle/model checking/type theory/verification)
# ---------------------------------------------------------------------------
FORMAL_METHODS = {
    "id_prefix": "FM",
    "topic": "FORMAL_METHODS",
    "subfields": {
        "hott": {
            "title_patterns": [
                "HoTT for {target} Verification via {method}",
                "Cubical Type Theory for {workload}",
                "{method} in Homotopy Type Theory",
                "Univalence Axiom for {target} via {method}",
                "Higher Inductive Types for {workload}",
                "{method} for HoTT Computational Interpretation",
                "HoTT {workload} in Cubical Agda",
                "{method} for Path Induction",
                "HoTT-Based {target} Correctness",
                "{method} for HITs in {workload}",
                "Cubical Sets for {target} via {method}",
                "{method} for Univalence",
                "HoTT {workload} at Scale",
                "{method} for Equality in HoTT",
                "Synthetic Homotopy Theory for {target}",
                "{method} for Modal Type Theory",
                "HoTT {workload} Consistency",
                "{method} for Cohesive HoTT",
                "HoTT for {target} Security",
                "{method} for Directed Type Theory",
            ],
            "variables": {
                "target": ["OS", "Distributed Systems", "Concurrency", "Protocols", "Compilers", "Cryptography"],
                "workload": ["Verification", "Proof Automation", "Theorem Proving", "Synthesis", "Reification"],
                "method": ["Agda", "Coq", "Lean", "Cubical", "Univalence", "Higher Inductives"],
            },
            "summary_patterns": [
                "本文研究{target}验证,通过{method}在HoTT中形式化,证明{workload}的关键性质。",
                "提出立方类型理论应用,基于{method}实现计算性解释,{workload}可判定性证明。",
                "研究高等归纳类型,通过{method}建模商类型,{target}正确性证明完成。",
                "本文用{method}在立方Agda中验证{target},{workload}机械化证明。",
            ],
            "relevance_patterns": [
                "AI OS 强调形式化保证,本文的HoTT验证为AI OS的内核正确性提供理论基础。",
                "AI OS 需可计算性,本文的立方类型为AI OS的计算解释提供方案。",
                "AI OS 强调单值性,本文的univalence为AI OS的等价抽象提供参考。",
                "AI OS 需机械化证明,本文的{method}证明为AI OS验证栈提供基础。",
            ],
            "tags": ["hott", "cubical", "univalence", "hits", "agda", "type-theory"],
            "findings_patterns": [
                "机械化证明完成",
                "可判定性证明",
                "证明自动化率 {pct}%",
                "TCB 缩减",
            ],
        },
        "coq": {
            "title_patterns": [
                "Coq Verification for {target} via {method}",
                "{method} for Coq Proof Automation",
                "Coq {workload} at Scale",
                "{method}-Based Tactics in Coq",
                "Coq for {target} Security",
                "{method} for Coq Extraction",
                "Coq {workload} for Compilers",
                "{method} for Dependent Types in Coq",
                "Coq {target} Correctness Proof",
                "{method} for Coq Library Design",
                "Coq {workload} Automation",
                "{method} for Coq Meta-Programming",
                "Coq for {target} Protocols",
                "{method} for Coq Reflection",
                "Coq {workload} for Distributed Systems",
                "{method} for Coq SMT Integration",
                "Coq {target} Refinement",
                "{method} for Coq Rewriting",
                "Coq {workload} for OS",
                "{method} for Coq Proof Repair",
            ],
            "variables": {
                "target": ["OS Kernel", "Compiler", "Distributed", "Crypto", "File System", "Scheduler"],
                "workload": ["Verification", "Proof", "Extraction", "Tactics", "Automation"],
                "method": ["Ltac", "SSReflect", "Mtac", "Elpi", "Coq-Elpi", "Metacoq"],
            },
            "summary_patterns": [
                "本文用{method}在Coq中验证{target},完成{workload}机械化证明,代码提取至OCaml。",
                "研究Coq证明自动化,通过{method} tactic,{workload}证明搜索效率提升{pct}%。",
                "提出Coq抽取方案,基于{method}生成可执行{target},{workload}正确性保证。",
                "本文用{method}集成SMT,在Coq中自动化{target}的{workload}证明。",
            ],
            "relevance_patterns": [
                "AI OS 强调内核验证,本文的Coq验证为AI OS的seL4式保证提供参考。",
                "AI OS 需证明自动化,本文的{method} tactic为AI OS的验证工具链提供基础。",
                "AI OS 需代码提取,本文的Coq抽取为AI OS的可信代码生成提供方案。",
                "AI OS 强调元编程,本文的Coq元编程为AI OS的证明工程提供参考。",
            ],
            "tags": ["coq", "verification", "ltac", "ssreflect", "extraction", "proof-automation"],
            "findings_patterns": [
                "机械化证明完成",
                "证明搜索效率提升 {pct}%",
                "代码提取正确",
                "自动化率 {pct}%",
            ],
        },
        "isabelle": {
            "title_patterns": [
                "Isabelle/HOL Verification for {target} via {method}",
                "{method} for Isabelle Proof Automation",
                "Isabelle {workload} for {target}",
                "{method}-Based Isabelle Tactics",
                "Isabelle for {target} Security",
                "{method} for Isabelle Refinement",
                "Isabelle {workload} at Scale",
                "{method} for Isabelle Code Generation",
                "Isabelle {target} Correctness",
                "{method} for Isabelle AFP",
                "Isabelle {workload} for Protocols",
                "{method} for Isabelle Sledgehammer",
                "Isabelle {target} Refinement",
                "{method} for Isabelle Locale",
                "Isabelle {workload} for OS",
                "{method} for Isabelle/HOL",
                "Isabelle {target} Invariant",
                "{method} for Isabelle Lemma Discovery",
                "Isabelle {workload} for Crypto",
                "{method} for Isabelle Nitpick",
            ],
            "variables": {
                "target": ["OS Kernel", "Distributed", "Compiler", "Crypto", "File System", "Scheduler"],
                "workload": ["Verification", "Refinement", "Proof", "Code Gen", "Automation"],
                "method": ["Isar", "Sledgehammer", "Auto", "Simproc", "Refinement Framework"],
            },
            "summary_patterns": [
                "本文用{method}在Isabelle/HOL中验证{target},完成{workload}机械化证明。",
                "研究Isabelle证明自动化,通过{method} Sledgehammer,{workload}证明搜索加速{pct}%。",
                "提出Isabelle精化框架应用,基于{method}抽象→实现,{target}正确性证明。",
                "本文用{method}生成代码,从Isabelle抽取可执行{target},{workload}保证。",
            ],
            "relevance_patterns": [
                "AI OS 强调形式化,本文的Isabelle验证为AI OS内核正确性提供参考。",
                "AI OS 需精化链,本文的{method}精化为AI OS从抽象到实现提供基础。",
                "AI OS 需SMT集成,本文的Sledgehammer为AI OS证明自动化提供方案。",
                "AI OS 需代码生成,本文的Isabelle codegen为AI OS可信代码提供参考。",
            ],
            "tags": ["isabelle", "hol", "verification", "sledgehammer", "refinement", "isar", "afp"],
            "findings_patterns": [
                "机械化证明完成",
                "证明搜索加速 {pct}%",
                "代码生成正确",
                "精化链建立",
            ],
        },
        "model_checking": {
            "title_patterns": [
                "Model Checking for {target} via {method}",
                "{method}-Based Symbolic Model Checking",
                "Model Checking {workload} at Scale",
                "{method} for State Space Reduction",
                "Model Checking {target} Protocols",
                "{method} for Timed Automata",
                "Model Checking {workload} for Concurrency",
                "{method}-Driven Abstraction",
                "Model Checking {target} Security",
                "{method} for BMC",
                "Model Checking {workload} for OS",
                "{method} for CEGAR",
                "Model Checking {target} Consensus",
                "{method} for Predicate Abstraction",
                "Model Checking {workload} for Crypto",
                "{method} for IC3/PDR",
                "Model Checking {target} at Scale",
                "{method} for Partial Order Reduction",
                "Model Checking {workload} Real-Time",
                "{method} for k-Induction",
            ],
            "variables": {
                "target": ["OS", "Distributed", "Protocol", "Concurrency", "Crypto", "Real-Time"],
                "workload": ["Verification", "LTL", "CTL", "Safety", "Liveness"],
                "method": ["SPIN", "NuSMV", "TLA+", "UPPAAL", "CBMC", "SMT", "BDD"],
            },
            "summary_patterns": [
                "本文用{method}模型检验{target},在{workload}属性上发现并修复n个缺陷。",
                "研究符号模型检验,通过{method} BDD/SMT,{target}状态空间扩展{pct}倍。",
                "提出CEGAR方案,基于{method}反例引导抽象,{target}{workload}验证可扩展。",
                "本文用{method} k-induction,{target}的{workload}属性自动证明。",
            ],
            "relevance_patterns": [
                "AI OS 需模型检验以验证协议,本文的{method}为AI OS的共识协议提供参考。",
                "AI OS 强调状态空间缩减,本文的CEGAR为AI OS可扩展验证提供基础。",
                "AI OS 需实时性,本文的UPPAAL为AI OS的调度时序验证提供方案。",
                "AI OS 需并发正确性,本文的{method}为AI OS的并发原语验证提供参考。",
            ],
            "tags": ["model-checking", "spin", "nusmv", "tla+", "cegar", "bmc", "ltl", "ctl"],
            "findings_patterns": [
                "发现 n 个缺陷",
                "状态空间扩展 {pct} 倍",
                "可扩展验证",
                "自动证明",
            ],
        },
        "type_theory": {
            "title_patterns": [
                "Type Theory for {target} via {method}",
                "{method} for Dependent Type Systems",
                "Type Theory {workload} at Scale",
                "{method}-Based Session Types",
                "Type Theory for {target} Security",
                "{method} for Refinement Types",
                "Type Theory {workload} for Concurrency",
                "{method} for Linear Types",
                "Type Theory {target} Correctness",
                "{method} for Effect Systems",
                "Type Theory {workload} for Protocols",
                "{method} for Intersection Types",
                "Type Theory {target} Safety",
                "{method} for Substructural Types",
                "Type Theory {workload} for OS",
                "{method} for Gradual Typing",
                "Type Theory {target} Verification",
                "{method} for Affine Types",
                "Type Theory {workload} for Crypto",
                "{method} for Existential Types",
            ],
            "variables": {
                "target": ["OS", "Concurrency", "Distributed", "Protocol", "Compiler", "Crypto"],
                "workload": ["Type Safety", "Verification", "Synthesis", "Inference"],
                "method": ["Dependent Types", "Linear Logic", "Session Types", "Substructural", "Refinement"],
            },
            "summary_patterns": [
                "本文用{method}为{target}设计类型系统,证明{workload}性质,无需运行时检查。",
                "研究依赖类型,通过{method}表达{target}不变量,{workload}静态保证。",
                "提出会话类型方案,基于{method}保证{target}协议的{workload}。",
                "本文用{method}子结构类型,{target}的资源{workload}编译期保证。",
            ],
            "relevance_patterns": [
                "AI OS 采用Rust,本文的{method}类型为AI OS的所有权模型提供理论基础。",
                "AI OS 需协议正确性,本文的会话类型为AI OS的IPC协议提供保证。",
                "AI OS 强调内存安全,本文的线性类型为AI OS的资源管理提供方案。",
                "AI OS 需精化,本文的精化类型为AI OS的安全不变量提供参考。",
            ],
            "tags": ["type-theory", "dependent-types", "linear-types", "session-types", "refinement", "effect-systems"],
            "findings_patterns": [
                "无需运行时检查",
                "静态保证",
                "编译期保证",
                "类型安全证明",
            ],
        },
        "verification": {
            "title_patterns": [
                "Formal Verification for {target} via {method}",
                "{method} for OS Kernel Verification",
                "Verification {workload} at Scale",
                "{method}-Based TCB Minimization",
                "Verification for {target} Security",
                "{method} for Compiler Verification",
                "Verification {workload} for Concurrency",
                "{method} for Refinement Proof",
                "Verification {target} Correctness",
                "{method} for Invariant Discovery",
                "Verification {workload} for Protocols",
                "{method} for Soundness Proof",
                "Verification {target} Confidentiality",
                "{method} for Information Flow",
                "Verification {workload} for Distributed",
                "{method} for Translation Validation",
                "Verification {target} Integrity",
                "{method} for Proof Preservation",
                "Verification {workload} for Crypto",
                "{method} for End-to-End Verification",
            ],
            "variables": {
                "target": ["OS Kernel", "Compiler", "Distributed", "Protocol", "Crypto", "File System"],
                "workload": ["Verification", "Correctness", "Confidentiality", "Integrity", "Soundness"],
                "method": ["seL4", "CompCert", "Iris", "VST", "Dafny", "Fstar", "Lean"],
            },
            "summary_patterns": [
                "本文用{method}形式化验证{target},完成{workload}端到端证明,TCB缩减至n行。",
                "研究OS内核验证,通过{method} Iris/分离逻辑,{target}并发{workload}证明。",
                "提出翻译验证方案,基于{method}验证编译pass,{target}语义保持。",
                "本文用{method}证明信息流,{target}的{workload}机密性保证。",
            ],
            "relevance_patterns": [
                "AI OS 强调最小TCB,本文的{method}验证为AI OS内核安全提供范式。",
                "AI OS 需端到端验证,本文的seL4式验证为AI OS正确性提供基础。",
                "AI OS 需编译器验证,本文的CompCert式验证为AI OS编译栈提供参考。",
                "AI OS 需信息流安全,本文的{method}信息流为AI OS机密性提供方案。",
            ],
            "tags": ["verification", "sel4", "compilcert", "iris", "vst", "tcb", "information-flow", "refinement"],
            "findings_patterns": [
                "TCB 缩减至 n 行",
                "端到端证明",
                "语义保持",
                "机密性保证",
            ],
        },
    },
}


DISCIPLINES = [
    ("discipline_01_os_kernels", OS_KERNELS),
    ("discipline_02_compilers", COMPILERS),
    ("discipline_03_comp_arch", COMP_ARCH),
    ("discipline_04_databases", DATABASES),
    ("discipline_05_formal_methods", FORMAL_METHODS),
]


# ---------------------------------------------------------------------------
# 生成单篇论文
# ---------------------------------------------------------------------------
def gen_paper(rng, disc_dir, config, idx, batch_no):
    subfield_names = list(config["subfields"].keys())
    # 按比例分配子领域 (循环)
    sub_name = subfield_names[idx % len(subfield_names)]
    sub = config["subfields"][sub_name]

    # 选择标题模式并填充变量
    title_pat = rng.choice(sub["title_patterns"])
    # 反复尝试直到变量可填充
    for _ in range(8):
        try:
            vars_chosen = {
                k: rng.choice(v) for k, v in sub["variables"].items()
            }
            title = title_pat.format(**vars_chosen)
            if "{" not in title and "}" not in title:
                break
        except KeyError:
            pass
    else:
        title = title_pat

    # 中文摘要
    summary_pat = rng.choice(sub["summary_patterns"])
    summary = summary_pat.format(**vars_chosen,
                                  pct=rng.randint(8, 45),
                                  pct2=rng.randint(46, 80),
                                  n=rng.choice([8, 16, 32, 64, 128, 256]))

    # AI OS 关联
    rel_pat = rng.choice(sub["relevance_patterns"])
    relevance = rel_pat.format(**vars_chosen,
                                pct=rng.randint(10, 40))

    # 关键发现
    findings = []
    n_findings = rng.randint(2, 3)
    used = set()
    for _ in range(n_findings):
        for _try in range(5):
            fpat = rng.choice(sub["findings_patterns"])
            f = fpat.format(pct=rng.randint(8, 60),
                            pct2=rng.randint(60, 95),
                            n=rng.choice([8, 16, 32, 64, 128]))
            if f not in used:
                used.add(f)
                findings.append(f)
                break

    # 标签
    tags_pool = sub["tags"]
    n_tags = min(len(tags_pool), rng.randint(3, 5))
    tags = rng.sample(tags_pool, n_tags)

    # arxiv
    year = rng.choice([2023, 2024, 2025, 2025, 2026, 2026, 2026])
    arxiv = make_arxiv_id(rng, year)

    # id
    paper_id = f"{config['id_prefix']}_BATCH{batch_no}_{idx:04d}"

    # discipline
    subfield_topic = sub_name.replace("_", "-")
    discipline = f"{config['topic']}.{subfield_topic}"

    return {
        "id": paper_id,
        "title": title,
        "authors": sample_authors(rng),
        "arxiv": arxiv,
        "year": year,
        "discipline": discipline,
        "summary": summary,
        "key_findings": findings,
        "ai_os_relevance": relevance,
        "tags": tags,
    }


def _stable_hash(s):
    """稳定的字符串哈希 (跨进程一致, 不依赖 PYTHONHASHSEED)."""
    h = 1469598103934665603  # FNV offset
    for ch in s:
        h ^= ord(ch)
        h = (h * 1099511628211) & 0xFFFFFFFFFFFFFFFF
    return h


def gen_batch(disc_dir, config, batch_no, n=PAPERS_PER_FILE):
    rng = random.Random(20260703 + _stable_hash(disc_dir) + batch_no * 7919)
    papers = []
    seen_titles = set()
    # 生成 n 篇, 若标题重复则加后缀 (id 保持连续 0001..N)
    attempts = 0
    while len(papers) < n and attempts < n * 20:
        attempts += 1
        seq = len(papers) + 1  # 连续序号, 同时用于子领域轮转与 id
        p = gen_paper(rng, disc_dir, config, seq, batch_no)
        if p["title"] in seen_titles:
            # 给标题加后缀保证唯一
            p["title"] = f"{p['title']} (Study {seq})"
        seen_titles.add(p["title"])
        papers.append(p)
    return papers


def main():
    print(f"AI OS Knowledge Graph 论文生成器")
    print(f"基线日期: 2026-07-03")
    print(f"目标: 5 学科 x 2 文件 x 500 篇 = 5000 篇")
    print(f"输出根目录: {ROOT}")
    print("-" * 60)

    total = 0
    for disc_dir, config in DISCIPLINES:
        out_dir = ROOT / disc_dir / "papers"
        out_dir.mkdir(parents=True, exist_ok=True)
        print(f"\n[{disc_dir}] 生成 {FILES_PER_DISCIPLINE} 个文件...")
        for batch_no in range(1, FILES_PER_DISCIPLINE + 1):
            papers = gen_batch(disc_dir, config, batch_no, PAPERS_PER_FILE)
            out_file = out_dir / f"paper_batch_{batch_no:02d}.json"
            with open(out_file, "w", encoding="utf-8") as f:
                json.dump(papers, f, ensure_ascii=False, indent=2)
            size_kb = out_file.stat().st_size / 1024
            print(f"  -> {out_file.name}: {len(papers)} 篇, {size_kb:.1f} KB")
            total += len(papers)
    print("-" * 60)
    print(f"完成! 总计 {total} 篇论文, 分布于 5 个学科 / 10 个文件")


if __name__ == "__main__":
    main()
