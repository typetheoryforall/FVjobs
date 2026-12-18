# Contributing

Thank you for adding to the board. The aim is a list that someone looking for
formal verification work can trust: current, specific, and honest about who can
actually take each job.

## The fastest way

Open a [new issue](../../issues/new) and paste the link to the posting, with
anything else you think is relevant. That is enough: we fill in the fields below
from the posting. We use AI to read the posting and draft the entry, and a
maintainer checks it before it reaches the board.

## Sending a pull request

1. Add an entry to `data/jobs.yml`, keeping the file sorted by company. Leave
   out `id`.
2. Install the two dependencies: `pip install pyyaml jsonschema`.
3. Run `python3 scripts/validate.py --assign-ids`. It gives your entry the next
   free ID, then validates both files; fix anything it reports.

CI runs the same validator and builds a preview of the site for every PR.

## Running the deep search with your AI

**Pull requests that simply run the deep search are very welcome.** You don't
need to find a role yourself: let your AI do the searching.

The repository ships the search as a Claude Code skill,
[`fv-deep-search`](.claude/skills/fv-deep-search/SKILL.md). It works from the
method in [`docs/search-playbook.md`](docs/search-playbook.md): it sweeps the
watchlist employers' job boards, looks for roles and employers that earlier runs
missed, and writes an audit list of candidates to `docs/search-runs/`.

1. Check the newest file in [`docs/search-runs/`](docs/search-runs/) to see when
   the last run was. A run a few days after the previous one still finds new
   roles.
2. Open the repository in Claude Code, on a new branch from `main`, and type
   `/fv-deep-search`.
3. The skill stops once the audit list is written, and commits nothing. Open a
   pull request with the run file and the updates it made to
   `scripts/watchlist.yml` and `docs/search-playbook.md`. Check that the new
   row in the playbook's run log has your GitHub username under "Run by": the
   front page of the board credits every search to the person who ran it.
4. A maintainer will reply on the pull request with the roles to add. Then ask
   your AI to finish the run (phase 5 of the skill): it adds those roles to
   `data/jobs.yml`, assigns their IDs and rebuilds the site.

A full run takes a few hours and uses a fair amount of tokens: about 20% of a
Claude subscription's 5-hour usage limit in our runs.

## The fields

| Field | Required | Notes |
|---|---|---|
| `id` | yes | `FV-` and a number, e.g. `FV-042`. Don't pick one: leave it out and run `python3 scripts/validate.py --assign-ids`. Issues and links (`…/#FV-042`) refer to roles by it, so never change or reuse one, and keep it when a role moves to the archive |
| `company` | yes | The employer, not the recruiting agency |
| `role` | yes | The posting's own title |
| `category` | yes | The kind of verification: `hardware`, `software`, `ai-for-proof` (AI for proof and autoformalization), `academic` (university and research-institute posts), or `cryptocurrency` (blockchain, smart contracts, ZK). Industry labs such as Microsoft Research go under the kind of work they do |
| `url` | yes | Link to the posting itself where one exists; a careers page is acceptable for speculative or open applications |
| `location` | yes | As the posting states it. "Anywhere" for genuinely unrestricted roles. Name the country, or the US state or Canadian province (e.g. "Austin, TX", "Toronto, ON", "Munich, Germany"): the board's Region filter reads it, and `validate.py` warns when it cannot place a location |
| `remote` | yes | `onsite`, `hybrid`, `remote` (within a stated region) or `remote-worldwide` |
| `stack` | yes | Verification tools the posting names: Lean, Rocq, Isabelle, Agda, SMT, TLA+, F\*, K, SystemVerilog, hax, Verus, … |
| `domain` | yes | Where the work lands: hardware, cryptography, compilers, blockchain, AI safety, aerospace, finance, … |
| `seniority` | yes | One of the values in `data/schema.json` |
| `fv_focus` | yes for open roles | How much of the job is formal verification: `core` (the job or its main duty), `mixed` (one real part of a broader job) or `peripheral` (a plus). The board's default “Most relevant” order sorts by it; [docs/fv-focus.md](docs/fv-focus.md) explains how to choose. The maintainer may correct it |
| `tags` | no | `[big-company]` for big tech, the major chip, EDA and aerospace groups, and their subsidiaries (roughly 5,000 staff or more). Used only by the site's employer filter; it is not shown on the board |
| `posted` | no | ISO date the employer published the posting, as the posting or its job board states it. Leave it out when no date is shown rather than guessing. The site's "newest first" order uses it |
| `last_verified` | yes | ISO date on which you confirmed the posting was live |
| `work_authorization` | no | **Please fill this in when the posting restricts it.** Export-control clauses ("US Person required"), visa sponsorship, and region limits are the single most useful thing here |
| `compensation` | no | Only what the employer published. Do not add third-party estimates |
| `notes` | no | One or two sentences of genuinely useful context |

## What belongs here

Roles whose core work is formal verification or directly supports it: proof
engineering, automated reasoning, verified compilation, hardware formal
verification, program analysis grounded in formal semantics, and AI-for-proof
work.

Please do not add:

- general compiler, systems or security roles with no verification content;
- roles you have not checked are open;
- third-party salary estimates presented as employer figures;
- anyone's private contact details. Published addresses and application links
  only — no personal emails shared with you in confidence;
- editorial commentary about an employer. Keep `notes` factual.

## Keeping it honest

- Update `last_verified` whenever you re-check a posting. The validator warns
  about anything older than 60 days.
- When a role closes, move it to `data/archive.yml` with a `closed` date rather
  than deleting it.
- Every open role on the site has a **Report a problem** button. It opens the
  [stale job form](../../issues/new?template=stale-job.yml) with the role's
  ID and title filled in, and the issue arrives labelled `stale`.
- A weekly workflow checks every link and opens an issue listing failures. Note
  that single-page job boards (Google Careers, Workday) return a 200 even for a
  role that has been taken down, so a passing link check is necessary but not
  sufficient — a human still has to look.

## Suggesting a change to the site

Ideas for the layout, filters or wording are very welcome. Open a
[new issue](../../issues/new) describing it, or send a pull request against
`site/` and `scripts/site.py`.
