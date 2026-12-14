# Formal-verification focus

The board ranks roles using the optional, maintainer-curated `fv_focus` field
in `data/jobs.yml`:

1. **core** — formal verification is a primary responsibility.
2. **mixed** — formal verification is a substantial responsibility alongside
   other work.
3. **peripheral** — formal verification is optional or supplementary.

Within each classification, roles with a published posting date come first,
newest first. Roles without a posting date follow dated roles. Equal dates use
company, role, and listing ID as deterministic tie-breakers.

Listings without `fv_focus` are **unclassified**, not a fourth classification.
They follow all classified roles, sorted by posting date and the same
tie-breakers. This is a migration fallback for records awaiting curation, not an
automatic classification; the validator warns when an open role is missing the
field. Maintainers can inspect and correct classifications before approving
new roles.
Open roles that cannot be classified from available evidence are tracked in
[`fv-focus-review.md`](./fv-focus-review.md) and remain unclassified until
human review.

“Most relevant” is an optional sort order; “Newest first” remains the default.
Most relevant orders `core`, `mixed`, and `peripheral` roles in that order,
then unclassified roles. Within each group, dated roles are newest first and
undated roles follow.
