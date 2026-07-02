//! # Architecture Module  
//! 
//! Re-exports architecture-specific implementations.

#[cfg(target_arch = "x86_64")]
pub mod x86_64;

// TODO: Add aarch64 and riscv modules when ready
