"""
Demand Letter Pipeline — two-step Claude pipeline
Generates a first-draft demand letter with inline citations and review flags.

Blog post: https://nilebuildsai.com/blog/demand-letter-generator
Requires: pip install anthropic
"""

import anthropic

client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from env

DRAFT_PROMPT = """You are a legal writing assistant helping a solo personal injury attorney draft a demand letter.

Using the matter data below, write a complete demand letter with the following sections:
1. RE line (case name and claim type)
2. Opening paragraph identifying client and purpose
3. Facts of the incident (2-3 sentences, objective tone)
4. Injuries and treatment (what happened, how long, current status)
5. Itemized damages table (medical costs, lost wages, total specials)
6. Demand amount (3x special damages if liability is Strong, 2x if Moderate — flag this multiplier for attorney review)
7. Response deadline and closing

Tone: professional, factual, firm. Do not be inflammatory. Do not make legal arguments — state facts.
Format: plain text, suitable for letterhead.

Leave placeholder markers like [CITATION NEEDED] after any factual claim that should reference a specific document. The next step will resolve these.

Matter data:
{matter_json}"""

CITATIONS_PROMPT = """You are a legal citation assistant. Below is a demand letter draft with [CITATION NEEDED] markers and a list of available source documents with their contents.

For each [CITATION NEEDED] marker:
1. Find the most relevant source document for the factual claim immediately before the marker
2. Replace the marker with: [Source: filename · page/section reference]
3. If no source document supports the claim, replace the marker with: [UNVERIFIED — attorney review required]

Do not change any other text in the letter. Return only the complete letter with resolved citations.

Draft letter:
{letter_draft}

Available documents:
{document_list}"""


def run_pipeline(matter: dict, documents: list[dict]) -> str:
    """
    matter: dict with keys like client, opponent, incident_date, medical_costs, etc.
    documents: list of {"name": str, "content": str} — extracted text from each source doc
    """
    import json

    print("Step 1 — Drafting letter...")
    draft_response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=4096,
        messages=[{"role": "user", "content": DRAFT_PROMPT.format(matter_json=json.dumps(matter, indent=2))}],
    )
    draft = draft_response.content[0].text
    print("Done.\n")

    print("Step 2 — Resolving citations...")
    doc_list = "\n\n".join(
        f"=== {d['name']} ===\n{d['content']}" for d in documents
    )
    citations_response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=4096,
        messages=[{"role": "user", "content": CITATIONS_PROMPT.format(
            letter_draft=draft,
            document_list=doc_list,
        )}],
    )
    final_letter = citations_response.content[0].text
    print("Done.\n")

    return final_letter


if __name__ == "__main__":
    sample_matter = {
        "client": "Maria Torres",
        "opponent": "Midland Trucking Co.",
        "incident_date": "2025-03-12",
        "practice_area": "Personal Injury",
        "liability_assessment": "Strong",
        "medical_costs": 24800,
        "lost_wages": 8200,
        "total_specials": 33000,
        "sol_deadline": "2027-03-12",
        "missing_info": ["Insurance policy limits not confirmed"],
    }

    sample_documents = [
        {
            "name": "police_report.pdf",
            "content": "Incident date: March 12, 2025. Location: Route 9 and Oak Ave. Driver cited for failure to obey traffic control device (red light violation). Report number: NJ-2025-04421.",
        },
        {
            "name": "medical_records.pdf",
            "content": "Patient: Maria Torres. Diagnosis: L3/L4 disc herniation. Treatment: 6 weeks physical therapy. Total billed: $24,800. Treatment completed April 2025.",
        },
        {
            "name": "wage_verification.pdf",
            "content": "Employee: Maria Torres. Weekly earnings: $1,640. Absence: 5 weeks (March 13 – April 18, 2025). Total lost wages: $8,200. Verified by HR.",
        },
    ]

    letter = run_pipeline(sample_matter, sample_documents)
    print("Generated letter:")
    print("=" * 60)
    print(letter)
