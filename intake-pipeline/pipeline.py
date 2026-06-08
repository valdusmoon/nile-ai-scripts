"""
Legal Intake Pipeline — two-step Claude pipeline
Turns messy client intake notes into structured matter data.

Blog post: https://nilebuildsai.com/blog/building-a-legal-intake-pipeline
Requires: pip install anthropic
"""

import json
import anthropic

client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from env

EXTRACT_PROMPT = """You are a legal intake assistant. Extract every identifiable fact from the following client intake notes.

Return a structured list covering:
- All parties (client, opposing party, witnesses, employers, insurers if mentioned)
- All dates (incident, treatment start/end, any deadlines mentioned by client)
- All injuries or damages described, with any dollar amounts
- Documents the client says they have or have been given
- Any time-sensitive information (statutes of limitations, court dates, response deadlines)
- Anything that seems unclear, contradictory, or that the client was unsure about

Be thorough. It is better to extract too much than too little. Do not infer or assume facts not present in the notes.

Intake notes:
{intake_notes}"""

STRUCTURE_PROMPT = """Given the following extracted facts from a legal intake, produce a JSON object with these exact fields:

{{
  "client": string,
  "opponent": string,
  "incident_date": "YYYY-MM-DD" or null,
  "practice_area": string,
  "liability_assessment": "Strong" | "Moderate" | "Unclear" | "Weak",
  "medical_costs": number or null,
  "lost_wages": number or null,
  "total_specials": number or null,
  "sol_deadline": "YYYY-MM-DD" or null,
  "missing_info": string[]
}}

Rules:
- Set any field to null if it cannot be determined from the facts
- For missing_info, list every piece of information a solo PI attorney would need before sending a demand letter that is NOT present in the facts
- For sol_deadline, calculate from the incident date using the applicable state SOL if mentioned, or flag it in missing_info if the state is unknown
- Do not invent or estimate numbers — only use figures explicitly stated in the facts
- Return only valid JSON, no explanation

Extracted facts:
{extracted_facts}"""


def run_pipeline(intake_notes: str) -> dict:
    print("Step 1 — Extracting facts...")
    extract_response = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=2048,
        messages=[{"role": "user", "content": EXTRACT_PROMPT.format(intake_notes=intake_notes)}],
    )
    extracted_facts = extract_response.content[0].text
    print("Done.\n")

    print("Step 2 — Structuring matter data...")
    structure_response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        messages=[{"role": "user", "content": STRUCTURE_PROMPT.format(extracted_facts=extracted_facts)}],
    )
    raw = structure_response.content[0].text.strip()
    # strip markdown code fences if present
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    matter = json.loads(raw.strip())
    print("Done.\n")

    return matter


if __name__ == "__main__":
    sample_notes = """
    Called Maria Torres today, 3pm. She was rear-ended March 12th at Route 9 and Oak Ave by a Midland
    Trucking Co. driver. Police came, driver got a ticket for running a red light. Maria has the police
    report. She went to urgent care that night, then saw Dr. Patel — herniated disc L3/L4. Did 6 weeks
    of PT, finished last month. Total medical bills around $24,800. She was out of work for 5 weeks,
    makes $1,640/week, employer confirmed in writing. Has all medical records and the wage letter.
    Incident in New Jersey. Not sure if she has uninsured motorist coverage.
    """

    result = run_pipeline(sample_notes)
    print("Matter data:")
    print(json.dumps(result, indent=2))

    if result.get("missing_info"):
        print("\nMissing info flags:")
        for item in result["missing_info"]:
            print(f"  - {item}")
