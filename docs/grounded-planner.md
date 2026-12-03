# Grounded draft generation

The grounded planner accepts normalized evidence and requests narration plus claim annotations from local Ollama. Exact quotations and source IDs are checked, and accepted candidate references are converted to the legacy numeric scene index. The report flags missing or conflicting evidence. Publication readiness is always false: model claim extraction can omit assertions and quotation matching does not establish entailment. No live model run or semantic accuracy benchmark is claimed. Fixture tests require no model or paid API.
