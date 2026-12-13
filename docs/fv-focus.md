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

Existing listings without `fv_focus` are **unclassified**, not a fourth
classification. They follow all classified roles, sorted by posting date and
the same tie-breakers. This is a migration policy while maintainers curate the
board; listings are not classified automatically. Until curation happens,
current listings remain in this fallback group.

The “Hide peripheral roles” checkbox hides only explicitly classified
peripheral roles. It does not hide unclassified listings.
