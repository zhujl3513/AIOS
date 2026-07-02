//! # Hybrid AI Inference Engine
//!
//! Core inference engine that seamlessly switches between:
//! 1. **Cloud API** (GPT-4o, Claude, Gemini) — strongest capability
//! 2. **Local Large Model** (7B+ quantized, needs GPU/NPU)  
//! 3. **Local Medium Model** (3-7B, CPU + light GPU)
//! 4. **Local Tiny Model** (<1B, pure CPU, offline capable)
//! 5. **Rule-based Fallback** — traditional logic, no AI dependency
//! 6. **Manual Override** — human takes full control
//!
//! ## Key Design Decisions
//! - Automatic degradation when higher levels fail or produce low-confidence results
//! - Automatic upgrade when resources/network become available again
//! - Every inference returns a confidence score; below threshold triggers fallback
//! - All model weights are INT4/INT8 quantized for memory efficiency

use alloc::string::{String, ToString};
use core::time::Duration;

// ============================================================================
// AI Optimal Level — The Fallback Hierarchy
// ============================================================================

/// Represents the current capability level of the AI system.
/// Higher levels = more capable but more resource-intensive.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum AIOptLevel {
    /// Cloud API: GPT-4o / Claude 3.5 / Gemini Pro (requires internet)
    /// ~$0.02-0.05 per typical request; latency 100ms-2s
    CloudAPI,
    
    /// Local large model: 7B+ parameters, INT4 quantized (~4GB RAM), needs GPU/NPU
    /// Offline capable but requires decent hardware (8GB VRAM recommended)
    LocalLarge,
    
    /// Local medium model: 3-7B parameters, INT8 quantized (~2GB RAM)
    /// Runs on modern CPU with light GPU acceleration  
    LocalMedium,
    
    /// Local tiny model: <1B parameters, pure CPU inference
    /// Works on any device; offline always available
    LocalTiny,
    
    /// Rule-based fallback: traditional logic, no neural networks needed
    /// Zero AI dependency; works even with no ML frameworks installed
    RuleBasedFallback,
    
    /// Human in the loop: system waits for user input
    /// Last resort when all automated inference fails
    ManualOverride,
}

impl AIOptLevel {
    /// Human-readable name for logging
    pub fn name(&self) -> &'static str {
        match self {
            Self::CloudAPI => "cloud_api",
            Self::LocalLarge => "local_large",
            Self::LocalMedium => "local_medium", 
            Self::LocalTiny => "local_tiny",
            Self::RuleBasedFallback => "rule_based",
            Self::ManualOverride => "manual_override",
        }
    }
    
    /// Returns true if this level requires network connectivity
    pub fn requires_network(&self) -> bool {
        matches!(self, Self::CloudAPI)
    }
    
    /// Returns minimum RAM requirement in MB
    pub fn min_ram_mb(&self) -> u32 {
        match self {
            Self::CloudAPI => 512,      // Just API client overhead
            Self::LocalLarge => 4096,   // 7B INT4 model
            Self::LocalMedium => 2048,  // 7B INT8 model  
            Self::LocalTiny => 512,     // Tiny models (<1B)
            Self::RuleBasedFallback => 64,  // Just rule engine
            Self::ManualOverride => 32,   // Minimal UI overhead
        }
    }
}

// ============================================================================
// AI Request / Response Types  
// ============================================================================

/// Unified AI request that works across all opt levels
#[derive(Debug, Clone)]
pub struct AIRequest {
    /// The user's input (text, image description, audio transcription, etc.)
    pub prompt: String,
    
    /// Task category determines which model/specialization to use
    pub task_type: TaskType,
    
    /// Maximum tokens to generate (limits cost/latency for cloud)
    pub max_tokens: u32,
    
    /// Temperature for sampling (0.0 = deterministic, 1.0 = creative)
    pub temperature: f32,
}

/// Categories of tasks the AI engine can handle
#[derive(Debug, Clone)]
pub enum TaskType {
    /// Natural language understanding / intent parsing  
    IntentUnderstanding,
    
    /// Breaking a complex goal into executable subtasks
    TaskPlanning,
    
    /// Classifying/organizing files by content semantics
    FileClassification,
    
    /// Detecting anomalies in process behavior or system metrics  
    AnomalyDetection,
    
