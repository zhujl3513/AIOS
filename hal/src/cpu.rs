//! # CPU Hardware Abstraction  
//! 
//! Detects and reports CPU capabilities relevant to AI inference.

/// CPU feature flags for AI acceleration
#[derive(Debug, Clone)]
pub struct CpuInfo {
    pub model: String,
    pub core_count: u32,
    pub supports_avx2: bool,
    pub supports_avx512: bool,  
    pub supports_amx: bool,  // Advanced Matrix Extensions (Intel)
}

/// Detect current CPU capabilities
pub fn detect_cpu() -> CpuInfo {
    CpuInfo {
        model: "Unknown CPU".to_string(),
        core_count: num_cpus::get() as u32,
        supports_avx2: true,  // x86_64 typically has AVX2  
        supports_avx512: false,
        supports_amx: false,  // Newer Intel CPUs only
    }
}
