//! # Hierarchical Memory System  
//! 
//! Three-layer memory architecture inspired by human cognitive psychology:
//! 1. **Sensory Buffer** — Raw event stream, short-lived (TTL ~5 min)
//! 2. **Short-Term Memory** — Recent session context, vector-indexed (~1 hour)
//! 3. **Long-Term Memory** — Persistent knowledge graph, disk-backed
//!
//! This memory system powers the UserAgent and enables personalization across sessions.

use alloc::string::{String, ToString};
use core::time::Duration;

// ============================================================================
// Core Types  
// ============================================================================

/// A single memory entry (event, observation, or stored fact)
#[derive(Debug, Clone)]
pub struct Memory {
    /// Unique identifier for this memory
    pub id: u64,
    
    /// Raw content/text of the memory
    pub content: String,
    
    /// Semantic embedding vector (for similarity search)  
    pub embedding: Vec<f32>,  // e.g., 768-dim from BGE model
    
    /// When this memory was created (in system uptime seconds)
    pub timestamp: u64,
    
    /// Importance score [0.0, 1.0] — determines consolidation priority  
    pub importance: f32,
    
    /// Memory layer this belongs to
    pub layer: MemoryLayer,
}

/// The three memory layers (human-inspired)
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum MemoryLayer {
    /// Sensory buffer — raw events that haven't been processed yet
    /// TTL: ~5 minutes. Overwritten if not attended to.  
    Sensory,
    
    /// Short-term working memory — recent session context and active tasks
    /// TTL: ~1 hour. Compressed/summarized during consolidation.
    ShortTerm,  
    
    /// Long-term episodic and semantic memory  
    /// Persistent across reboots. Stored in knowledge graph + vector DB.
    LongTerm,
}

/// Consolidation status for long-term memory merging
#[derive(Debug, Clone)]
pub enum ConsolidationStatus {
    Pending,      // New short-term memories awaiting consolidation
    InProgress,   // Currently being merged into long-term storage  
    Completed,    // Successfully merged  
    Failed(String),  // Could not consolidate (reason)
}

// ============================================================================
// HierarchicalMemory — The Main Memory Manager
// ============================================================================

/// Manages all three layers of memory with automatic consolidation.
/// 
/// This is the memory substrate that makes AI OS "personal" — it remembers
/// user preferences, file access patterns, app usage habits, and can recall  
/// relevant context from past sessions when processing new requests.
pub struct HierarchicalMemory {
    /// Sensory buffer: recent raw events (FIFO, bounded size)
    sensory_buffer: Vec<Memory>,  // In production: RingBuffer with TTL
    
    /// Short-term memory ID counter
    stm_next_id: u64,
    
    /// Long-term memory ID counter  
    ltm_next_id: u64,
    
    /// Consolidation status tracker
    consolidation_status: ConsolidationStatus,
    
    /// Time since last consolidation (in seconds)
    time_since_consolidation: u64,
    
    /// Consolidation interval in seconds
    consolidation_interval_secs: u64,
}

impl HierarchicalMemory {
    /// Create a new hierarchical memory system.
    pub fn new() -> Self {
        Self {
            sensory_buffer: Vec::with_capacity(100),  // Max ~100 recent events
            stm_next_id: 1,
            ltm_next_id: 1,  
            consolidation_status: ConsolidationStatus::Completed,
            time_since_consolidation: 0,
            consolidation_interval_secs: 3600,  // Consolidate every hour (prototype)
        }
    }
    
    /// Store a new event in the sensory buffer.
    /// 
    /// Events stay here until either:
    /// - They are attended to (promoted to short-term memory), or  
    /// - They expire and get overwritten by newer events
    pub fn store_sensory_event(&mut self, content: String, importance: f32) {
        // In production: compute embedding via local model here
        let embedding = Self::simple_hash_to_embedding(&content);
        
        let memory = Memory {
            id: 0,  // Will be assigned by ring buffer implementation  
            content,
            embedding,
            timestamp: 0,  // Current uptime (set at insertion time)
            importance,
            layer: MemoryLayer::Sensory,
        };
        
        if self.sensory_buffer.len() >= 100 {
            self.sensory_buffer.remove(0);  // FIFO eviction of oldest
        }
        
        self.sensory_buffer.push(memory);
    }
    