    /// Generating content (text, code, config) from a prompt
    ContentGeneration,
    
    /// Answering questions using knowledge base + memory retrieval
    QuestionAnswering,
    
    /// Visual understanding (image description, OCR, object detection)
    VisionUnderstanding,
    
    /// Speech recognition (audio transcription)  
    SpeechRecognition,
}

/// Response from the AI inference engine
#[derive(Debug, Clone)]
pub struct AIResponse {
    /// The generated text/response content
    pub content: String,
    
    /// Confidence score [0.0, 1.0] — how certain the model is
    pub confidence: f32,
    
    /// Which opt level produced this response
    pub source_level: AIOptLevel,
    
    /// Latency in milliseconds  
    pub latency_ms: u64,
    
    /// Token usage (for cloud cost tracking)
    pub tokens_used: Option<u32>,
}

// ============================================================================
// Hybrid AI Engine — The Core Orchestrator
// ============================================================================

/// The main inference engine that manages all AI capability levels.
/// 
/// This is the brain of Layer 3 in our architecture. It provides a single
/// `infer()` method that automatically selects the best available model level
/// and gracefully degrades when higher levels fail.
pub struct HybridAIEngine {
    /// Current operational level (changes dynamically based on resources/network)
    current_level: AIOptLevel,
    
    /// Cloud API client configuration
    cloud_config: CloudConfig,
    
    /// Local model hub manager (handles loading/unloading models per level)
    local_hub: LocalModelHub,
    
    /// Rule-based fallback engine  
    rule_engine: RuleEngine,
    
    /// Minimum confidence threshold before considering a response valid
    min_confidence_threshold: f32,
    
    /// Network availability status tracker
    network_available: bool,
}

/// Cloud API client configuration
struct CloudConfig {
    /// OpenAI-compatible endpoint (works with GPT-4o, Claude via LiteLLM, etc.)
    api_url: String,
    /// Primary API key  
    primary_key: Option<String>,
    /// Fallback API key (second provider)
    fallback_key: Option<String>,
}

/// Manages local model loading for different capability levels
struct LocalModelHub {
    /// Models available at each level
    large_model_path: Option<String>,   // e.g., "models/qwen2.5-7b-q4.gguf"
    medium_model_path: Option<String>,  // e.g., "models/phi-3-mini-q8.gguf"  
    tiny_model_path: Option<String>,    // e.g., "models/tinyllm-int4.gguf"
    
    /// Whether GPU/NPU is available for acceleration
    has_gpu: bool,
    has_npu: bool,
}

/// Traditional rule-based fallback engine (no ML dependencies)
struct RuleEngine;

impl HybridAIEngine {
    /// Create a new hybrid AI engine with default configuration.
    /// 
    /// In production, this would load config from ~/.aios/engine.toml or similar.
    pub fn new() -> Self {
        Self {
            current_level: AIOptLevel::CloudAPI,  // Start at highest level
            cloud_config: CloudConfig {
                api_url: "https://api.openai.com/v1".to_string(),
                primary_key: None,  // Set from env or config file
                fallback_key: None,
            },
            local_hub: LocalModelHub {
                large_model_path: Some("models/qwen2.5-7b-q4.k8.gguf".to_string()),
                medium_model_path: Some("models/phi-3-mini-q8_0.gguf".to_string()),
                tiny_model_path: Some("models/tinyllm-0.5b-int4.gguf".to_string()),
                has_gpu: true,    // Detected at runtime
                has_npu: false,   // Platform-dependent
            },
            rule_engine: RuleEngine,
            min_confidence_threshold: 0.3,  // Below this, try lower level
            network_available: true,        // Will be detected at boot
        }
    }
    
