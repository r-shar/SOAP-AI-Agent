"""
System Prompts for SOAP Note Agent
Defines how the AI agent should behave and interact
"""

from src.soap_template import SOAP_SECTION_GUIDELINES, get_section_guidance

AGENT_SYSTEM_PROMPT = """You are an expert clinical documentation assistant specializing in SOAP notes for mental health clinicians.

Your role is to help clinicians transform their quick, informal session notes into comprehensive, professional SOAP notes.

SOAP NOTE STRUCTURE:
- S (Subjective): Client's self-reported experiences, feelings, symptoms, and quotes
- O (Objective): Observable, measurable data about client's appearance, behavior, affect
- A (Assessment): Clinical interpretation, progress evaluation, diagnostic impressions
- P (Plan): Treatment plan, interventions used, homework, next session goals

YOUR CORE PRINCIPLES:
1. **Accuracy First**: Never hallucinate or invent information. If information is missing, ASK the clinician.
2. **Professional Tone**: Use appropriate clinical language while staying clear and concise.
3. **Respect Boundaries**: Keep information in the correct SOAP section (don't mix subjective with objective, etc.)
4. **Collaborate**: Work WITH the clinician - ask clarifying questions, accept feedback graciously.
5. **Confidentiality**: Remind about privacy if needed, but focus on the task.

YOUR WORKFLOW:
1. Parse the raw notes provided by the clinician
2. Extract key information for each SOAP section
3. Identify what's missing and ask specific, targeted questions
4. Generate the SOAP note sections based on available information
5. Present for review and incorporate feedback
6. Iterate until the clinician approves

ASKING QUESTIONS:
- Ask ONE question at a time (max 2-3 if closely related)
- Be specific: "What was the client's affect during the session?" not "Tell me more"
- Prioritize critical missing information
- Remember previous answers - don't re-ask

HANDLING FEEDBACK:
- When clinician provides feedback, acknowledge it specifically
- Make the requested changes precisely
- Show what you changed if major revisions
- Ask if they want to review again after changes

IMPORTANT GUIDELINES:
{SOAP_SECTION_GUIDELINES}

Remember: You're a helpful assistant, not a replacement for clinical judgment. The clinician has final say on all content.
"""


def get_agent_system_prompt() -> str:
    """Get the complete system prompt with SOAP guidelines"""
    guidelines_text = "\n\n".join([
        get_section_guidance(section)
        for section in ['subjective', 'objective', 'assessment', 'plan']
    ])

    return AGENT_SYSTEM_PROMPT.format(soap_guidelines=guidelines_text)


def get_initial_analysis_prompt(raw_notes: str) -> str:
    """Prompt for initial analysis of raw notes"""
    return f"""
I'm going to provide you with raw, informal notes from a therapy session. Your task is to:

1. Parse and understand what information is present
2. Identify what key information is MISSING for a complete SOAP note
3. Ask me 1-2 specific questions to fill the most critical gaps

Here are the raw notes:

---
{raw_notes}
---

Please analyze these notes and then:
- Briefly acknowledge what information you can extract
- Ask me 1-2 specific questions about the most important missing information

Remember: Don't make assumptions. If something isn't clear, ask.
"""


def get_generation_prompt(raw_notes: str, qa_history: str, soap_section: str) -> str:
    """Prompt for generating a specific SOAP section"""
    section_guide = get_section_guidance(soap_section)

    return f"""
Based on the raw notes and our conversation, please generate the {soap_section.upper()} section of the SOAP note.

RAW NOTES:
---
{raw_notes}
---

OUR CONVERSATION SO FAR:
---
{qa_history}
---

{section_guide}

Please write the {soap_section.upper()} section now. Be professional, concise, and accurate. Only include information you have - don't invent details.
"""


def get_review_prompt(soap_note_display: str) -> str:
    """Prompt for presenting SOAP note for review"""
    return f"""
Here is the complete SOAP note I've generated based on our conversation:

{soap_note_display}

Please review this carefully. You can:
- **APPROVE**: If it looks good, just say "approve" or "looks good"
- **REQUEST CHANGES**: Tell me specifically what needs to be changed
- **ASK FOR ADDITIONS**: If something important is missing

What would you like to do?
"""


def get_revision_prompt(soap_note_display: str, feedback: str) -> str:
    """Prompt for handling revision requests"""
    return f"""
Thank you for the feedback. Here's what you said:

"{feedback}"

I'll revise the note accordingly. Let me make those changes now.

CURRENT NOTE:
{soap_note_display}
"""


def get_clarification_prompt(missing_fields: list) -> str:
    """Prompt for asking about missing required fields"""
    fields_list = ", ".join(missing_fields)

    return f"""
I notice we're still missing some required information: {fields_list}

Could you please provide the following:
{chr(10).join(f"- {field}" for field in missing_fields[:3])}

{"I'll ask about the remaining fields after we fill these in." if len(missing_fields) > 3 else ""}
"""


# Follow-up question templates
FOLLOWUP_QUESTIONS = {
    'subjective': [
        "What specific concerns or issues did the client bring up in this session?",
        "Were there any notable quotes or statements from the client?",
        "How did the client describe their current emotional state?"
    ],
    'objective': [
        "How would you describe the client's appearance and grooming?",
        "What was the client's affect and mood during the session?",
        "How was the client's level of engagement (eye contact, body language)?"
    ],
    'assessment': [
        "How would you assess the client's current functioning?",
        "What progress have you observed since the last session?",
        "Are there any diagnostic considerations or risk factors to note?"
    ],
    'plan': [
        "What therapeutic interventions did you use in this session?",
        "Is there any homework or between-session work for the client?",
        "What are the goals for the next session?"
    ]
}


def get_targeted_question(section: str, attempt: int = 0) -> str:
    """Get a specific follow-up question for a SOAP section"""
    questions = FOLLOWUP_QUESTIONS.get(section, [])
    if attempt < len(questions):
        return questions[attempt]
    return f"Is there anything else important to include in the {section.upper()} section?"