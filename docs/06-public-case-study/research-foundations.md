# Research and practice foundations

The repository uses original models, documentation, synthetic evidence, and
software. The following official sources informed the design boundaries and
terminology. They are references, not copied templates, and this project does
not claim formal conformance or endorsement.

## Business analysis

### IIBA — Elicitation and Collaboration

Official source:
https://www.iiba.org/knowledgehub/the-business-analysis-standard/5-applying-business-analysis-tasks/5-3-business-analysis-knowledge-areas/elicitation-and-collaboration/

Design influence: prepare and conduct elicitation, confirm what was gathered,
communicate business-analysis information, and manage stakeholder collaboration.
The repository operationalizes those concerns through a frozen evidence pack,
exact quotes, a named review step, and an export intended for human decision
work.

### IIBA — Stakeholder List, Map, or Personas

Official source:
https://www.iiba.org/knowledgehub/business-analysis-body-of-knowledge-babok-guide/10-techniques/10-43-stakeholder--list-map-or-personas/

Design influence: identify relevant stakeholders and make their roles explicit.
This project intentionally narrows the technique to a factual role and authority
register. It does not infer personality, sentiment, resistance, influence, or
political power from evidence.

The IIBA KnowledgeHub also identifies related techniques used by this original
method, including document analysis, decision analysis, item tracking, roles and
permissions matrices, risk analysis, reviews, and workshops.

## Project governance

### ISO 21502:2020 — Guidance on project management

Official source:
https://www.iso.org/standard/74947.html

Design influence: use explicit project governance and decision practices across
different project contexts. The repository does not reproduce ISO content and
does not claim certification. It demonstrates one original, bounded decision-
authority model for a fictional release.

## Human-controlled agent workflow

### LangGraph interrupts

Official source:
https://docs.langchain.com/oss/python/langgraph/interrupts

Design influence: pause a graph at an explicit point and wait for external human
input before continuing. The repository uses the interrupt seam only to show the
human-review boundary. The authoritative review and decision controls remain in
the deterministic application service and local ledger.

### OpenAI Structured Outputs

Official source:
https://openai.com/index/introducing-structured-outputs-in-the-api/

Design influence: constrain optional model output to a declared typed schema.
The OpenAI adapter has no tools, cannot see the evaluator answer key, and fails
closed when a provider response does not match the proposal contract. The live
adapter quality evaluation remains `NOT_RUN` in this release.

## Interpretation boundary

These sources support the general choice to identify stakeholders, confirm
elicited information, communicate traceable analysis, use explicit governance,
pause for human input, and constrain model output. They do not establish that
this repository is universally correct, production ready, legally sufficient,
or endorsed by any standards body or vendor.
