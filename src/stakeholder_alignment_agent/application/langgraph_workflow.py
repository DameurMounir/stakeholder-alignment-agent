from __future__ import annotations

from typing import Any, TypedDict

from stakeholder_alignment_agent.application.ports import AnalysisProvider
from stakeholder_alignment_agent.application.service import AlignmentService


class WorkflowState(TypedDict, total=False):
    run_id: str
    analysis: dict[str, Any]
    human_response: dict[str, Any]


def build_workflow(
    *, service: AlignmentService, provider: AnalysisProvider, checkpointer: Any
) -> Any:
    """Build a pause-before-decision LangGraph workflow.

    Imports are intentionally local so case/model tests remain runnable without
    installing optional runtime dependencies in a source-only inspection.
    """

    from langgraph.graph import END, START, StateGraph
    from langgraph.types import interrupt

    def analyze(state: WorkflowState) -> WorkflowState:
        result = service.analyze(provider=provider, run_id=state["run_id"])
        return {"analysis": result.model_dump(mode="json")}

    def await_human(state: WorkflowState) -> WorkflowState:
        response = interrupt(
            {
                "type": "ALIGNMENT_REVIEW_REQUIRED",
                "run_id": state["run_id"],
                "artifact_digest": state["analysis"]["artifact_digest"],
                "allowed_actions": ["CONFIRM", "REQUEST_REVISION", "REJECT"],
                "message": "A named human must review the source-linked packet.",
            }
        )
        return {"human_response": response}

    graph = StateGraph(WorkflowState)
    graph.add_node("analyze", analyze)
    graph.add_node("await_human", await_human)
    graph.add_edge(START, "analyze")
    graph.add_edge("analyze", "await_human")
    graph.add_edge("await_human", END)
    return graph.compile(checkpointer=checkpointer)
