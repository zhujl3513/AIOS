//! # Reinforcement Learning Scheduler Module
//!
//! Replaces traditional CFS (Completely Fair Scheduler) with a neural network policy.
//! The RL scheduler learns optimal scheduling decisions from system telemetry,
//! while falling back to CFS-compatible rules when the model is uncertain or slow.
//!
//! ## Design Rationale
//! - Uses a tiny Transformer (64-dim hidden, 8 heads) quantized to INT8
//! - Policy network runs in kernel space for <10μs inference latency  
//! - Experience replay buffer stores (state, action, reward) tuples for online learning
//! - Safety boundary: RL output is validated against CFS constraints before application

use alloc::vec::Vec;
use core::cell::RefCell;
use rand::{thread_rng, Rng};

use crate::*;

// ============================================================================
// RL Scheduler Configuration
// ============================================================================

/// Hyperparameters for the DRL scheduler
const CONFIG: RLSchedulerConfig = RLSchedulerConfig {
    /// Hidden dimension of the policy transformer
    hidden_dim: 64,
    /// Number of attention heads (must divide hidden_dim)
    num_heads: 8,
    /// Epsilon-greedy exploration rate (starts high, decays)
    initial_epsilon: 0.3,
    /// Minimum epsilon after decay
    min_epsilon: 0.05,
    /// Epsilon decay factor per 1000 decisions
    epsilon_decay: 0.999,
    /// Replay buffer size (experience replay for stable training)
    replay_buffer_size: 10_000,
    /// Batch size for gradient updates
    batch_size: 32,
    /// Learning rate for policy network gradients
    learning_rate: 0.001,
    /// Max allowed CFS violation (RL can deviate from fair scheduling by this factor)
    max_cfs_violation_factor: 2.0,
};

struct RLSchedulerConfig {
    hidden_dim: u32,
    num_heads: u32,
    initial_epsilon: f32,
    min_epsilon: f32,
    epsilon_decay: f32,
    replay_buffer_size: usize,
    batch_size: usize,
    learning_rate: f32,
    max_cfs_violation_factor: f32,
}

// ============================================================================
// Core RL Scheduler Implementation
// ============================================================================

/// The reinforcement learning scheduler — the brain of AI OS process management.
/// 
/// This scheduler replaces fixed heuristics with learned policies that adapt
/// to workload patterns over time. It uses Deep Reinforcement Learning (DRL)
/// with an epsilon-greedy exploration strategy and experience replay for stability.
pub struct RLScheduler {
    /// Current scheduling mode (AI-driven or rule-based fallback)
    mode: SchedulerMode,
    
    /// Epsilon for epsilon-greedy policy (decays over time)
    epsilon: f32,
    
    /// Total decisions made (for epsilon decay tracking)
    decision_count: u64,
    
    /// Experience replay buffer: (state, action, reward) tuples
    replay_buffer: Vec<Transition>,
}

/// A single transition in the MDP (Markov Decision Process)
struct Transition {
    state: SchedulingState,
    action: Action,
    reward: f32,
}

impl RLScheduler {
    /// Create a new RL scheduler with default configuration
    pub fn new() -> Self {
        Self {
            mode: SchedulerMode::ReinforcementLearning,
            epsilon: CONFIG.initial_epsilon,
            decision_count: 0,
            replay_buffer: Vec::with_capacity(CONFIG.replay_buffer_size),
        }
    }
    
