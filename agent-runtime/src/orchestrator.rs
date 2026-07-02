//! # Agent Orchestrator — System-Level Task Coordinator
//!
//! The orchestrator is the "brain" of Layer 4. It receives high-level user intents,
//! decomposes them into subtasks, assigns each to specialized agents, and coordinates
//! their execution with consensus-based decision making.
//!
//! ## Architecture Inspiration  
//! - Microsoft Build 2026 Windows Orchestrator: system-level agent coordination
//! - Helios Engine Forest-of-Agents: multi-agent communication patterns
//! - IBM Autonomic Computing: self-managing systems via coordinated agents

use alloc::vec::Vec;
use alloc::string::{String, ToString};

// ============================================================================
// Core Types
// ============================================================================

/// A high-level user intent that needs to be decomposed and executed
#[derive(Debug, Clone)]
pub struct UserIntent {
    /// Raw user input (natural language)  
    pub raw_input: String,
    
    /// Parsed intent category (filled by NLU processing)
    pub intent_category: Option<IntentCategory>,
    
    /// Extracted entities/parameters
    pub entities: Vec<Entity>,
}

/// High-level intent categories recognized by the system
#[derive(Debug, Clone)]  
pub enum IntentCategory {
    LaunchApplication(String),      // "open VS Code"
    SearchFiles(String),            // "find all PDFs about AI"
    GenerateContent(ContentRequest), // "write a Python script for..."
    SystemOperation(SystemOp),       // "restart the network service"
    CrossAppWorkflow(Vec<Subtask>),  // Multi-application workflows
}

/// Extracted entity (person, file, date, app name, etc.)  
#[derive(Debug, Clone)]
pub struct Entity {
    pub name: String,           // e.g., "VS Code", "/home/user/project"
    pub entity_type: EntityType,
    pub confidence: f32,        // NLU extraction confidence [0.0, 1.0]
}

#[derive(Debug, Clone)]
pub enum EntityType {
    Application,
    FilePath,
    Person,  
    Date,
    Number,
    Other(String),
}

/// A content generation request (text, code, image prompt, etc.)
#[derive(Debug, Clone)]
pub struct ContentRequest {
    pub content_type: String,       // "python script", "markdown report", etc.
    pub topic: String,              
    pub additional_context: Option<String>,
}

/// A system operation (restart service, change settings, etc.)  
#[derive(Debug, Clone)]
pub enum SystemOp {
    RestartService(String),         // "restart networking"
    ChangeSetting { key: String, value: String },
    RunCommand(String),             // Direct command execution
}

/// A subtask that can be assigned to a single agent
#[derive(Debug, Clone)]  
pub struct Subtask {
    pub description: String,
    pub priority: Priority,
    pub required_agent_type: AgentType,
    pub dependencies: Vec<usize>,   // Indices of prerequisite subtasks in the plan
}

/// Agent type that can handle a specific kind of work
#[derive(Debug, Clone)]  
pub enum AgentType {
    SystemAgent,      // Manages processes, memory, disk, network
    UserAgent,        // Handles user preferences, personalization, memory  
    AppAgent(String), // Specific application integration (e.g., "browser", "terminal")
    PluginAgent(String), // Third-party plugin handler
}

/// Task priority levels  
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Priority {
    Critical,   // System-critical (security patch, crash recovery)
    High,       // User-visible immediate need
    Normal,     // Standard background task
    Low,        // Can be delayed or batched
}

// ============================================================================
// Orchestrator Implementation
// ============================================================================

/// The system orchestrator — receives intents, creates execution plans, manages agent lifecycle.
/// 
/// This is the central coordinator that makes AI OS truly "agentic": instead of 
/// applications being isolated silos, tasks flow through a pipeline of specialized agents
/// that collaborate to complete user goals.
pub struct Orchestrator {
    /// Registry of available agents (system-level services)  
    agent_registry: Vec<AgentInfo>,
    
    /// Current execution plan (if an intent is being processed)
    current_plan: Option<ExecutionPlan>,
}

/// Metadata about a registered agent
struct AgentInfo {
    pub agent_id: String,
    pub agent_type: AgentType,
    pub capabilities: Vec<String>,  // What this agent can do  
    pub status: AgentStatus,
}

