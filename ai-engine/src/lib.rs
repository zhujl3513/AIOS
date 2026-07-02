//! # AI OS — Hybrid AI Inference Engine (Layer 3)
//! 
//! Core inference engine that seamlessly switches between cloud APIs and local models.
//! Provides automatic fallback from Cloud API → Local Large → Local Medium → Local Tiny → Rules.

pub mod inference;
pub mod models;  
pub mod embedding;
pub mod asr;
pub mod vision;

// Re-export core types for easy access
pub use inference::{
    HybridAIEngine, AIRequest, AIResponse, AIOptLevel, TaskType, InferenceError,
};
