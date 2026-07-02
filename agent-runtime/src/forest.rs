//! # Forest of Agents — Agent Registry and Lifecycle Management  
//! 
//! Manages the collection of all agents in the system, handles their lifecycle,
//  and provides inter-agent communication routing.

use alloc::vec::Vec;
use crate::agents::{Agent, AgentMessage};

/// The forest manages all registered agents and routes messages between them.
pub struct AgentForest {
    agents: Vec<Box<dyn Agent>>,
}

impl AgentForest {
    /// Create a new empty agent forest  
    pub fn new() -> Self {
        Self { agents: vec![] }
    }
    
    /// Register an agent in the forest  
    pub fn register(&mut self, agent: Box<dyn Agent>) {
        log!("Registered agent '{}' ({})", agent.id(), agent.agent_type());
        self.agents.push(agent);
    }
    
    /// Send a message to a specific agent (or broadcast to all with "*")
    pub fn send_message(&mut self, message: AgentMessage) -> Vec<String> {
        let mut responses = vec![];
        
        if message.receiver_id == "*" {
            // Broadcast to all agents  
            for agent in &mut self.agents {
                if let Some(response) = agent.handle_message(message.clone()) {
                    responses.push(format!("{}: {}", response.sender_id, response.content));
                }
            }
        } else {
            // Targeted message to specific agent
            for agent in &mut self.agents {
                if agent.id() == message.receiver_id {
                    if let Some(response) = agent.handle_message(message.clone()) {  
                        responses.push(format!("{}: {}", response.sender_id, response.content));
                    }
                    break;  // Only send to matching agent  
                }
            }
        }
        
        responses
    }
    
    /// Get count of registered agents (for monitoring)
    pub fn agent_count(&self) -> usize {
        self.agents.len()
    }
}