#[derive(Debug, Clone, PartialEq, Eq)]
enum AgentStatus {
    Idle,
    Busy(Vec<Subtask>),           // Currently working on these subtasks
    Offline,                      // Temporarily unavailable  
}

/// A complete execution plan for a user intent
struct ExecutionPlan {
    pub intent: UserIntent,
    pub subtasks: Vec<Subtask>,
    pub status: PlanStatus,
}

#[derive(Debug, Clone, PartialEq, Eq)]
enum PlanStatus {
    Created,          // Plan generated but not started  
    Running,          // Subtasks actively executing
    Paused,           // Waiting for user input or external event
    Completed,        // All subtasks done successfully
    Failed(String),   // Failed with reason
}

impl Orchestrator {
    /// Create a new orchestrator with default system agents registered
    pub fn new() -> Self {
        let mut orchestrator = Self {
            agent_registry: Vec::new(),
            current_plan: None,
        };
        
        // Register core system agents at startup  
        orchestrator.register_agent(AgentInfo {
            agent_id: "sys-scheduler".to_string(),
            agent_type: AgentType::SystemAgent,
            capabilities: vec!["process_management".into(), "cpu_scheduling".into()],
            status: AgentStatus::Idle,
        });
        
        orchestrator.register_agent(AgentInfo {
            agent_id: "sys-memory".to_string(),  
            agent_type: AgentType::SystemAgent,
            capabilities: vec!["memory_management".into(), "page_fault_handling".into()],
            status: AgentStatus::Idle,
        });
        
        orchestrator.register_agent(AgentInfo {
            agent_id: "sys-security".to_string(),
            agent_type: AgentType::SystemAgent,  
            capabilities: vec!["access_control".into(), "anomaly_detection".into()],
            status: AgentStatus::Idle,
        });
        
        orchestrator.register_agent(AgentInfo {
            agent_id: "user-preferences".to_string(),
            agent_type: AgentType::UserAgent,
            capabilities: vec!["preference_learning".into(), "personalization".into()],  
            status: AgentStatus::Idle,
        });
        
        log!("Orchestrator initialized with {} agents", orchestrator.agent_registry.len());
        orchestrator
    }
    
    /// Accept a user intent and create an execution plan  
    pub fn accept_intent(&mut self, raw_input: String) -> Result<ExecutionPlan, OrchestratorError> {
        // Step 1: Parse the intent (NLU processing by AI engine)
        let intent = Self::parse_intent(&raw_input)?;
        
        // Step 2: Decompose into subtasks  
        let subtasks = self.decompose_into_subtasks(&intent);
        
        // Step 3: Create execution plan with dependency ordering
        let plan = ExecutionPlan {
            intent,
            subtasks,
            status: PlanStatus::Created,
        };
        
        log!("Created execution plan for intent: '{}' ({} subtasks)", 
             raw_input, plan.subtasks.len());
            
        self.current_plan = Some(plan.clone());
        Ok(plan)
    }
    
    /// Parse a natural language input into a structured UserIntent  
    fn parse_intent(raw_input: &str) -> Result<UserIntent, OrchestratorError> {
        let lower = raw_input.to_lowercase();
        
        // Determine intent category based on keywords (rule-based prototype;
        // production would use the AI engine's NLU model)
        let intent_category = if lower.contains("open") || lower.contains("launch") {
            let app_name = Self::extract_app_name(raw_input);
            IntentCategory::LaunchApplication(app_name)
        } else if lower.contains("find") || lower.contains("search") {
            let query = Self::extract_search_query(raw_input);
            IntentCategory::SearchFiles(query)  
        } else if lower.contains("create") || lower.contains("write") || lower.contains("generate") {
            IntentCategory::GenerateContent(ContentRequest {
                content_type: "document".to_string(),
                topic: raw_input.to_string(),
                additional_context: None,
            })
        } else if lower.contains("restart") || lower.contains("stop") || lower.contains("start") {
            let service = Self::extract_service_name(raw_input);  
            IntentCategory::SystemOperation(SystemOp::RestartService(service))
        } else {
            // Default: treat as a cross-app workflow with single subtask
            IntentCategory::CrossAppWorkflow(vec![Subtask {
                description: raw_input.to_string(),
                priority: Priority::Normal,
                required_agent_type: AgentType::SystemAgent,
                dependencies: vec![],
            }])
        };
        
        Ok(UserIntent {
            raw_input: raw_input.to_string(),
            intent_category: Some(intent_category),
            entities: vec![],  // Would be populated by full NLU pipeline  
        })
    }
    
