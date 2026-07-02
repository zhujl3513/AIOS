//! # AI OS UI Layer (Layer 5)
//! 
//! AI-first user interface with multimodal input, intent-driven launcher, and compositor.

pub mod compositor;
pub mod launcher;  
pub mod input;
pub mod shell;

// Re-export core types  
pub use launcher::IntentDrivenLauncher;
