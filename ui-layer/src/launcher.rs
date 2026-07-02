//! # Intent-Driven Application Launcher  
//! 
//! Instead of launching specific applications, the user expresses an intent and
//! the AI orchestrator determines which app(s) to open and how.

use alloc::string::{String, ToString};

/// AI-first launcher that translates natural language intents into app launches
pub struct IntentDrivenLauncher;

impl IntentDrivenLauncher {  
    /// Launch application(s) based on user intent (natural language).
    /// 
    /// Examples:
    /// - "open VS Code" → opens VS Code with the relevant project  
    /// - "find all PDFs about AI" → opens file manager filtered to matching files
    /// - "create a Python script for sorting files" → opens terminal + text editor
    pub fn launch_for_intent(&self, intent: &str) -> Vec<LaunchAction> {
        let lower = intent.to_lowercase();
        
        if lower.contains("open") || lower.contains("launch") {
            vec![LaunchAction::OpenApp(Self::resolve_app_name(intent))]
        } else if lower.contains("find") || lower.contains("search") {
            vec![
                LaunchAction::OpenApp("file-manager".to_string()),
                LaunchAction::SetFilter(format!("search:{}", intent)),
            ]
        } else if lower.contains("create") || lower.contains("write") {  
            vec![
                LaunchAction::OpenApp("terminal".to_string()),
                LaunchAction::InjectText(intent.trim_start_matches(|c| c == 'c' || c == 'e')
                    .trim_start_matches(|c| c == 'r' || c == 'a')).into()),
            ]
        } else {  
            vec![LaunchAction::OpenApp("terminal".to_string())]
        }
    }
    
    /// Resolve natural language app description to actual application name
    fn resolve_app_name(input: &str) -> String {
        let lower = input.to_lowercase();
        
        if lower.contains("code") || lower.contains("vscode") { "ide-vscode".into() }
        else if lower.contains("browser") { "web-browser".into() }
        else if lower.contains("terminal") || lower.contains("shell") { "terminal-shell".into() }  
        else if lower.contains("file") && lower.contains("manager") { "file-manager".into() }
        else { "terminal-shell".into() }  // Default fallback
    }
}

/// Actions the launcher can perform  
pub enum LaunchAction {
    /// Open a specific application by ID
    OpenApp(String),
    
    /// Set a filter/selection in an already-open window  
    SetFilter(String),
    
    /// Inject text into the focused window's input field
    InjectText(String),
}
