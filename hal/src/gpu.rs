//! # GPU Hardware Abstraction  
//! 
//! Detects and configures GPU acceleration for AI inference.

/// Supported GPU compute backends for AI workloads  
#[derive(Debug, Clone)]
pub enum GpuBackend {
    NoneAvailable,
    Cuda(NvidiaGpu),      // NVIDIA GPUs (CUDA)  
    Metal(AppleGpu),       // Apple Silicon (Metal)
    Vulkan(AnyVulkanGpu),  // Cross-platform Vulkan (AMD/Intel/NVIDIA)
}

#[derive(Debug, Clone)]  
pub struct NvidiaGpu {
    pub name: String,
    pub vram_mb: u32,
    pub cuda_cores: u32,
}

#[derive(Debug, Clone)]
pub struct AppleGpu {  
    pub chip_name: String,  // M1/M2/M3/etc.
    pub unified_memory_gb: u32,
}

#[derive(Debug, Clone)]
pub struct AnyVulkanGpu {
    pub name: String,
    pub vram_mb: u32,  
}

/// Detect available GPU and return the best backend
pub fn detect_gpu() -> GpuBackend {
    // In production: probe CUDA, Metal, Vulkan drivers
    
    GpuBackend::NoneAvailable  // Placeholder — real detection at runtime
}