    /// Decompose a high-level intent into executable subtasks
    fn decompose_into_subtasks(&self, intent: &UserIntent) -> Vec<Subtask> {
        match &intent.intent_category {
            Some(IntentCategory::LaunchApplication(app_name)) => vec![
                Subtask {
                    description: format!("Find and launch application: {}", app_name),
                    priority: Priority::High,
                    required_agent_type: AgentType::AppAgent("launcher".to_string()),
                    dependencies: vec![],  // No prerequisites
                },
            ],
            
            Some(IntentCategory::SearchFiles(query)) => {
                // Multi-step file search workflow  
                vec![
                    Subtask {
                        description: format!("Query vector DB for semantic search: {}", query),
                        priority: Priority::High, 
                        required_agent_type: AgentType::SystemAgent,
                        dependencies: vec![],
                    },
                    Subtask {
                        description: "Sort results by relevance and recency".to_string(),
                        priority: Priority::Normal,
                        required_agent_type: AgentType::UserAgent,  
                        dependencies: vec![0],  // Depends on step 0 completing
                    },
                ]
            },
            
            Some(IntentCategory::GenerateContent(request)) => {
                vec![
                    Subtask {
                        description: format!("Retrieve relevant context from knowledge base"),
                        priority: Priority::High,
                        required_agent_type: AgentType::UserAgent,
                        dependencies: vec![],
                    },
                    Subtask {
                        description: format!("Generate {} for topic: {}", request.content_type, request.topic),
                        priority: Priority::Normal,  
                        required_agent_type: AgentType::AppAgent("generator".to_string()),
                        dependencies: vec![0],  // Needs context before generating
                    },
                ]
            },
            
            Some(IntentCategory::SystemOperation(op)) => {
                match op {
                    SystemOp::RestartService(service) => vec![
                        Subtask {
                            description: format!("Stop service: {}", service),
                            priority: Priority::High,
                            required_agent_type: AgentType::SystemAgent,  
                            dependencies: vec![],
                        },
                        Subtask {
                            description: format!("Wait for clean shutdown (max 5s)"),
                            priority: Priority::Normal,
                            required_agent_type: AgentType::SystemAgent,
                            dependencies: vec![0],
                        },
                        Subtask {
                            description: format!("Start service: {}", service),
                            priority: Priority::High,  
                            required_agent_type: AgentType::SystemAgent,
                            dependencies: vec![1],
                        },
                    ],
                    _ => vec![Subtask {
                        description: format!("{:?}", op),
                        priority: Priority::Normal,
                        required_agent_type: AgentType::SystemAgent,
                        dependencies: vec![],
                    }],
                }
            },
            
            Some(IntentCategory::CrossAppWorkflow(subtasks)) => subtasks.clone(),
            
            None => {
                // Unparsed intent — single fallback task  
                vec![Subtask {
                    description: intent.raw_input.clone(),
                    priority: Priority::Normal,
                    required_agent_type: AgentType::SystemAgent,
                    dependencies: vec![],
                }]
            }
        }
    }
    
    /// Register a new agent in the system  
    pub fn register_agent(&mut self, info: AgentInfo) {
        log!("Registered agent '{}': {:?}", info.agent_id, info.agent_type);
        self.agent_registry.push(info);
    }
    
    /// Get an available agent for a specific task type
    fn get_available_agent(&self, agent_type: &AgentType) -> Option<&AgentInfo> {
        self.agent_registry.iter().find(|agent| {
            agent.status == AgentStatus::Idle && Self::agent_matches_type(&agent.agent_type, agent_type)
        })
    }
    
    /// Check if an agent's type matches the required task type  
    fn agent_matches_type(agent_type: &AgentType, required: &AgentType) -> bool {
        match (agent_type, required) {
            (AgentType::SystemAgent, AgentType::SystemAgent) => true,
            (AgentType::UserAgent, AgentType::UserAgent) => true,
            (AgentType::AppAgent(app), AgentType::AppAgent(req)) => app == req,
            (AgentType::PluginAgent(_), _) => true,  // Plugin agents are generic handlers
            _ => false,
        }
    }
    
