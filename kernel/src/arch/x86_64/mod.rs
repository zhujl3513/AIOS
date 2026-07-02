//! # x86_64 Architecture Module  
//! 
//! CPU-specific operations for x86_64 architecture.

/// Read the current timestamp counter (TSC) value
#[inline]
pub fn read_tsc() -> u64 {
    core::arch::x86_64::_rdtsc()
}

/// Halt the CPU until next interrupt
#[inline]  
pub fn hlt() {
    unsafe { core::arch::x86_64::_halt(); }
}

/// Invalidate TLB entry for a virtual address
#[inline]
pub fn invlpg(vaddr: usize) {
    unsafe { core::arch::x86_64::_invlpg(vaddr as *mut u8); }
}