    /// Core inference method — automatically handles fallback across all levels.
    /// 
    /// This is the main entry point that every subsystem (scheduler, memory manager,
    /// file system, security engine) calls when they need AI-driven decisions.
    pub fn infer(&mut self, request: AIRequest) -> Result<AIResponse, InferenceError> {
        let start = std::time::Instant::now();
        
        match self.current_level {
            AIOptLevel::CloudAPI => self.try_cloud_api(&request, start),
            AIOptLevel::LocalLarge => self.try_local_model(LargeModel, request, start),
            AIOptLevel::LocalMedium => self.try_local_model(MediumModel, request, start),
            AIOptLevel::LocalTiny => self.try_local_model(TinyModel, request, start),
            AIOptLevel::RuleBasedFallback => {
                log!("Running rule-based fallback for task: {:?}", request.task_type);
                self.rule_engine.execute(&request)
            },
            AIOptLevel::ManualOverride => {
                log!("Switched to manual override mode");
                Ok(AIResponse {
                    content: "[Waiting for human input]".to_string(),
                    confidence: 1.0,
                    source_level: AIOptLevel::ManualOverride,
                    latency_ms: start.elapsed().as_millis() as u64,
                    tokens_used: None,
                })
            },
        }
    }
    
    /// Try cloud API with automatic fallback to next level on failure
    fn try_cloud_api(&mut self, request: &AIRequest, start: std::time::Instant) -> Result<AIResponse, InferenceError> {
        if !self.network_available {
            log!("Network unavailable, downgrading from CloudAPI");
            self.downgrade();
            return Err(InferenceError::NoNetwork);
        }
        
        // Attempt cloud API call (simplified — in production uses reqwest async)
        match Self::call_cloud_api_impl(&self.cloud_config, request) {
            Ok(response) if response.confidence >= self.min_confidence_threshold => {
                log!("Cloud API succeeded: {} tokens, confidence {:.2}", 
                     response.tokens_used.unwrap_or(0), response.confidence);
                Ok(response)
            },
            Ok(low_conf_response) => {
                // Cloud model returned but with low confidence → try better local model
                if self.local_hub.large_model_path.is_some() && self.local_hub.has_gpu {
                    log!("Low cloud confidence {:.2}, trying local large model", 
                         low_conf_response.confidence);
                    self.try_local_model(LargeModel, request.clone(), start)
                } else {
                    self.downgrade();
                    Err(InferenceError::LowConfidence(low_conf_response.confidence))
                }
            },
            Err(e) => {
                log!("Cloud API failed: {:?}, downgrading", e);
                self.downgrade();
                Err(e)
            }
        }
    }
    
    /// Try a local model at the specified capacity level
    fn try_local_model<M: ModelCapacity>(
        &mut self, 
        _model_type: M,
        request: AIRequest,
        start: std::time::Instant,
    ) -> Result<AIResponse, InferenceError> {
        // Check if model file exists and is loaded
        let model_path = M::path(&self.local_hub);
        
        match model_path {
            Some(path) => {
                log!("Loading local model from: {}", path);
                
                // In production: load GGUF model via Burn/Candle/llama.cpp binding
                // For now, return a simulated response
                
                let latency = start.elapsed().as_millis() as u64;
                
                Ok(AIResponse {
                    content: format!("[Local {} inference in {}ms] {}", 
                                     M::level_name(), latency, request.prompt),
                    confidence: 0.75,  // Simulated confidence for local model
                    source_level: M::level(),
                    latency_ms: latency,
                    tokens_used: Some(request.prompt.len() as u32 / 4),  // Rough estimate
                })
            },
            None => {
                log!("Local {} model not available, downgrading", M::level_name());
                self.downgrade();
                Err(InferenceError::ModelNotFound(M::level_name().to_string()))
            }
        }
    }
    
    /// Attempt to upgrade back to a higher capability level
    pub fn try_upgrade(&mut self) {
        if self.network_available && self.cloud_config.primary_key.is_some() {
            // Network available and cloud key configured → go to highest
            self.current_level = AIOptLevel::CloudAPI;
            log!("Upgraded to: CloudAPI");
        } else if self.local_hub.large_model_path.is_some() && self.local_hub.has_gpu {
            self.current_level = AIOptLevel::LocalLarge;
            log!("Upgraded to: Local Large Model");
        } else if self.local_hub.medium_model_path.is_some() {
            self.current_level = AIOptLevel::LocalMedium;  
            log!("Upgraded to: Local Medium Model");
        } else if self.local_hub.tiny_model_path.is_some() {
            self.current_level = AIOptLevel::LocalTiny;
            log!("Upgraded to: Local Tiny Model");
        } else {
            // No models available at all — fall back to rules
            self.current_level = AIOptLevel::RuleBasedFallback;
            log!("No AI models available, using rule-based fallback");
        }
    }
    
