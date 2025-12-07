"""
SOAP Note Template and Validation
Defines the structure of a SOAP note and validation logic

SOAP note reference: https://headway.co/resources/soap-note#soap-note-example
"""

from typing import Dict, List, Optional
from dataclasses import dataclass, asdict
import json


@dataclass
class SOAPNote:
    # Metadata
    session_id: str
    client_initials: Optional[str] = None
    session_date: Optional[str] = None
    session_duration: Optional[str] = None

    # Note Sections
    subjective: Optional[str] = None
    objective: Optional[str] = None
    assessment: Optional[str] = None
    plan: Optional[str] = None

    # Status
    is_complete: bool = False
    clinician_approved: bool = False
    revision_count: int = 0

    def to_dict(self) -> Dict:
        """Convert to dictionary for JSON serialization"""
        return asdict(self)

    def to_json(self) -> str:
        """Convert to JSON string"""
        return json.dumps(self.to_dict(), indent=2)

    @classmethod
    def from_dict(cls, data: Dict) -> 'SOAPNote':
        """Create SOAPNote from dictionary"""
        return cls(**data)

    def get_missing_fields(self) -> List[str]:
        """Return list of fields that are None or empty"""
        missing = []

        required_fields = {
            'client_initials': 'Client initials',
            'session_date': 'Session date',
            'session_duration': 'Session duration',
            'subjective': 'Subjective section',
            'objective': 'Objective section',
            'assessment': 'Assessment section',
            'plan': 'Plan section'
        }

        for field, display_name in required_fields.items():
            value = getattr(self, field)
            if value is None or (isinstance(value, str) and value.strip() == ''):
                missing.append(display_name)

        return missing

    def is_valid(self) -> bool:
        """Check if all required fields are filled"""
        return len(self.get_missing_fields()) == 0

    def get_completion_percentage(self) -> float:
        """Calculate how complete the note is (0-100)"""
        total_fields = 7  # number of required fields
        missing = len(self.get_missing_fields())
        return ((total_fields - missing) / total_fields) * 100

    def format_for_display(self) -> str:
        """Format SOAP note for human-readable display"""
        lines = [
            "=" * 60,
            "SOAP NOTE",
            "=" * 60,
            "",
            f"Client: {self.client_initials or '[NOT SET]'}",
            f"Date: {self.session_date or '[NOT SET]'}",
            f"Duration: {self.session_duration or '[NOT SET]'}",
            "",
            "-" * 60,
            "SUBJECTIVE:",
            "-" * 60,
            self.subjective or "[NOT FILLED]",
            "",
            "-" * 60,
            "OBJECTIVE:",
            "-" * 60,
            self.objective or "[NOT FILLED]",
            "",
            "-" * 60,
            "ASSESSMENT:",
            "-" * 60,
            self.assessment or "[NOT FILLED]",
            "",
            "-" * 60,
            "PLAN:",
            "-" * 60,
            self.plan or "[NOT FILLED]",
            "",
            "=" * 60,
            f"Status: {'COMPLETE' if self.is_valid() else f'IN PROGRESS ({self.get_completion_percentage():.0f}% complete)'}",
            f"Approved: {'YES' if self.clinician_approved else 'NO'}",
            f"Revisions: {self.revision_count}",
            "=" * 60
        ]

        return "\n".join(lines)


# SOAP Section Guidance for Agent
SOAP_SECTION_GUIDELINES = {
    "subjective": {
        "description": "Client's self-reported experiences, feelings, and symptoms",
        "should_include": [
            "Client's description of their current state",
            "Relevant quotes from the client",
            "Client's perception of progress",
            "Presenting concerns or issues discussed"
        ],
        "should_avoid": [
            "Clinician interpretations (save for Assessment)",
            "Observable behaviors (save for Objective)"
        ]
    },
    "objective": {
        "description": "Observable, measurable data about the client",
        "should_include": [
            "Client's appearance and grooming",
            "Observed mood and affect",
            "Speech patterns (rate, volume, clarity)",
            "Eye contact and body language",
            "Level of engagement in session"
        ],
        "should_avoid": [
            "Interpretations or conclusions",
            "What the client said (that's Subjective)"
        ]
    },
    "assessment": {
        "description": "Clinical interpretation and professional judgment",
        "should_include": [
            "Clinical impressions of client's current functioning",
            "Progress toward treatment goals",
            "Changes since last session",
            "Diagnostic considerations",
            "Risk assessment if relevant"
        ],
        "should_avoid": [
            "Treatment plans (save for Plan section)",
            "Raw observations (those go in Objective)"
        ]
    },
    "plan": {
        "description": "Treatment plan and next steps",
        "should_include": [
            "Interventions used in this session",
            "Homework or between-session activities",
            "Goals for next session",
            "Any referrals or coordination of care",
            "Frequency of future sessions"
        ],
        "should_avoid": [
            "Past activities (focus on future)",
            "Assessment conclusions (that's Assessment section)"
        ]
    }
}


def get_section_guidance(section: str) -> str:
    """Get formatting guidance for a specific SOAP section"""
    if section not in SOAP_SECTION_GUIDELINES:
        return ""

    guide = SOAP_SECTION_GUIDELINES[section]

    return f"""
{section.upper()} Section Guidelines:
{guide['description']}

Should Include:
{chr(10).join(f"  - {item}" for item in guide['should_include'])}

Should Avoid:
{chr(10).join(f"  - {item}" for item in guide['should_avoid'])}
"""