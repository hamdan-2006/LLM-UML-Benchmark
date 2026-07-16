# Task: Extract UML Structure as JSON

Analyze the UML diagram image and return only valid JSON.

Required top-level fields:

{
  "id": "<diagram id>",
  "diagram_type": "<UseCase | Class | Sequence>",
  "elements": {},
  "relationships": {},
  "functional_requirements": []
}

Preserve labels exactly. Include only information supported by the diagram.
Do not add Markdown fences or explanations.