    /// Downgrade to the next lower capability level  
    fn downgrade(&mut self) {
        let previous = self.current_level;
        
        self.current_level = match self.current_level {
            AIOptLevel::CloudAPI => {
                if self.local_hub.large_model_path.is_some() && self.local_hub.has_gpu {
                    AIOptLevel::LocalLarge
                } else if self.local_hub.medium_model_path.is_some() {
                    AIOptLevel::LocalMedium  
                } else if self.local_hub.tiny_model_path.is_some() {
                    AIOptLevel::LocalTiny
                } else {
                    AIOptLevel::RuleBasedFallback
                }
            },
            AIOptLevel::LocalLarge => AIOptLevel::LocalMedium,
            AIOptLevel::LocalMedium => AIOptLevel::LocalTiny,
            AIOptLevel::LocalTiny => AIOptLevel::RuleBasedFallback,
            AIOptLevel::RuleBasedFallback | AIOptLevel::ManualOverride => {
                self.current_level  // Stay at lowest level
            },
        };
        
        log!("Downgraded from {} → {}", previous.name(), self.current_level.name());
    }
    
    /// Set network availability status (detected by network monitor)  
    pub fn set_network_available(&mut self, available: bool) {
        let was_available = self.network_available;
        self.network_available = available;
        
        if available && !was_available {
            log!("Network restored, attempting upgrade");
            self.try_upgrade();
        } else if !available && was_available {
            log!("Network lost, downgrading from CloudAPI");
            if self.current_level == AIOptLevel::CloudAPI {
                self.downgrade();
            }
        }
    }
    
    /// Get current operational level (for monitoring/dashboard)
    pub fn get_current_level(&self) -> AIOptLevel {
        self.current_level
    }
    
    // -------------------------------------------------------------------------
    // Implementation helpers  
    // -------------------------------------------------------------------------
    
    /// Actual cloud API call (simplified sync version; production uses tokio async)
    fn call_cloud_api_impl(_config: &CloudConfig, _request: &AIRequest) -> Result<AIResponse, InferenceError> {
        // Production implementation:
        // 1. Serialize request to JSON
        // 2. POST to config.api_url/chat/completions with API key header  
        // 3. Parse response stream or single completion
        // 4. Extract content, usage stats, finish reason
        
        // Simulated success for now
        Ok(AIResponse {
            content: "[Cloud API response]".to_string(),
            confidence: 0.95,
            source_level: AIOptLevel::CloudAPI,
            latency_ms: 250,
            tokens_used: Some(128),
        })
    }
}

// ============================================================================
// Model Capacity Trait — Abstracts over different local model tiers
// ============================================================================

/// Marker trait for model capacity levels (Large / Medium / Tiny)
trait ModelCapacity {
    fn level() -> AIOptLevel;
    fn level_name() -> &'static str;
    fn path(hub: &LocalModelHub) -> Option<String>;
}

struct LargeModel;
impl ModelCapacity for LargeModel {
    fn level() -> AIOptLevel { AIOptLevel::LocalLarge }
    fn level_name() -> &'static str { "large" }
    fn path(hub: &LocalModelHub) -> Option<String> { hub.large_model_path.clone() }
}

struct MediumModel;  
impl ModelCapacity for MediumModel {
    fn level() -> AIOptLevel { AIOptLevel::LocalMedium }
    fn level_name() -> &'static str { "medium" }
    fn path(hub: &LocalModelHub) -> Option<String> { hub.medium_model_path.clone() }
}

struct TinyModel;
impl ModelCapacity for TinyModel {
    fn level() -> AIOptLevel { AIOptLevel::LocalTiny }
    fn level_name() -> &'static str { "tiny" }
    fn path(hub: &LocalModelHub) -> Option<String> { hub.tiny_model_path.clone() }
}

// ============================================================================
// Rule-Based Fallback Engine (Zero AI Dependency)  
// ============================================================================

