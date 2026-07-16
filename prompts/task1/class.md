# Task 1 — Class Diagram to Structured UML

Return only valid JSON with exactly these keys:
diagram_id, diagram_type, classes, relationships, functional_requirements.

Use this structure:
{
  "diagram_id": "CL###",
  "diagram_type": "Class",
  "classes": [{"name": "", "attributes": [], "operations": []}],
  "relationships": [{"source": "", "target": "", "type": "association", "label": "", "source_multiplicity": "", "target_multiplicity": ""}],
  "functional_requirements": [{"id": "FR1", "requirement": ""}]
}

Allowed relationship types: association, aggregation, composition, dependency, inheritance, realization.
Preserve visible declarations and multiplicities. Use empty strings when labels or multiplicities are absent. Include only visible information. Return no commentary or Markdown fences.
