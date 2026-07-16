# Task 1 — Sequence Diagram to Structured UML

Return only valid JSON with exactly these keys:
diagram_id, diagram_type, participants, messages, combined_fragments, functional_requirements.

Use this structure:
{
  "diagram_id": "SQ###",
  "diagram_type": "Sequence",
  "participants": [],
  "messages": [{"sequence": 1, "sender": "", "receiver": "", "message": "", "type": "synchronous"}],
  "combined_fragments": [{"type": "alt", "condition": "", "else_condition": ""}],
  "functional_requirements": [{"id": "FR1", "requirement": ""}]
}

List participants left-to-right and messages top-to-bottom. Allowed message types: synchronous, asynchronous, return, self, create, destroy. Use empty arrays when fragments are absent. Include only visible information. Return no commentary or Markdown fences.