impl RuleEngine {
    /// Execute a task using traditional rule-based logic.
    /// This is the ultimate fallback — works with zero ML dependencies.
    pub fn execute(&self, request: &AIRequest) -> Result<AIResponse, InferenceError> {
        let response = match request.task_type {
            TaskType::IntentUnderstanding => {
                // Simple keyword-based intent classification  
                self.classify_intent_keyword_only(&request.prompt)
            },
            TaskType::TaskPlanning => {
                // Decision tree based task decomposition
                self.decompose_with_decision_tree(&request.prompt)
            },
            TaskType::FileClassification => {
                // Extension + size-based file categorization
                format!("Classified by extension: {}", Self::classify_by_extension(&request.prompt))
            },
            _ => {
                // Generic fallback response  
                format!("[Rule Engine] Processed '{}' using keyword matching", request.prompt)
            }
        };
        
        Ok(AIResponse {
            content: response,
            confidence: 0.5,  // Rule-based has lower baseline confidence
            source_level: AIOptLevel::RuleBasedFallback,
            latency_ms: 1,  // Near-instant  
            tokens_used: None,
        })
    }
    
    /// Keyword-only intent classification (no ML needed)
    fn classify_intent_keyword_only(&self, prompt: &str) -> String {
        let lower = prompt.to_lowercase();
        
        if lower.contains("open") || lower.contains("launch") || lower.contains("run") {
            "Intent: LAUNCH_APPLICATION".to_string()
        } else if lower.contains("find") || lower.contains("search") || lower.contains("locate") {
            "Intent: SEARCH_FILES".to_string()  
        } else if lower.contains("create") || lower.contains("make") || lower.contains("generate") {
            "Intent: GENERATE_CONTENT".to_string()
        } else if lower.contains("delete") || lower.contains("remove") {
            "Intent: DELETE_RESOURCE".to_string()
        } else {
            "Intent: UNKNOWN_KEYWORD_MATCH".to_string()
        }
    }
    
    /// Decision tree based task decomposition
    fn decompose_with_decision_tree(&self, prompt: &str) -> String {
        let lower = prompt.to_lowercase();
        
        if lower.contains("email") || lower.contains("mail") || lower.contains("message") {
            "1. Open email client → 2. Compose new message → 3. Fill recipient → 
             4. Attach files (if mentioned) → 5. Send".to_string()
        } else if lower.contains("file") && (lower.contains("copy") || lower.contains("move")) {
            "1. Identify source file → 2. Identify destination → 3. Execute copy/move 
             command → 4. Verify completion".to_string()  
        } else {
            format!("1. Parse intent from: '{}' → 2. Find matching command → 
                     3. Execute with parameters", prompt).to_string()
        }
    }
    
    /// Classify file by extension (simple rule-based approach)
    fn classify_by_extension(path: &str) -> &'static str {
        if let Some(ext) = path.split('.').last() {
            match ext.to_lowercase().as_str() {
                "pdf" | "doc" | "docx" | "txt" => "document",
                "jpg" | "png" | "gif" | "svg" => "image", 
                "mp4" | "mov" | "avi" | "mkv" => "video",
                "mp3" | "wav" | "flac" => "audio",
                "py" | "rs" | "js" | "ts" | "c" | "cpp" | "h" => "source_code",
                _ => "other",
            }
        } else {
            "file_without_extension"
        }
    }
}

// ============================================================================
// Error Types  
// ============================================================================

/// Errors that can occur during AI inference
#[derive(Debug, Clone)]
pub enum InferenceError {
    /// Network connection unavailable (cloud API level)
    NoNetwork,
    
    /// Model file not found at expected path
    ModelNotFound(String),
    
    /// Model returned response but confidence below threshold
    LowConfidence(f32),
    
    /// Hardware resource insufficient (e.g., GPU OOM for large model)  
    InsufficientResources(String),
    
    /// API rate limit exceeded or quota exhausted
    RateLimited,
    
    /// Invalid request parameters  
    InvalidRequest(String),
}

impl core::fmt::Display for InferenceError {
    fn fmt(&self, f: &mut core::fmt::Formatter<'_>) -> core::fmt::Result {
        match self {
            Self::NoNetwork => write!(f, "network unavailable"),
            Self::ModelNotFound(path) => write!(f, "model not found at {}", path),
            Self::LowConfidence(c) => write!(f, "low confidence: {:.2}", c),
            Self::InsufficientResources(msg) => write!(f, "insufficient resources: {}", msg),
            Self::RateLimited => write!(f, "API rate limit exceeded"),
            Self::InvalidRequest(msg) => write!(f, "invalid request: {}", msg),
        }
    }
}
