"""
Utility Functions for SOAP Agent
Helper functions for file I/O, formatting, and validation
"""

import json
import os
from pathlib import Path
from datetime import datetime
from typing import Optional
from src.soap_template import SOAPNote


def generate_session_id() -> str:
    """Generate a unique session ID based on timestamp"""
    return f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"


def save_completed_note(soap_note: SOAPNote, filename: Optional[str] = None):
    """Save a completed SOAP note to the completed_notes directory"""
    completed_dir = Path('data/completed_notes')
    completed_dir.mkdir(parents=True, exist_ok=True)

    if filename is None:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        client_id = soap_note.client_initials or 'unknown'
        filename = f"{client_id}_{timestamp}.json"

    filepath = completed_dir / filename

    with open(filepath, 'w') as f:
        f.write(soap_note.to_json())

    # Also save a human-readable version
    txt_filepath = filepath.with_suffix('.txt')
    with open(txt_filepath, 'w') as f:
        f.write(soap_note.format_for_display())

    return filepath


def load_completed_note(filename: str) -> Optional[SOAPNote]:
    """Load a completed SOAP note from file"""
    filepath = Path('data/completed_notes') / filename

    if not filepath.exists():
        return None

    with open(filepath, 'r') as f:
        data = json.load(f)

    return SOAPNote.from_dict(data)


def list_completed_notes() -> list:
    """List all completed SOAP notes"""
    completed_dir = Path('data/completed_notes')
    if not completed_dir.exists():
        return []

    return [f.name for f in completed_dir.glob('*.json')]


def print_separator(char='=', length=60):
    """Print a separator line"""
    print(char * length)


def print_section_header(title: str):
    """Print a formatted section header"""
    print_separator()
    print(f" {title}")
    print_separator()


def format_agent_message(message: str):
    """Format agent messages with visual distinction"""
    print("\n🤖 AGENT:")
    print(message)
    print()


def format_user_prompt():
    """Format the user input prompt"""
    return "👤 YOU: "


def get_user_input(prompt: str = "") -> str:
    """Get user input with formatted prompt"""
    if prompt:
        print(f"\n{prompt}")
    return input(format_user_prompt()).strip()


def confirm_action(message: str) -> bool:
    """Ask user for yes/no confirmation"""
    response = get_user_input(f"{message} (yes/no)").lower()
    return response in ['yes', 'y', 'yeah', 'yep', 'sure']


def clear_screen():
    """Clear the terminal screen"""
    os.system('cls' if os.name == 'nt' else 'clear')


def validate_api_key(api_key: str) -> bool:
    """Basic validation of API key format"""
    return api_key and len(api_key) > 20


def extract_metadata_from_notes(raw_notes: str) -> dict:
    """
    Attempt to extract basic metadata from raw notes
    Returns dict with any found metadata
    """
    metadata = {
        'client_initials': None,
        'session_date': None,
        'session_duration': None
    }

    # Simple keyword-based extraction (can be enhanced)
    lines = raw_notes.lower().split('\n')

    for line in lines:
        if 'client:' in line or 'initials:' in line:
            parts = line.split(':')
            if len(parts) > 1:
                metadata['client_initials'] = parts[1].strip()

        if 'date:' in line:
            parts = line.split(':')
            if len(parts) > 1:
                metadata['session_date'] = parts[1].strip()

        if 'duration:' in line or 'length:' in line:
            parts = line.split(':')
            if len(parts) > 1:
                metadata['session_duration'] = parts[1].strip()

    return metadata


def sanitize_filename(filename: str) -> str:
    """Remove invalid characters from filename"""
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        filename = filename.replace(char, '_')
    return filename


def format_timestamp(iso_timestamp: str) -> str:
    """Format ISO timestamp to human-readable format"""
    try:
        dt = datetime.fromisoformat(iso_timestamp)
        return dt.strftime('%Y-%m-%d %I:%M %p')
    except:
        return iso_timestamp


def word_count(text: str) -> int:
    """Count words in text"""
    if not text:
        return 0
    return len(text.split())


def estimate_reading_time(text: str, words_per_minute: int = 200) -> str:
    """Estimate reading time for text"""
    words = word_count(text)
    minutes = max(1, round(words / words_per_minute))
    return f"{minutes} min" if minutes > 1 else "< 1 min"