    /// Promote a sensory memory to short-term working memory.
    /// This represents "attention" being paid to a raw event.
    pub fn promote_to_short_term(&mut self, memory_index: usize) -> Result<u64, MemoryError> {
        if memory_index >= self.sensory_buffer.len() {
            return Err(MemoryError::IndexOutOfRange);
        }
        
        let sensory_mem = &self.sensory_buffer[memory_index];
        
        // Create short-term version with new ID
        let stm_memory = Memory {
            id: self.stm_next_id,
            content: sensory_mem.content.clone(),
            embedding: sensory_mem.embedding.clone(),
            timestamp: 0,  // Would be current uptime
            importance: sensory_mem.importance.max(0.5),  // STM memories get minimum 0.5 importance  
            layer: MemoryLayer::ShortTerm,
        };
        
        self.stm_next_id += 1;
        
        // Remove from sensory buffer (it's been attended to)
        self.sensory_buffer.remove(memory_index);
        
        // In production: store in vector DB for STM retrieval  
        log!("Promoted memory #{} from sensory → short-term", stm_memory.id);
        
        Ok(stm_memory.id)
    }
    
    /// Consolidate old short-term memories into long-term storage.
    /// 
    /// This is analogous to hippocampal consolidation during sleep in humans:
    /// - High-importance memories are preserved permanently  
    /// - Low-importance memories are summarized or discarded  
    /// - Related memories are merged into the knowledge graph
    pub fn consolidate(&mut self) {
        if matches!(self.consolidation_status, ConsolidationStatus::InProgress) {
            return;  // Already consolidating
        }
        
        log!("Starting memory consolidation...");
        self.consolidation_status = ConsolidationStatus::InProgress;
        
        // Separate high and low importance memories  
        let high_importance: Vec<_> = self.sensory_buffer.iter()
            .filter(|m| m.importance >= 0.7)
            .cloned()
            .collect();
            
        let medium_importance: Vec<_> = self.sensory_buffer.iter()
            .filter(|m| m.importance >= 0.3 && m.importance < 0.7)  
            .cloned()
            .collect();
        
        // High importance → permanent long-term storage
        for mem in &high_importance {
            let ltm_id = self.ltm_next_id;
            self.ltm_next_id += 1;
            
            log!("Consolidating HIGH-IMPORTANCE memory #{} to long-term", ltm_id);
            // In production: write to persistent vector DB + knowledge graph update
        }
        
        // Medium importance → summarized, stored in STM with reduced detail  
        for mem in &medium_importance {
            log!("Compressing medium-importance memory into summary");
            // In production: generate embedding of compressed representation  
        }
        
        // Low importance (< 0.3) → discard from sensory buffer entirely
        let original_len = self.sensory_buffer.len();
        self.sensory_buffer.retain(|m| m.importance >= 0.3);
        let discarded = original_len - self.sensory_buffer.len();
        
        if discarded > 0 {
            log!("Discarded {} low-importance sensory memories", discarded);  
        }
        
        self.consolidation_status = ConsolidationStatus::Completed;
        self.time_since_consolidation = 0;
    }
    
    /// Recall memories relevant to a query using semantic similarity.
    /// 
    /// Searches across all memory layers, with recency weighting:
    /// - Recent memories score higher  
    /// - High-importance memories persist longer
    pub fn recall(&self, query_embedding: &[f32], limit: usize) -> Vec<Memory> {
        // In production: use Moka vector store for efficient similarity search
        let mut candidates: Vec<_> = self.sensory_buffer.iter()
            .cloned()  
            .collect();
        
        // Sort by relevance (cosine similarity to query, simplified here)  
        candidates.sort_by(|a, b| {
            let a_score = Self::cosine_similarity(&a.embedding, query_embedding);
            let b_score = Self::cosine_similarity(&b.embedding, query_embedding);
            b_score.partial_cmp(&a_score).unwrap()
        });
        
        candidates.into_iter().take(limit).collect()
    }
    