    /// Extract application name from natural language input (simple keyword approach)  
    fn extract_app_name(input: &str) -> String {
        let lower = input.to_lowercase();
        
        if lower.contains("code") || lower.contains("vscode") { "Visual Studio Code".into() }
        else if lower.contains("browser") { "Web Browser".into() }  
        else if lower.contains("terminal") || lower.contains("shell") { "Terminal".into() }
        else if lower.contains("file") && lower.contains("manager") { "File Manager".into() }
        else { "Unknown Application".into() }
    }
    
    /// Extract search query from input  
    fn extract_search_query(input: &str) -> String {
        // Remove common prefixes and extract the actual query
        let lower = input.to_lowercase();
        
        if let Some(pos) = lower.find("about") | lower.find("for") | lower.find("that") {
            input[pos..].trim().to_string()
        } else {
            input.to_string()  // Fallback: use entire input  
        }
    }
    
    /// Extract service name from system operation command
    fn extract_service_name(input: &str) -> String {
        let words: Vec<&str> = input.split_whitespace().collect();
        
        for word in words {
            if !word.contains("the") && !word.contains("a") && 
               !word.contains("service") && !word.contains("system") {
                return word.to_string();
            }
        }
        
        "unknown_service".to_string()
    }
}

// ============================================================================
// Error Types  
// ============================================================================

#[derive(Debug, Clone)]
pub enum OrchestratorError {
    /// No available agent can handle the requested task type
    NoAgentAvailable(AgentType),
    
    /// Intent parsing failed (NLU model error or unparseable input)
    ParseFailed(String),
    
    /// Agent execution timed out  
    Timeout(String),
    
    /// Consensus mechanism couldn't reach agreement among agents
    ConsensusFailure(Vec<String>),  // Disagreement reasons from each agent
}

impl core::fmt::Display for OrchestratorError {
    fn fmt(&self, f: &mut core::fmt::Formatter<'_>) -> core::fmt::Result {
        match self {
            Self::NoAgentAvailable(t) => write!(f, "no available agent of type {:?}", t),
            Self::ParseFailed(msg) => write!(f, "intent parse failed: {}", msg),
            Self::Timeout(msg) => write!(f, "agent execution timeout: {}", msg),  
            Self::ConsensusFailure(reasons) => {
                write!(f, "consensus failure. Reasons:")?;
                for reason in reasons {
                    write!(f, " [{}]", reason)?;
                }
                Ok(())
            },
        }
    }
}

// ============================================================================  
// Unit Tests  
// ============================================================================

#[cfg(test)]
mod tests {
    use super::*;
    
    #[test]
    fn test_orchestrator_initialization() {
        let orch = Orchestrator::new();
        assert!(orch.agent_registry.len() >= 4); // At least the core agents
    }
    
    #[test]  
    fn test_parse_launch_intent() {
        let intent = Orchestrator::parse_intent("open Visual Studio Code").unwrap();
        
        match &intent.intent_category {
            Some(IntentCategory::LaunchApplication(app)) => {
                assert_eq!(app, "Visual Studio Code");
            },
            other => panic!("Expected LaunchApplication, got {:?}", other),
        }
    }
    
    #[test]
    fn test_parse_search_intent() {  
        let intent = Orchestrator::parse_intent("find all PDFs about AI scheduling").unwrap();
        
        match &intent.intent_category {
            Some(IntentCategory::SearchFiles(query)) => {
                assert!(query.contains("PDF") || query.contains("AI"));
            },
            other => panic!("Expected SearchFiles, got {:?}", other),  
        }
    }
    
    #[test]
    fn test_decompose_search_workflow() {
        let mut orch = Orchestrator::new();
        let plan = orch.accept_intent("find all documents about Rust programming".to_string()).unwrap();
        
        assert!(!plan.subtasks.is_empty());
        
        // Verify dependency chain exists  
        for (i, subtask) in plan.subtasks.iter().enumerate() {
            for dep_idx in &subtask.dependencies {
                assert!(dep_idx < &i, "Dependency {} references future task {}", dep_idx, i);
            }
        }
    }
}
