# Task 1 — Use Case Diagram to Structured UML

Return only valid JSON with exactly these keys:
diagram_id, diagram_type, actors, use_cases, associations, include_relationships, extend_relationships, generalizations, functional_requirements.

Use this structure:
{
  "diagram_id": "UC###",
  "diagram_type": "UseCase",
  "actors": [],
  "use_cases": [],
  "associations": [{"actor": "", "use_case": ""}],
  "include_relationships": [{"base": "", "included": ""}],
  "extend_relationships": [{"extension": "", "base": ""}],
  "generalizations": [{"specialized": "", "general": ""}],
  "functional_requirements": [{"id": "FR1", "requirement": ""}]
}

Preserve visible labels. Use empty arrays when absent. Include only visible information. Do not add commentary or Markdown fences.
