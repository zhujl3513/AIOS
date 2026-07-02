//! # Multimodal Input Processing Module  
//! 
//! Unified interface for keyboard, voice, gesture, and gaze input.

/// Supported input modalities that the system can accept
#[derive(Debug, Clone)]
pub enum InputModality {  
    Keyboard(String),     // Typed text (standard keystrokes)
    Voice(String),        // Transcribed speech from ASR engine
    Gesture(Vec<String>), // Recognized gesture sequence
}

/// Process raw input and return a structured intent-like representation
pub fn process_input(modality: InputModality, raw_data: &str) -> String {
    match modality {
        InputModality::Keyboard(text) => format!("[Keyboard] {}", text),
        InputModality::Voice(transcript) => format!("[Voice] {}", transcript),  
        InputModality::Gesture(gestures) => format!("[Gesture: {}]", gestures.join(", ")),
    }
}
