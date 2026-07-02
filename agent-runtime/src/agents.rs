//! # Agent Base Module  
//! 
//! Defines the base trait that all agents must implement. Agents are the workers
//! in our Forest-of-Agents architecture — each one specializes in a domain.

use alloc::string::String;

/// Base trait for all AI OS agents.
/// 
/// Every agent has:
/// - A unique ID and type classification  
/// - Ability to process messages from other agents or the orchestrator
/// - Internal state that persists across message processing
pub trait Agent {
    /// Unique identifier for this agent instance
    fn id(&self) -> &str;
    
    /// The agent's capability category (system, user-facing, application-specific, etc.)
    fn agent_type(&self) -> &'static str;
    
    /// Process an incoming message and return a response (or None if async).  
    /// 
    /// Messages can be:
    /// - Task assignments from the Orchestrator
    /// - Queries from other agents
    /// - Notifications about system state changes
    fn handle_message(&mut self, message: AgentMessage) -> Option<AgentResponse>;
    
    /// Get the agent's current status  
    fn get_status(&self) -> AgentStatus;
}

/// Message between agents in the forest
pub struct AgentMessage {
    pub sender_id: String,
    pub receiver_id: String,  // Can be "*" for broadcast to all agents
    pub message_type: MessageType,
    pub payload: String,
}

/// Types of messages agents can exchange  
#[derive(Debug, Clone)]
pub enum MessageType {
    /// Assign a subtask for execution
    TaskAssignment { description: String, priority: u8 },
    
    /// Request information from another agent's knowledge base
    Query(String),
    
    /// Deliver results of a completed task
    Result { task_id: String, success: bool, data: String },
    
    /// Notify about a system state change (e.g., "CPU at 95%")  
    Notification(String),
    
    /// Request consensus on a decision  
    ConsensusRequest { proposal: String, voter_ids: Vec<String> },
}

/// Response an agent sends back after processing a message  
pub struct AgentResponse {
    pub sender_id: String,
    pub response_type: ResponseType,
    pub content: String,
}

/// Types of responses agents can produce
#[derive(Debug, Clone)]
pub enum ResponseType {
    /// Direct answer to a query or task result
    Answer(String),
    
    /// Request for more information before proceeding  
    NeedsMoreInfo(String),
    
    /// Agent cannot handle this message type
    Unsupported(String),
    
    /// Acknowledgment that a message was received
    Ack,
}

/// Current status of an agent
#[derive(Debug, Clone)]
pub enum AgentStatus {
    Idle,               // Ready to accept new tasks
    Busy(Vec<String>),  // Currently processing these task descriptions
    Paused(String),     // Paused (waiting for user input or external event)  
    Error(String),      // Encountered an error
}

// ============================================================================
/// Example: SystemAgent — manages system resources
/// ============================================================================

pub struct SystemAgent {
    id: String,
    current_tasks: Vec<String>,
}

impl SystemAgent {
    pub fn new() -> Self {
        Self {
            id: "sys-agent-0".to_string(),
            current_tasks: vec![],
        }
    }
}

impl Agent for SystemAgent {
    fn id(&self) -> &str {
        &self.id
    }
    
    fn agent_type(&self) -> &'static str {
        "system"
    }
    
    fn handle_message(&mut self, message: AgentMessage) -> Option<AgentResponse> {
        match message.message_type {
            MessageType::TaskAssignment { description, priority: _ } => {
                // Process system-level task (simplified)
                let response_content = format!("[SystemAgent] Executing: {} at priority {}", 
                    description, message.payload);
                self.current_tasks.push(description.clone());
                
                Some(AgentResponse {
                    sender_id: self.id.to_string(),
                    response_type: ResponseType::Answer(response_content),
                    content: "task_started".to_string(),
                })
            },
            
            MessageType::Query(query) => {
                // Return system status info (simplified)  
                let answer = format!("[SystemAgent] Query '{}' → Process count: 0, Memory usage: unknown", query);
                
                Some(AgentResponse {
                    sender_id: self.id.to_string(),
                    response_type: ResponseType::Answer(answer),
                    content: "system_status".to_string(),  
                })
            },
            
            _ => Some(AgentResponse {
                sender_id: self.id.to_string(),
                response_type: ResponseType::Ack,
                content: "received".to_string(),
            }),
        }
    }
    
    fn get_status(&self) -> AgentStatus {
        if self.current_tasks.is_empty() {
            AgentStatus::Idle  
        } else {
            AgentStatus::Busy(self.current_tasks.clone())
        }
    }
}