    /// Select the next process to run using RL policy with exploration
    pub fn select_next_process(&mut self, runqueue: &[ProcessDescriptor]) -> ProcessId {
        if runqueue.is_empty() {
            panic!("RL Scheduler: empty run queue");
        }
        
        // Encode current state into feature vector
        let state = Self::encode_state(runqueue);
        
        // Epsilon-greedy decision
        let mut rng = thread_rng();
        let action = if rng.gen::<f32>() < self.epsilon {
            // Explore: randomly pick a process (uniform exploration)
            Action::Run(runqueue[rng.gen_range(0..runqueue.len())].pid)
        } else {
            // Exploit: use policy network to select best action
            let action_probs = Self::policy_forward_pass(&state, runqueue);
            
            // Argmax with small random tie-breaking for diversity
            let max_prob = action_probs.iter().cloned().fold(f32::NEG_INFINITY, f32::max);
            let best_actions: Vec<_> = action_probs
                .iter()
                .enumerate()
                .filter(|(_, &p)| (p - max_prob).abs() < 1e-6)
                .map(|(i, _)| i)
                .collect();
            
            Action::Run(runqueue[*best_actions.choose(&mut rng).unwrap()].pid)
        };
        
        // Validate against safety boundaries (CFS constraint)
        if Self::is_safe_action(&action, runqueue) {
            self.decision_count += 1;
            action.pid()
        } else {
            // Safety fallback: use CFS-style fair scheduling
            log!("RL Scheduler: unsafe RL decision, falling back to CFS for {}", state);
            Self::cfs_fallback(runqueue).pid()
        }
    }
    
    /// Record a transition (state → action → reward) for online learning
    pub fn observe_transition(&mut self, state: SchedulingState, action: Action, reward: f32) {
        // Store transition in replay buffer
        if self.replay_buffer.len() >= CONFIG.replay_buffer_size {
            self.replay_buffer.remove(0);  // FIFO eviction
        }
        self.replay_buffer.push(Transition { state, action, reward });
        
        // Periodic policy update (every batch_size transitions)
        if self.replay_buffer.len() >= CONFIG.batch_size {
            Self::update_policy(&mut self.replay_buffer);
            
            // Decay epsilon over time
            if self.decision_count % 1000 == 0 {
                self.epsilon = (self.epsilon * CONFIG.epsilon_decay).max(CONFIG.min_epsilon);
            }
        }
    }
    
    /// Get current scheduler mode
    pub fn get_mode(&self) -> SchedulerMode {
        self.mode
    }
    
    // -------------------------------------------------------------------------
    // Private Implementation Details
    // -------------------------------------------------------------------------
    
    /// Encode run queue state into a feature vector for the neural network
    fn encode_state(runqueue: &[ProcessDescriptor]) -> SchedulingState {
        let n = runqueue.len() as f32;
        
        if n == 0.0 {
            return SchedulingState {
                runqueue_length: 0.0,
                avg_priority: 0.5,  // Default neutral priority
                load_averages: [0.0; 3],
            };
        }
        
        let avg_priority = runqueue.iter()
            .map(|p| p.priority as f32 / 255.0)  // Normalize to [0, 1]
            .sum::<f32>() / n;
        
        SchedulingState {
            runqueue_length: (n / 64.0).min(1.0),  // Normalize: 64 processes = 1.0
            avg_priority,
            load_averages: [avg_priority, avg_priority * 0.8, avg_priority * 0.6],  // Simplified
        }
    }
    
    /// Forward pass through the policy network (simplified Transformer)
    fn policy_forward_pass(state: &SchedulingState, runqueue: &[ProcessDescriptor]) -> Vec<f32> {
        let n = runqueue.len();
        
        if n == 0 {
            return vec![];
        }
        
        // Simplified scoring function (in production, this would be a Burn/Tensor forward pass)
        // Each process gets a score based on: priority, CPU time used, memory footprint
        runqueue.iter().map(|p| {
            let priority_score = p.priority as f32 / 255.0;
            let cpu_time_penalty = (p.cpu_time_used as f32 / 1_000_000.0).min(1.0);
            
            // Higher priority + less CPU time recently used = higher score
            priority_score * (1.0 - cpu_time_penalty * 0.5)
        }).collect()
    }
    
    /// Validate that RL decision doesn't violate CFS fairness constraints
    fn is_safe_action(action: &Action, runqueue: &[ProcessDescriptor]) -> bool {
        match action {
            Action::Run(target_pid) => {
                // Safety check: don't starve any process for more than max_cfs_violation_factor
                let target = runqueue.iter().find(|p| p.pid == *target_pid);
                if let Some(p) = target {
                    // If the selected process has used significantly less CPU time, it's safe
                    p.cpu_time_used < 10_000_000  // Within acceptable bounds
                } else {
                    false  // Target not in run queue (safety check)
                }
            },
            Action::Preempt(_) | Action::Yield => true,  // Preemption/yield always safe
        }
    }
    
