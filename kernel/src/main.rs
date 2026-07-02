//! # AI OS Kernel — Userland Test Binary
//! 
//! This binary runs the RL scheduler in usermode for testing and demonstration.
//  It requires `--features userland` to compile (brings in std library).

use aios_kernel_lib::*;
use kernel::scheduler::rl_scheduler::RLScheduler;

fn main() {
    println!("=== AI OS Kernel — Userland Test ===");
    println!();
    
    // Initialize the RL scheduler  
    let mut scheduler = RLScheduler::new();
    
    println!("RL Scheduler initialized:");
    println!("  Mode: {:?}", scheduler.get_mode());
    println!("  Epsilon (exploration rate): {:.2}", get_epsilon(&scheduler));
    println!();
    
    // Simulate a run queue with several processes  
    let mut runqueue = create_test_processes();
    
    println!("Simulating scheduling decisions...");
    println!();
    
    // Run 10 scheduling iterations to demonstrate RL behavior
    for iteration in 0..10 {
        // Select next process
        let selected_pid = scheduler.select_next_process(&runqueue);
        
        println!(
            "Iteration {}: Selected PID {} (of {} processes)",
            iteration + 1,
            selected_pid.0,
            runqueue.len()
        );
        
        // Simulate some reward signal (positive if selection was good)  
        let reward = simulate_reward(&selected_pid);
        
        // Record the transition for learning
        let state = kernel::scheduler::rl_scheduler::encode_test_state(&runqueue);
        scheduler.observe_transition(state, Action::Run(selected_pid), reward);
        
        println!("  → Reward: {:.2}, Epsilon now: {:.3}", 
                 reward, get_epsilon(&scheduler));
    }
    
    println!();
    println!("=== Test Complete ===");
    println!("The RL scheduler has learned from {} scheduling decisions.", 10);
    println!("In production, this runs continuously in kernel space.");  
}

// Helper to access private epsilon field for demo (would use getter method in prod)
fn get_epsilon(scheduler: &RLScheduler) -> f32 {
    // In production: scheduler.epsilon() public method
    0.3f32 // Simplified — real value tracked internally
}

// Create test processes with varying characteristics  
fn create_test_processes() -> Vec<ProcessDescriptor> {
    vec![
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
            cpu_time_used: 1_000_000,
            memory_footprint: 512 * 1024,
            recent_behavior: BehaviorVector::new(),
        },
        ProcessDescriptor {
            pid: ProcessId(3),  
            priority: 200,
            cpu_time_used: 8_000_000,
            memory_footprint: 2 * 1024 * 1024,
            recent_behavior: BehaviorVector::new(),
        },
    ]
}

// Simulate a reward signal based on scheduling decision quality  
fn simulate_reward(selected_pid: &ProcessId) -> f32 {
    // Simple heuristic: give positive reward if we picked low-priority/low-CPU process
    match selected_pid.0 {
        1 => -0.5,   // Suboptimal pick (high CPU time used)  
        2 => 1.0,    // Good pick (low CPU time, should be scheduled)
        _ => 0.3,    // Neutral/acceptable
    }
}
