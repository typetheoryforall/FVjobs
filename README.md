# FVjobs

A job board for **formal verification**: proof assistants, automated reasoning,
verified compilation, hardware verification, and the growing set of roles where
AI writes proofs and something has to check them.

**Browse the board at [jobs.typetheoryforall.com](https://jobs.typetheoryforall.com/)**,
with search and filters for the kind of verification (hardware, software, AI for
proof and autoformalization, academic, cryptocurrency), proof stack, remote work
and employer size, shown 20, 50 or 100 roles to a page.

Maintained by [Type Theory Forall](https://typetheoryforall.com).

## Why this exists

Formal verification roles are scattered across company career pages, academic
mailing lists and general job boards that have no idea what "Lean" means. This
board collects them in one place and records the two things those boards never
tell you up front:

- **which proof stack the job actually uses** — Lean, Rocq, Isabelle, SMT,
  SystemVerilog, F\*, K;
- **whether you can take the job** — some roles are closed to anyone who is not
  a US person, some sponsor visas, and some are open worldwide.

Every entry carries the date someone last checked that the posting was live.

## The data

[`data/jobs.yml`](data/jobs.yml) is the source of truth; the site and its
[`jobs.json`](https://jobs.typetheoryforall.com/jobs.json) are built
from it. Besides the proof stack and work authorization, each entry records the
kind of verification, location and remote policy, seniority, published pay, the
date the employer posted it, and the date someone last checked it was live.

To see how formal verification hiring is growing, open the
[analytics page](https://jobs.typetheoryforall.com/analytics.html): the board's
open and tracked roles over time, and new postings per week by kind of
verification. Its data is [`data/history.csv`](data/history.csv), which
`python3 scripts/stats.py` rebuilds from the repository's history; every deep
search and re-check runs it.

To hear about new roles, subscribe to the
[RSS feed](https://jobs.typetheoryforall.com/feed.xml) in any feed
reader; it lists every open role, newest listing first.

The board lists roles “Most relevant” first: roles where formal verification is
the core of the job, then roles where it is a substantial part, then roles where
it is a plus, newest first within each group. “Newest first” and the other
orders are one click away. The tiers are explained in
[docs/fv-focus.md](docs/fv-focus.md).

If you want inspiration for using the board with AI in your own job search,
[Keeping Track of My Job Search with Claude and Notion](https://pedroabreu0.github.io/blog/2026/11/02/AI-Job-Search-With-Notion)
shows one setup: an agent reads the feed, matches new roles against a checked
record of your experience, and helps prepare and track the applications.

Closed roles move to [`data/archive.yml`](data/archive.yml) rather than being
deleted: knowing that a company was hiring for Lean work six months ago is
useful even when the posting is gone.

## Adding a job

Open a [new issue](../../issues/new) with the link to the posting and anything
else you think is relevant. That is enough for us to add the role to the board,
and no Git is required. We use AI to read the posting and draft the entry, and a
maintainer checks it before it goes up.

If you would rather send a pull request, add an entry
to `data/jobs.yml` and run:

```bash
pip install pyyaml jsonschema
python3 scripts/validate.py --assign-ids
```

Leave `id` out of the new entry; `--assign-ids` gives it the next `FV-` number.

To preview the site locally, run `python3 scripts/site.py` and serve `_site/`.

**Pull requests that simply run the deep search are very welcome.** Open the
repository in Claude Code and type `/fv-deep-search`: your AI searches for new
roles and writes an audit list for a maintainer to approve. A run uses about
40% of a Claude subscription's 5-hour usage limit.
[CONTRIBUTING.md](CONTRIBUTING.md#running-the-deep-search-with-your-ai) has the
steps.

See [CONTRIBUTING.md](CONTRIBUTING.md) for what belongs here and what does not.

## Scope

In scope: roles whose core work is formal verification or closely supports it —
proof engineering, automated reasoning, verified compilation, hardware formal
verification, program analysis built on formal semantics, and AI-for-proof work.

Out of scope: general compiler and systems roles with no verification content,
"security engineer" roles that are really appsec, and anything where the
connection to formal methods is aspirational.

## Licence

Code (the scripts) is MIT, see [LICENSE](LICENSE). The job data in `data/` is
released under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) —
take it, mirror it, build on it. See [DATA-LICENSE.md](DATA-LICENSE.md).
