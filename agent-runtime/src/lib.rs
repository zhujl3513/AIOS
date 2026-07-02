//! # AI OS Agent Runtime (Layer 4)
//! 
//! Multi-agent system with forest-of-agents architecture and hierarchical memory.  
//! This layer transforms high-level user intents into coordinated agent actions.

#![no_std]
extern crate alloc;

pub mod orchestrator;
pub mod agents;
pub mod memory;
pub mod forest;

// Re-export core types for easy access  
pub use orchestrator::{Orchestrator, UserIntent, Priority};
pub use memory::HierarchicalMemory;
pub use forest::AgentForest;