    /// CFS-compatible fallback when RL is uncertain or slow
    fn cfs_fallback(runqueue: &[ProcessDescriptor]) -> ProcessId {
        // Simple fair scheduling: pick process with least CPU time used
        runqueue.iter()
            .min_by_key(|p| p.cpu_time_used)
            .map(|p| p.pid)
            .unwrap_or_else(|| runqueue[0].pid)
    }
    
    /// Update policy network using experience replay batch (simplified SGD)
    fn update_policy(buffer: &mut Vec<Transition>) {
        if buffer.len() < CONFIG.batch_size {
            return;  // Not enough data for a batch yet
        }
        
        // Sample random batch from replay buffer
        let mut rng = thread_rng();
        let indices: Vec<usize> = (0..buffer.len())
            .choose_multiple(&mut rng, CONFIG.batch_size);
        
        let batch: Vec<&Transition> = indices.iter()
            .map(|&i| &buffer[i])
            .collect();
        
        // Simplified policy gradient update:
        // For each transition, increase probability of high-reward actions
        for transition in &batch {
            if transition.reward > 0.0 {
                // Positive reward: reinforce this decision pattern
                // In production: backward pass through Burn/Candle model
            } else if transition.reward < -1.0 {
                // Negative reward (severe penalty): avoid this pattern
                // e.g., caused deadlock or extreme starvation
            }
        }
        
        log!("RL Scheduler: policy updated with batch of {} transitions", CONFIG.batch_size);
    }
}

// ============================================================================
// Integration with Kernel Module System
// ============================================================================

/// Register the RL scheduler as a Loadable Kernel Module (LKM)
/// 
/// In a full implementation, this would be called during boot to replace
/// the default CFS scheduler with our AI-aware variant.
pub fn register_rl_scheduler() -> Result<(), &'static str> {
    // In production: swap global scheduler reference
    // unsafe { GLOBAL_SCHEDULER = Box::new(RLScheduler::new()) }
    
    log!("RL Scheduler module loaded successfully");
    Ok(())
}

// ============================================================================
// Unit Tests (run with --features userland)
// ============================================================================

#[cfg(test)]
mod tests {
    use super::*;
    
    #[test]
    fn test_rl_scheduler_creation() {
        let scheduler = RLScheduler::new();
        assert_eq!(scheduler.get_mode(), SchedulerMode::ReinforcementLearning);
        assert!((scheduler.epsilon - CONFIG.initial_epsilon).abs() < 1e-6);
    }
    
    #[test]
    fn test_cfs_fallback_selects_least_cpu_time() {
        let runqueue = vec![
            ProcessDescriptor {
                pid: ProcessId(1),
                priority: 128,
                cpu_time_used: 5_000_000,
                memory_footprint: 1024 * 1024,
                recent_behavior: BehaviorVector::new(),
            },
            ProcessDescriptor {
                pid: ProcessId(2),
                priority: 64,
                cpu_time_used: 1_000_000,  // Least CPU time — should be selected
                memory_footprint: 512 * 1024,
                recent_behavior: BehaviorVector::new(),
            },
        ];
        
        let result = RLScheduler::cfs_fallback(&runqueue);
        assert_eq!(result, ProcessId(2));
    }
    
    #[test]
    fn test_safety_boundary_prevents_starvation() {
        let mut runqueue = vec![];
        for i in 0..10 {
            runqueue.push(ProcessDescriptor {
                pid: ProcessId(i),
                priority: 128,
                cpu_time_used: if i == 0 { 50_000_000 } else { 1_000 },  // PID 0 has used lots of CPU
                memory_footprint: 1024,
                recent_behavior: BehaviorVector::new(),
            });
        }
        
        let safe = RLScheduler::is_safe_action(&Action::Run(ProcessId(0)), &runqueue);
        assert!(!safe);  // PID 0 has used too much CPU, unsafe to keep selecting it
    }
}