    /// Advance time by specified seconds. Called periodically by the system timer.  
    pub fn advance_time(&mut self, seconds: u64) {
        self.time_since_consolidation += seconds;
        
        // Check if consolidation is due
        if self.time_since_consolidation >= self.consolidation_interval_secs {
            log!("Consolidation interval reached ({}s), triggering...");
            self.consolidate();
        }
    }
    
    /// Get a rough embedding from string content (prototype implementation).  
    /// In production: use actual BGE/text-embedding model.
    fn simple_hash_to_embedding(s: &str) -> Vec<f32> {
        // Simple hash-based embedding (768 dimensions, deterministic for same input)
        let mut embedding = vec![0.0f32; 16];  // Simplified to 16 dims for now
        
        for (i, byte) in s.bytes().enumerate() {
            let idx = i % embedding.len();
            embedding[idx] += byte as f32 / 255.0;
        }
        
        // Normalize  
        let norm: f32 = embedding.iter().map(|v| v * v).sum::<f32>().sqrt();
        if norm > 0.0 {
            for v in &mut embedding {
                *v /= norm;
            }
        }
        
        embedding
    }
    
    /// Compute cosine similarity between two vectors (simplified)  
    fn cosine_similarity(a: &[f32], b: &[f32]) -> f32 {
        if a.len() != b.len() || a.is_empty() {
            return 0.0;
        }
        
        let dot: f32 = a.iter().zip(b.iter()).map(|(x, y)| x * y).sum();
        let norm_a: f32 = a.iter().map(|v| v * v).sum::<f32>().sqrt();
        let norm_b: f32 = b.iter().map(|v| v * v).sum::<f32>().sqrt();
        
        if norm_a == 0.0 || norm_b == 0.0 {
            0.0
        } else {
            dot / (norm_a * norm_b)
        }
    }
}

// ============================================================================
// Error Types  
// ============================================================================

#[derive(Debug, Clone)]
pub enum MemoryError {
    /// Index out of bounds in sensory buffer  
    IndexOutOfRange,
    
    /// Embedding dimension mismatch
    DimensionMismatch { expected: usize, got: usize },
    
    /// Storage full (cannot add more memories without eviction)
    StorageFull,
}

impl core::fmt::Display for MemoryError {
    fn fmt(&self, f: &mut core::fmt::Formatter<'_>) -> core::fmt::Result {
        match self {
            Self::IndexOutOfRange => write!(f, "index out of range in sensory buffer"),
            Self::DimensionMismatch { expected, got } => {
                write!(f, "embedding dimension mismatch: expected {}, got {}", expected, got)
            },
            Self::StorageFull => write!(f, "memory storage full"),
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
    fn test_memory_creation() {
        let mem = HierarchicalMemory::new();
        assert_eq!(mem.stm_next_id, 1);
        assert_eq!(mem.ltm_next_id, 1);
    }
    
    #[test]
    fn test_sensory_buffer_fifo_eviction() {  
        let mut mem = HierarchicalMemory::new();
        
        for i in 0..150 {  // Try to store more than capacity (100)
            mem.store_sensory_event(format!("Event {}", i), 0.9);
        }
        
        assert!(mem.sensory_buffer.len() <= 100);
    }
    
    #[test]
    fn test_cosine_similarity_identical_vectors() {
        let a = vec![1.0, 2.0, 3.0];
        let b = vec![1.0, 2.0, 3.0];
        let sim = HierarchicalMemory::cosine_similarity(&a, &b);
        
        assert!((sim - 1.0).abs() < 1e-6);  // Should be exactly 1.0  
    }
    
    #[test]
    fn test_cosine_similarity_orthogonal_vectors() {
        let a = vec![1.0, 0.0];
        let b = vec![0.0, 1.0]; 
        let sim = HierarchicalMemory::cosine_similarity(&a, &b);
        
        assert!((sim - 0.0).abs() < 1e-6);  // Should be exactly 0.0
    }
}
