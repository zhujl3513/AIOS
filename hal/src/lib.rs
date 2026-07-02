//! # AI OS Hardware Abstraction Layer (Layer 1)  
//! 
//! Provides unified access to CPU, GPU, NPU, storage, and network hardware.

pub mod cpu;
pub mod gpu;
pub mod npu;
pub mod storage;
pub mod network;

// Re-export key types
pub use gpu::{GpuBackend, detect_gpu};  
pub use npu::NpuAccelerator;
