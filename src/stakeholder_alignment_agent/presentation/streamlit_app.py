from __future__ import annotations

from pathlib import Path

from stakeholder_alignment_agent.adapters.rule import RuleProvider
from stakeholder_alignment_agent.application.service import AlignmentService
from stakeholder_alignment_agent.infrastructure.case_repository import CaseRepository


def main() -> None:
    """Render the read-only local decision-room demonstration."""
    import streamlit as st

    root = Path(__file__).resolve().parents[3]
    st.set_page_config(page_title="Stakeholder Alignment Agent", layout="wide")
    st.title("Stakeholder Alignment Decision Room")
    st.caption("Synthetic case · provider-free demonstration · no automated decision")

    pack = CaseRepository(root).load()
    st.info(
        f"Case {pack.case_id}: {len(pack.statements)} statements, "
        f"{len(pack.stakeholders)} stakeholders, artifact {pack.artifact_digest[:12]}…"
    )
    result = AlignmentService(root).analyze(
        provider=RuleProvider(root), run_id="RUN-STREAMLIT-DEMO"
    )

    issues_tab, options_tab, authority_tab, evidence_tab = st.tabs(
        ["Alignment issues", "Decision options", "Authority", "Evidence"]
    )
    with issues_tab:
        for issue in result.issues:
            with st.expander(f"{issue.id} · {issue.type.value} · {issue.severity.value}"):
                st.write(issue.summary)
                st.markdown(f"**Decision question:** {issue.decision_question}")
                for citation in issue.citations:
                    st.code(
                        f"{citation.statement_id} · {citation.source_path}\n"
                        f"{citation.exact_quote}"
                    )

    with options_tab:
        st.warning("Options are compared but not ranked or selected by the agent.")
        for option in result.options:
            st.subheader(f"{option.id} · {option.label}")
            st.write(option.description)
            st.dataframe(
                [
                    {
                        "issue": impact.issue_id,
                        "impact": impact.impact.value,
                        "explanation": impact.explanation,
                    }
                    for impact in option.impacts
                ],
                use_container_width=True,
                hide_index=True,
            )

    with authority_tab:
        st.write("The sponsor records the final business decision after scoped approvals.")
        st.dataframe(
            [item.model_dump(mode="json") for item in result.approval_requirements],
            use_container_width=True,
            hide_index=True,
        )
        st.error("This screen does not approve controls or record a go/no-go decision.")

    with evidence_tab:
        st.dataframe(
            [item.model_dump(mode="json") for item in pack.statements],
            use_container_width=True,
            hide_index=True,
        )


if __name__ == "__main__":
    main()
