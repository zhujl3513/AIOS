//! # Scheduler Module  
//! 
//! AI-aware process scheduling with RL-driven decision making and CFS fallback.

pub mod rl_scheduler;

// Re-export for use by other kernel modules
pub use rl_scheduler::RLScheduler;

/// Encode run queue state into SchedulingState (used by main.rs test)
pub fn encode_test_state(runqueue: &[crate::ProcessDescriptor]) -> crate::SchedulingState {
    let n = runqueue.len() as f32;
    if n == 0.0 {
        return crate::SchedulingState {
            runqueue_length: 0.0,
            avg_priority: 0.5,
            load_averages: [0.0; 3],
        };
    }
    
    let avg_priority = runqueue.iter()
        .map(|p| p.priority as f32 / 255.0)
        .sum::<f32>() / n;
        
    crate::SchedulingState {
        runqueue_length: (n / 64.0).min(1.0),
        avg_priority,
        load_averages: [avg_priority, avg_priority * 0.8, avg_priority * 0.6],
    }
}
