//! # Storage Hardware Abstraction  
//! 
//! Detects disk type (NVMe/SATA/USB) and reports capacity/speed.

#[derive(Debug, Clone)]
pub struct DiskInfo {
    pub path: String,     // /dev/nvme0n1 or similar  
    pub total_gb: u64,
    pub free_gb: u64,
    pub is_ssd: bool,
}

/// Detect storage devices available to the system
pub fn detect_disks() -> Vec<DiskInfo> {
    vec![DiskInfo {
        path: "/dev/nvme0n1".to_string(),  // Placeholder
        total_gb: 512,
        free_gb: 256,
        is_ssd: true,
    }]
}
