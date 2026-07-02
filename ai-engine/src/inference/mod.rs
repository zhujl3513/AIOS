//! # Inference Module  
//! 
//! Core hybrid AI inference engine with automatic fallback across capability levels.

pub mod hybrid_engine;

// Re-export core types for easy access from parent crate
pub use hybrid_engine::{
    HybridAIEngine, AIRequest, AIResponse, AIOptLevel, TaskType, InferenceError,
};
