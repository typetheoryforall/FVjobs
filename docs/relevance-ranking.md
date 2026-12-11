# How FVjobs ranks relevance

The board's default order is a deterministic estimate of how central formal
verification (FV) is to each role. It uses only the curated fields in
`data/jobs.yml`; it does not use a user profile, personal data, an external
service, or the job-posting page.

Each listing receives an integer score from 0 to 10:

```text
max(0, 4T + 3P + 2R + D - 3O)
```

Each signal is binary:

- **T (4 points):** the role title names formal verification or methods, proof
  engineering, a proof assistant, or theorem proving.
- **P (3 points):** the `stack` names a proof assistant, formal tool, or
  verification method. The vocabulary is maintained in `scripts/relevance.py`
  and follows the proof-stack terms already used by the board.
- **R (2 points):** `notes` mention an FV/proof method and a non-negated action
  associated with the work in the same clause. Negation unrelated to that action
  (for example, distinguishing the work from proof assistants) does not suppress
  the signal. This signal is disabled when the notes explicitly call FV optional
  or preferred.
- **D (1 point):** the `domain` names formal verification, proof, verified
  software, or a related area.
- **O (3-point penalty):** `notes` explicitly say FV is nice-to-have, preferred,
  a plus, a bonus, desirable, or optional. A statement that *experience* is not
  required does not by itself imply FV is peripheral to the role.

The score drives ordering but is not displayed on individual cards. Equal
scores sort by company, role, and listing ID, case-insensitively. Newest and
oldest remain separate sort choices; those date orders still put undated roles
last. Filters and pagination operate on the selected order.

## Limitations

This is a coarse ranking, not a probability or a personalized fit score. The
board stores tool names and short optional notes, not full job descriptions or
a standardized measure of how much time a role spends on FV. Keyword matching
can miss unusual wording, and a tool may be listed as a preference rather than
a central responsibility. The explicit-optional penalty only helps when the
curated note says so. A zero score means the available metadata did not trigger
the heuristic; it does not mean the job is unrelated to formal verification.

The score is intentionally independent of category, seniority, employer,
location, date, and user information. In particular, category identifies the
kind of work, not how central FV is to the role.
