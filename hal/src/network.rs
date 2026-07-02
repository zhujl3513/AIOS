//! # Network Hardware Abstraction  
//! 
//! Detects network interfaces and reports connectivity status.

#[derive(Debug, Clone)]
pub struct NetworkInterface {
    pub name: String,     // eth0, wlan0, etc.
    pub is_connected: bool,
    pub ip_address: Option<String>,
}

/// Detect available network interfaces  
pub fn detect_interfaces() -> Vec<NetworkInterface> {
    vec![NetworkInterface {
        name: "eth0".to_string(),
        is_connected: true,
        ip_address: Some("192.168.1.100".to_string()),
    }]
}
