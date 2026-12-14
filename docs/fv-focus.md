# Formal-verification focus

The board ranks roles using the maintainer-curated `fv_focus` field
in `data/jobs.yml`:

1. **core** — formal verification is a primary responsibility.
2. **mixed** — formal verification is a substantial responsibility alongside
   other work.
3. **peripheral** — formal verification is optional or supplementary.

Within each classification, roles with a published posting date come first,
newest first. Roles without a posting date follow dated roles. Equal dates use
company, role, and listing ID as deterministic tie-breakers.

Every open role carries a tier; the validator warns when one is missing. A
role without `fv_focus` would sort after all classified roles, but that is only
a safeguard, not a fourth tier.

“Most relevant” is the board's default order. It lists `core`, `mixed`, and
`peripheral` roles in that order; within each group, dated roles are newest
first and undated roles follow. “Newest first”, “Oldest first” and “Company
A–Z” remain available.

## How to choose a tier

Read the posting, not just its title. The tier says how much of the job is
formal verification:

- **core**: FV is the job or its main duty. A title naming formal
  verification or formal methods (Formal Verification Engineer, Research
  Software Engineer – Formal Methods), duties to own formal sign-off, proofs or
  equivalence checking, building FV tools, open applications at companies whose
  product is FV or verified software (Runtime Verification, &Truth, pereq), and
  academic posts in an FV group or project.
- **mixed**: FV is one real part of a broader job. FV is in the duties as one of
  several methods (simulation, formal and coverage), or it is a *required*
  qualification of a design-verification, systems or research role whose duties
  are broader. Broad academic calls that name verification among a few areas
  also go here.
- **peripheral**: FV is a plus. It appears only under preferred, desired or
  bonus qualifications, as one of many alternatives, or as context for the
  team; or the role is adjacent (type theory, mathematical proof without a proof
  assistant) without FV duties.

When the duty text cannot be read (a rate limit, a JS-only page), use the
board's notes and the search-run evidence the role was added with: a required
FV qualification is enough for `mixed`, and an FV title is enough for `core`. A
posting with no FV content at all does not belong on the board, so archive it
rather than leave it unclassified.
