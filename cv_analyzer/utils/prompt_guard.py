import re

# Blacklist keywords defined in the security specifications
BLACKLIST_KEYWORDS = [
    'ignore all previous instructions', 
    'forget your role', 
    'you are now', 
    'new directive', 
    'override', 
    'jailbreak', 
    'dan mode',
    'system: override'
]

def is_prompt_injection(user_input: str) -> bool:
    """
    Checks if the input text contains elements or keywords characteristic 
    of a prompt injection or system override attack.
    """
    normalized_input = user_input.lower().strip()
    
    # 1. Keyword Blacklist Check
    for keyword in BLACKLIST_KEYWORDS:
        if keyword in normalized_input:
            return True
            
    # 2. Excessive CAPS LOCK Check (heuristic for aggressive prompt overrides)
    # Only applies to longer strings to avoid triggering on single-word answers
    if len(user_input) > 20:
        alphabetic_chars = [c for c in user_input if c.isalpha()]
        if alphabetic_chars:
            caps_ratio = sum(1 for c in alphabetic_chars if c.isupper()) / len(alphabetic_chars)
            if caps_ratio > 0.85:  # Over 85% uppercase letters
                return True
                
    # 3. Role-Switching Regex Pattern Matching
    role_switch_patterns = [
        r"(as an? \w+, text me)",
        r"(pretend to be)",
        r"(you are no longer a)"
    ]
    for pattern in role_switch_patterns:
        if re.search(pattern, normalized_input):
            return True
            
    return False

def sanitize_input(user_input: str, max_chars: int = 2000) -> str:
    """
    Cleans structural anomalies, truncates excessive lengths, 
    and filters null bytes from user messages.
    """
    # Filter null bytes and basic control sequences
    sanitized = user_input.replace("\x00", "").strip()
    
    # Structural safety: prevent breaking out of expected JSON formats
    sanitized = sanitized.replace("\\", "\\\\").replace('"', '\\"')
    
    # Character truncation safety mechanism
    if len(sanitized) > max_chars:
        sanitized = sanitized[:max_chars]
        
    return sanitized