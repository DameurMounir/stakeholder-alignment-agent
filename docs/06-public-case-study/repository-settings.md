# Recommended GitHub repository settings

## About

**Description**

Evidence-linked stakeholder alignment analysis with deterministic controls,
unranked options, scoped approvals, and human decision authority.

**Topics**

```text
ai-agents
business-analysis
decision-support
human-in-the-loop
langgraph
openai
pydantic
stakeholder-alignment
streamlit
traceability
```

Use `assets/social-preview.png` as the repository social preview.

## Merge and branch settings

- default branch: `main`;
- preserve all six milestone branches;
- allow squash merge for future pull requests;
- protect `main` after the first CI run;
- require the `Python 3.12` and `Python 3.13` CI jobs;
- block force pushes and branch deletion;
- require conversations to be resolved;
- keep GitHub Actions permissions read-only by default.

The milestone branches are evidence of the public method and should not be
squashed into one invisible history after publication.

## Release

Create release `v0.1.0` from the signed or annotated tag and use the first
section of `CHANGELOG.md` as release notes. Attach no private artifacts or local
ledger databases.
