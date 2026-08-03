# Traceability model

Every issue citation contains:

- a stable statement identifier;
- the repository-relative source path;
- the exact source quote;
- the source SHA-256 digest.

The analysis also carries the case artifact digest. A later source change makes
the old analysis stale. Review and decision controls must reject a stale digest
rather than silently reusing the former result.
