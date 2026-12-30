# Search playbook

How we look for open formal verification roles, and what we learned doing it.
Read this before a search run and update it after one. Each run's audit list
lives in [`docs/search-runs/`](search-runs/). In Claude Code, the
[`fv-deep-search`](../.claude/skills/fv-deep-search/SKILL.md) skill runs the
whole method.

## Ground rules

- **Live means the employer's own posting.** Confirm every role on the
  employer's page or ATS API on the day you record it. A search snippet, a
  LinkedIn card, an HN comment or an aggregator copy is a lead, not evidence.
- **A 200 is not proof.** Google Careers, Workday and several SPA boards return
  200 for removed jobs. Check that the job body comes back: the Workday detail
  JSON (`canApply`), the Ashby or Lever API listing, or the "Minimum
  qualifications" block on Google.
- **Academic posts:** the deadline must be on or after the day you verify, or
  the post must be rolling with no sign it has been filled. Put the deadline in
  `notes`.
- **Prefer the APIs.** ATS JSON endpoints are exact and cheap, and they give
  posting dates. Scrape HTML only when there is no API.
- **Respect rate limits and bot checks.** If a site serves a challenge (IBM,
  metacareers) or HTTP 429 (Workable, Microsoft, LinkedIn), slow down or check
  the page by hand in a browser. Do not try to get around the challenge.
- **Read-only.** Never apply, sign in or submit forms while searching.
- **Audit before merge.** A run produces a candidate list with confidence and
  FV relevance. A maintainer approves it before anything goes into
  `data/jobs.yml`.

## Run order

Best yield per minute first. The 2026-10-27 run found about 80% of its
candidates in steps 1–3.

A search run looks for roles the board doesn't have. Re-verifying the roles
already on it is a separate job: the `recheck-jobs` skill
(`.claude/skills/recheck-jobs/`), which the maintainer runs on its own
schedule. Before searching, list what is already triaged (the board, the
archive, the watchlist and every earlier run file in
[`search-runs/`](search-runs/)), so the run spends its time elsewhere.

1. **Sweep the watchlist.** `scripts/check.py watchlist` queries every
   employer in [`scripts/watchlist.yml`](../scripts/watchlist.yml) and greps
   descriptions with the [FV regex](#keyword-filters). Its `[NEW]` lines are
   keyword hits to read, not candidates.
2. **Big-company careers search.** NVIDIA, Intel, SiFive, Samsung, Cadence and
   Marvell (Workday); AMD (Jibe); Qualcomm, then Microsoft, slowly (Eightfold);
   Arm and Synopsys (TalentBrew); Apple, Google and Amazon (search pages).
3. **Discovery, for roles and employers nobody thought of.** The watchlist
   only knows employers we have already seen, so give this step the most
   time.
   - Open boards: LinkedIn guest search with exact phrases, the Getro VC
     boards, YC's Work at a Startup, Wellfound and aisafety.com/jobs.
   - Employer rosters: sponsors and industry papers at CAV, FMCAD, ITP, POPL,
     CPP, DVCon and Lean Together; performers on FV research programmes
     (ARIA Safeguarded AI, DARPA); companies whose public repositories use
     Lean, Rocq, Isabelle, Dafny, Verus, TLA+ or SymbiYosys.
   - Web searches pairing the FV phrases with ATS domains (Ashby, Lever,
     Greenhouse, Workable, Personio, Teamtailor).
   - Each new employer found here: find its ATS slug and add it to the
     watchlist, even if it has nothing open today.
4. **Academic channels.**
   - TYPES-announce, Rocq Discourse jobs, ILLC positions, Logic List.
   - Then jobs.ac.uk, Inria, EPFL / TU Delft and AcademicTransfer.
5. **Hacker News "Who is hiring".** Low yield (0 in October 2026), but takes 30
   seconds with the items API.
6. **Triage.** Merge, de-duplicate by URL, drop candidates an earlier run file
   already lists unless something material changed, re-check each candidate
   independently, sort into recommend / your call / skip, give each one a
   [category, focus classification, and where applicable the big-company tag](#categories-and-tags),
   record the employer's posting date as `posted` (Ashby `publishedAt`, Lever
   `createdAt`, Greenhouse `first_published`, Workday `startDate`, Eightfold
   `postedTs`, Personio `createdAt`, amazon.jobs `posted_date`, or the date on
   the page; never an "updated" date or a "~2 weeks ago" estimate), and write
   the run file.
7. **Apply, after approval.** Add the approved roles without an `id` and run
   `python3 scripts/validate.py --assign-ids`. Archived roles keep the ID
   they have. A `[stale] FV-…` issue names the role by that ID.

## Endpoint cookbook

### ATS boards (most startups and mid-size firms)

| ATS | List | One posting / notes |
|---|---|---|
| Ashby | `https://api.ashbyhq.com/posting-api/job-board/{org}` (add `?includeCompensation=true` for pay) | Match `jobUrl`. `secondaryLocations` is often the only place extra cities appear. `{"jobs":[]}` (28 bytes) means the org exists but is empty; `Not Found` means a wrong slug. |
| Ashby GraphQL (fallback when the posting API is off, e.g. Chainlink) | `POST https://jobs.ashbyhq.com/api/non-user-graphql?op=ApiJobBoardWithTeams` with `organizationHostedJobsPageName` | `op=ApiJobPosting` returning `null` proves a posting is closed. |
| Lever | `https://api.lever.co/v0/postings/{org}?mode=json` (EU: `api.eu.lever.co`) | `.../postings/{org}/{id}`: 200 = live, 404 = closed. `createdAt` is in ms. |
| Greenhouse | `https://boards-api.greenhouse.io/v1/boards/{org}/jobs?content=true` (works for EU boards too) | `.../jobs/{id}`: 200 = live. Custom domains carry `?gh_jid=` (Waymo → board `waymo`). |
| Workable | `https://apply.workable.com/api/v1/widget/accounts/{org}`; `POST https://apply.workable.com/api/v3/accounts/{org}/jobs` with `{"query":"","location":[],"department":[],"worktype":[],"remote":[]}` | `.../api/v2/accounts/{org}/jobs/{shortcode}`. **Rate-limits (429, Cloudflare 1015) after ~60 requests, and the block lasts hours.** Query Workable once, early, and space calls. |
| Personio | `https://{org}.jobs.personio.de/xml?language=en` | Posting `https://{org}.jobs.personio.de/job/{id}`. |
| Teamtailor | `https://{host}/jobs.rss` (e.g. careers.certora.com) | Full list with `pubDate`. |
| JOIN | `https://join.com/companies/{slug}` | "No available jobs" when empty; archived jobs return 410. |
| Rippling | `https://api.rippling.com/platform/api/ats/v1/board/{slug}/jobs` | Slug is in the careers HTML as `data-job-board-id`. |
| SmartRecruiters | `https://api.smartrecruiters.com/v1/companies/{company}/postings?q=...` (Bosch `BoschGroup`, `ServiceNow`, `AFRY`, Renesas `RenesasElectronics`) | `.../postings/{id}` returns `active`. `q` is fuzzy, so grep the postings. No lister in `check.py` yet. |
| PageUp | `https://careers.pageuppeople.com/{instance}/cw/en/listing/?page=1&page-items=100` (Imagination: 774) | Postings show "Apply now" while open. |
| BambooHR | `https://{org}.bamboohr.com/careers/list` with `Accept: application/json` (Codasip) | |
| Comeet | `https://www.comeet.co/careers-api/2.0/company/{uid}/positions?token={token}&details=true` (Ceva: uid `76.005`; the token is in the careers page) | Postings at `comeet.com/jobs/ceva/76.005/{slug}/{id}` (`ceva-ip.com` had no DNS again on 2026-11-18; a made-up id redirects to the company page). Only `time_updated`, no posted date. |
| JOIN public API | `https://join.com/api/public/companies/{id}/jobs?page=1&pageSize=5` (YosysHQ: 166044) | `pageSize` must be 5 or less. Archived jobs return 410. |
| Workable public search | `https://jobs.workable.com/api/v1/jobs?query=...` (paged with `pageToken`) | Searches every Workable employer at once and returns full descriptions; 16 calls at 6 s spacing drew no 429 on 2026-11-13. Find an employer's slug with `apply.workable.com/api/v1/widget/accounts/{slug}`. |
| Gem | `https://api.gem.com/job_board/v0/{slug}/job_posts/` | Public JSON (Formal: `formal`). |
| Recruitee | `https://{org}.recruitee.com/api/offers/` | Every offer with its full text, `status` and `close_at`. Institut Mines-Télécom (`institutminestelecom`) covers all IMT schools, Télécom Paris among them; grep the text, since "formal" also matches "formation". |
| Notion job boards | Zellic: Notion's public `loadPageChunk` and `queryCollection` endpoints (collection `ace52b45-20db-4214-af8a-97638c522e60`) | The browser shows the Current Openings list when the subpages don't render. |
| Salesforce recruiting sites | u-blox: `fs-4627.my.salesforce-sites.com/recruit/fRecruit__ApplyJob?vacancyNo=VN####` | u-blox's own job list is Algolia and JS-only; each posting links here, with full text and Apply. |
| Factorial | Openchip: `openchip.factorialhr.com` (HTML list; postings at `/job_posting/{slug}-{id}`) | Full text but no date; a removed id redirects to the company page. |
| Paycor | Ayar Labs: `recruitingbypaycor.com/career/CareerHome.action?clientId=8a7883c66a3387ef016a468ba9d104e6` | Lists every job; postings at `JobIntroduction.action?clientId=…&id={id}`, with no posted date. |
| Avature (Sandisk) | `avature.sandisk.com/Careers/SearchJobs/{query}`, in the browser | curl fails the TLS handshake; `folderOffset` paging does not work. |
| Rippling detail | `https://api.rippling.com/platform/api/ats/v1/board/{slug}/jobs/{uuid}` | Gives the pay range and created date (Positron, Bronco AI). |
| Phenom | BAE Systems: `POST jobs.baesystems.com/widgets` with `ddoKey:"refineSearch"` and `keywords` | The search-results HTML ignores its keyword; the widgets call honours it. Job pages embed `phApp.ddo` JSON. Read each job. |
| Realtek | `POST recruit.realtek.com/Job/GetFilterList` (form-encoded `keyword` plus `xp=-1`, without which `Data` comes back empty, or `job_type_id` from `/Job/GetAllTypeList`; 275 jobs on 2026-12-11) and `/Job/GetVacancyDetail?JobOppId={id}`, in the browser. `/Job/GetAllJobList` is capped at 200 and missed FV-661 | Postings at `/Job/JobDetail?jobid={id}`; no posted date. Grep 正規 (formal), JasperGold. |
| Alibaba | From a talent.alibaba.com page in the browser: `POST /position/search?_csrf={token}` with `{channel:"group_official_site",language:"zh",key:"验证",pageIndex:1,pageSize:50}`. Postings at `/off-campus/position-detail?lang=zh&positionId={id}` | The search honours `key` and returns the full text and `publishTime` (found Alibaba Cloud's FV expert on 2026-12-11). The list URL ignores its keyword. |
| MokaHR (Tesla APAC) | `hire-r1.mokahr.com/social-recruitment/tesla/100004099#/jobs?keyword=formal`, in the browser | tesla.com's `site=IN` search redirects here. |
| Oxford CoreHR | `my.corehr.com/pls/uoxrecruit/erq_jobspec_version_4.jobspec?p_id={id}` | Needs a browser (the page auto-submits a form); the jobs.ac.uk copy carries the same text and deadline. |
| SenseHQ | L&T Technology Services `ltts.sensehq.com/careers/iframe/jobs?pageSize=250` | Jobs in `__NEXT_DATA__`. |
| GreetingHR (Korean chip startups) | `https://{org}.career.greetinghr.com/{ko\|en}` lists `openingId` and title (DEEPX `deepx`, Rebellions `rebellions`, XCENA `xcena`) | `/o/{id}` carries `__NEXT_DATA__` → `openingsInfo` with `status` (OPEN), `dueDate` and `openDate`. Plain curl, no bot check (since 2026-12-14). |
| Jobvite | Arteris: `jobs.jobvite.com/arteris/jobs?nl=0` | Add `?nl=0` to the list and to each `/arteris/job/{id}`, or the server redirects to the employer's iframe and returns an empty body. Postings carry JobPosting ld+json with `datePosted`. |
| Dover | `https://app.dover.com/api/v1/inbound/application-portal-job/{uuid}` (Careerflow.ai `careerflow`) | `active`, `is_private`, `created`, pay and `visa_support`. Public postings at `app.dover.com/apply/{client}/{uuid}` or `jobs.dover.com/{client}/{uuid}` (Leibniz AI `leibnizai`). |
| Siemens (Avature) | `https://jobs.siemens.com/en_US/externaljobs/SearchJobs/{query}?folderOffset=N` | Plain curl works since 2026-12-26 (it timed out before). Postings at `/JobDetail/{id}` show "Posted since". Siemens EDA's Questa Formal roles are here. |

Slugs are not always the company name: `mistral.ai` (with the dot),
`pramaana-labs`, `convergentresearch` (Oath, and historically Lean FRO),
`asteralabs`, `axiommath`. Several obvious slugs belong to unrelated companies.
Ashby `cantina`, `formal`, `inference`, `compound`, `moonshot` and `theorem`,
Greenhouse `nexus` and `axiom`, and Lever `intersect`, `basis` and `mistral` are
all wrong or stale.

### Big-company careers systems

| System | Employers | How |
|---|---|---|
| Workday CXS | NVIDIA `nvidia.wd5` / `NVIDIAExternalCareerSite`; Intel `intel.wd1` / `External`; Samsung US `sec.wd3` / `Samsung_Careers`; Cadence `cadence.wd1` / `External_Careers`; SiFive `sifive.wd1` / `sifivecareers`; Marvell `marvell.wd1` / `MarvellCareers`; RTX/BBN `globalhr.wd5` / `REC_RTX_Ext_Gateway`; Thales `thales.wd3` / `Careers`; Airbus `ag.wd3` / `Airbus`; since 2026-11-05 also NXP `nxp.wd3` / `careers` (since 2026-11-30 use host `nxp.myworkdayjobs.com`: `nxp.wd3` has been in maintenance since 2026-11-09), HPE `hpe.wd5` / `Jobsathpe`, Analog Devices `analogdevices.wd1` / `External`, Cisco `cisco.wd5` / `Cisco_Careers`, Broadcom `broadcom.wd1` / `External_Career`, Micron `micron.wd1` / `External`, GlobalFoundries `globalfoundries.wd1` / `External`, Altera `altera.wd1` / `Altera`; since 2026-11-09 also Microchip `microchiphr.wd5` / `External` (its public links use `wd5.myworkdaysite.com/recruiting/microchiphr/External/...`) and Axis `axis.wd3` / `External_Career_Site`; since 2026-11-13 also Ciena `ciena.wd5` / `Careers`, Draper `draper.wd5` / `Draper_Careers`, The Aerospace Corporation `aero.wd5` / `external`, RAND `rand.wd5` / `External_Career_Site` (works although rand.org is 403), Palo Alto Networks `paloaltonetworks.wd5` / `panwexternalcareers` and Boeing `boeing.wd1` / `EXTERNAL_CAREERS`; since 2026-11-18 also Lattice `latticesemi.wd5` / `latticesemiconductorscareers`, Booz Allen Hamilton `bah.wd1` / `BAH_Jobs` and Carnegie Mellon `cmu.wd115` / `CMU` and `SEI`. Wrong tenants (422): `renesas.wd1/wd3/wd5`, `infineon.wd3`, `lattice.wd1` (Lattice's is `latticesemi.wd5`), `ericsson.wd3`, `cmu.wd5`, and on 2026-11-13 `nokia.wd3`, `ti.wd5`, `amperecomputing.wd1`, `ampere.wd1`, `sandisk.wd1`, `wd.wd1`, `synaptics.wd5`, `lightmatter.wd1`, `llnl.wd1`, `pnnl.wd5`, `ornl.wd1`, `sri.wd1`, `honeywell.wd5`, `baesystems.wd3`. NXP's tenant was down for maintenance (500, then 422) on 2026-11-09, 11-13, 11-16 and 11-18 | `POST https://{host}/wday/cxs/{tenant}/{site}/jobs` with `{"searchText":"formal verification","limit":20,"offset":0,"appliedFacets":{}}`. Detail: `GET https://{host}/wday/cxs/{tenant}/{site}{externalPath}` → `jobPostingInfo.canApply`, `startDate`, pay. Search is word-level and fuzzy ("formal" alone matches), so filter on the description. HTTP 422 = wrong tenant; S21 404 = right tenant, wrong site or an ID that never existed; S22 403 "permission denied" on a detail call = the posting was taken down (the page says "doesn't exist"; `check.py board` reads it as closed since 2026-11-18). |
| Eightfold PCSX | Qualcomm `careers.qualcomm.com`, Microsoft `apply.careers.microsoft.com`, Infineon `jobs.infineon.com` (domain `infineon.com`), since 2026-11-13 Ericsson `jobs.ericsson.com` (domain `ericsson.com`). STMicroelectronics `stmicroelectronics.eightfold.ai` answers 403 to curl on both PCSX and the older v2 API since 2026-12-11; run `/api/pcsx/search` from inside the browser page (no lister in `check.py` yet) | `GET /api/pcsx/search?domain={domain}&query=...&start=0&sort_by=relevance` with a `Referer: https://{host}/careers?...` header; detail `/api/pcsx/position_details?position_id={id}&domain={domain}&hl=en`; public URL `/careers/job/{id}`. Microsoft rate-limits hard: on 2026-11-05 it answered 429 about every third call at 6 s spacing, and 12 s spacing with a 90 s back-off on 429 worked; on 2026-11-13 it answered 429 about every second call even at 12–15 s (17 429s in one lane), and the automated sweep failed on it, as it did on Qualcomm. Qualcomm answered 429 on page 2 and recovered after about 15 minutes; on 2026-11-09 14–15 s spacing worked with one 429. Ignore Microsoft postings whose only match is the boilerplate "formal validation of security invariants"; `Coq`, `Isabelle`, `Lean` and `F*` match hundreds of unrelated Microsoft jobs. |
| Jibe | AMD `careers.amd.com/api/jobs?keywords=formal&limit=100`; JHU APL `careers.jhuapl.edu/api/jobs?keywords=...` | Full descriptions. AMD pay is in `tags2`/`tags3`. |
| TalentBrew | Arm (org 33099, careers.arm.com), Synopsys (org 44408, careers.synopsys.com) | `GET /search-jobs/results?...&Keywords=formal&RecordsPerPage=100&SearchType=5` with `X-Requested-With: XMLHttpRequest`. Since 2026-11-09 the short form returns an empty `results` string; send the full parameter set (ActiveFacetID, Distance, OrganizationIds, SearchResultsModuleName, …) copied from the page. On 2026-11-13 the full form worked with `RecordsPerPage=100` and `CurrentPage` paging. Arm's ACL2 role only showed up for `theorem` or `ACL2`; both return 0 since it closed. Closed jobs 404 (Arm) or redirect home (Synopsys). Arm has reused a job ID for an unrelated role, so check the title. |
| Apple | `https://jobs.apple.com/en-us/search?search=%22formal%20verification%22&sort=newest&page=N` | Parse `window.__staticRouterHydrationData`; pay is in `postingFooters`. |
| Google | `https://www.google.com/about/careers/applications/jobs/results?q=...` | Grep `jobs/results/{id}-{slug}`. Unquoted `theorem proving`, `proof assistant` and `verified code` find DeepMind roles. `formal verification` returns mostly TPU/SoC hardware. |
| Amazon | `https://www.amazon.jobs/en/search.json?base_query=...&result_limit=100&sort=recent`. Since 2026-12-26 posting pages redirect to `https://atoz.amazon/en-us/jobs/job/{id}` (public; `curl --compressed`): closed ones say "Sorry, the job you're looking for is not available", and `check.py board` reports every Amazon role as CHECK | Best queries: `automated reasoning`, `formal methods`, `"formal verification"` (hardware), `Isabelle`, `Dafny`, `Lean theorem`, `neuro-symbolic`, `Zelkova`. Pay is only on the HTML page. Many twin requisitions share the same text under different IDs. |
| IBM | `POST https://www-api.ibm.com/search/api/v2` (appId `careers`, scope `careers2`) | Posting pages sit behind a bot challenge; the search API returns the full text. |
| Oracle Recruiting Cloud | Oracle OCI `eeho.fa.us2.oraclecloud.com/...recruitingCEJobRequisitions` (site `CX_45001`); onsemi `hctz.fa.us2.oraclecloud.com` (site `CX_1001`, since 2026-11-18); Texas Instruments `edbz.fa.us2.oraclecloud.com` (site `CX`), DTU `efzu.fa.em2.oraclecloud.com` (site `CX_1`) and SDU `fa-eosd-saasfaprod1.fa.ocs.oraclecloud.com` (site `CX_1001`), since 2026-11-22; a null `ExternalPostedStartDate` in the detail means the requisition was unposted, even if its page still shows Apply; SDU (site `CX_1001`); JPMorganChase `jpmc.fa.oraclecloud.com` (site `CX_1001`); University of Alberta `iaejup.fa.ocs.oraclecloud.com` | OCI: `keyword="formal methods"` returns more reqs than `TLA+`. JPMC: `Isabelle` or `TLA` isolates the AI Research reqs; `formal verification` is fuzzy. Detail: `recruitingCEJobRequisitionDetails` (`ExternalPostedStartDate`, `ExternalPostedEndDate`). |
| AdaCore | `https://www.adacore.com/api/careers` with `X-Requested-With: XMLHttpRequest` | Postings link to HelloTalent. Since 2026-12-14 curl gets 400 "Request origin is invalid"; read the careers page in the browser. |
| Meta | metacareers.com, in a browser | Plain fetches return only the page shell. LinkedIn guest search finds Meta's FV roles; confirm them in the browser pane (2 ASIC FV reqs on 2026-11-02). |
| iCIMS | Riverside Research `careers-riversideresearch.icims.com`, Peraton `careers-peraton.icims.com`, General Dynamics Mission Systems `careers-gdms.icims.com`, Stirling Dynamics `stirlingdynamics-jobs-expleo.icims.com` | No lister in `check.py` yet; read the posting page. |
| Avature | Siemens `jobs.siemens.com/.../SearchJobs/{query}` | Pages of 6 via `folderOffset`; Siemens, Bloomberg and Two Sigma take `?search=`, not `?keyword=`. |

### Academic sources

| Source | How |
|---|---|
| TYPES-announce | `https://lists.seas.upenn.edu/pipermail/types-announce/{year}/date.html`. Links are wrapped in urldefense. **The single best academic source.** |
| Rocq Discourse jobs | `https://discourse.rocq-prover.org/c/announcements/jobs/26.json` (subcategory 26, hidden from `/categories.json`); topics via `/t/{id}.json`. Since November 2026 some job posts land in the parent Announcements category (8) instead, so read that too (WSU's PhD, ITU's 3197). |
| ILLC open positions | `https://www.illc.uva.nl/NewsandEvents/News/Positions/`. Logic/FM jobs with explicit deadlines. |
| Logic List | `https://resources.illc.uva.nl/LogicList/` (`newsitem.php?id=N`, jobs prefixed "CfA:"). |
| jobs.ac.uk | `https://www.jobs.ac.uk/search/?keywords=...&pageSize=100`. Rebuilt on 2026-11-30 and working again on 2026-12-03, but keyword search is fuzzy (full-text OR, 25 a page). Better: list by discipline, newest first, `https://www.jobs.ac.uk/search/?activeFacet=academicDisciplineFacet&sortOrder=1&pageSize=25&startIndex={1,26,...}&academicDisciplineFacet%5B0%5D=computer-sciences` (and `mathematics-and-statistics`), then grep the new ads. Queries: `Isabelle`, `formal+verification`, `formalisation`, `Lean+4`, `verification+PhD`. Ads appear the same day. |
| Inria | `https://jobs.inria.fr/public/classic/en/offres` lists every offer on one page; the keyword parameter is ignored, so filter titles locally. |
| EPFL, TU Delft (SuccessFactors) | `https://careers.epfl.ch/search/?q=...&searchResultView=LIST` (same for `careers.tudelft.nl`). Queries: verification, proof, Lean, Rocq, theorem. |
| AcademicTransfer (NL) | `https://www.academictransfer.com/en/jobs/?q=proof%20assistant` |
| AAR newsletter | Latest issue linked from `https://aarinc.org/` (13 job ads in September 2026). |
| Terence Tao's blog | Carries AI-plus-Lean academic adverts (found the EPFL numerical-analysis postdoc). |
| MathJobs | `https://www.mathjobs.org/jobs?action=joblist&id=fulltext:{query}` (fetch with `--compressed`; `proof assistant` matches every "assistant professor", so use `Lean`, `theorem proving`, `formalization`) | Faculty and postdoc ads in AI for maths and formal reasoning (Alberta, CMU ICARM, CU Boulder in November 2026). |
| Varbi (Swedish universities) | `https://{uu,lu,kth,su,umu}.varbi.com/en/` (links are `what:job/jobID:`; chalmers and gu are 404) | Job lists for Uppsala, Lund and KTH; found the Uppsala numerical-verification postdoc. |
| Interfolio | `https://logic.interfolio.com/dossier-api/positions/{id}` | Returns `is_open` without a browser, for JS-only Interfolio postings. |
| Columbia | `https://academic.careers.columbia.edu/` | Replaced `academicjobs.columbia.edu` (no DNS since 2026-11-02). Angular; curl gets a Cloudflare 403, the browser works. Each result's `legacy_position_id` is its Interfolio id, which the Interfolio row above checks. |
| Institute pages | ISTA group pages, MPI-SWS research careers | Standing PhD and postdoc calls that never reach the lists. |
| IACR jobs board | `https://iacr.org/jobs/` (one page) | Cryptography posts, some asking for formal verification. The best new academic source on 2026-11-05 (found CWI's PhD). |
| ReachMee (Chalmers) | `web103.reachmee.com/ext/I003/304/main?site=5&lang=UK&validator=a72aeedd63ec10de71e46f8d91d0d57c` | The list returned 404 on 2026-11-09 without the `validator` parameter; with it, a plain GET works again (2026-11-13). Posting URLs work too. |
| Institut Mines-Télécom | Recruitee API (see the ATS table) | Télécom Paris's FM engineer, AI-for-FV engineer and correct-by-construction agentic AI postdoc on 2026-11-18. |
| CISPA | `https://career.cispa.de/jobs` (two pages) | The Cremers group's standing PhD and postdoc call. |
| IT University of Copenhagen | `https://en.itu.dk/About-ITU/Vacancies` (HR-Manager links, `cid=119`) | Patrick Bahr's PL group (the MAVERIC PhD). |
| EAPLS vacancies | `https://eapls.org/jobs/vacancies/` | Low volume. |
| Academic Jobs Online | Full RSS `https://academicjobsonline.org/ajo?joblist-0-0-0-----rss--` (about 300 items; grep locally) | RDF: parse `<item[^>]*>`; descriptions are short, so grep titles. Its keyword-search URL returns 410. |
| ETH Zurich | `jobs.ethz.ch/?lang=en` (all posts on one page; the term parameter is ignored) | Grep titles. |
| KU Leuven | `kuleuven.be/personeel/jobsite/jobs/staff?lang=en&page=N` and `/phd?lang=en`, in the browser (`page` is zero-based) | curl gets an empty shell; its search API is POST-only. |
| CEA (INSTN) | `https://instn.cea.fr/wp-json/wp/v2/these?per_page=100&page=N` and `/post-doctorat` | WordPress REST API: the whole PhD and postdoc catalogue with `content` and lab codes, no browser. Many postdoc topics are evergreen (re-dated in bulk). |
| Cambridge | `https://www.cam.ac.uk/jobs/term/research` (server-rendered; refs prefixed `NR` are Computer Science and Technology), postings at `jobs.cam.ac.uk/job/{id}` | The `search_api_views_fulltext` page needs JS since 2026-12-11. |
| University of Birmingham | Oracle Recruiting Cloud `edzz.fa.em3.oraclecloud.com`, site `CX_6001` (`recruitingCEJobRequisitionDetails` works with curl) | Also on jobs.ac.uk. |
| UCL | `ucl.ac.uk/about/work-at-ucl/search-jobs/details?jobId=N` in the browser (Cloudflare to curl) | The jobs.ac.uk copies carry the same text and deadline. |
| SuccessFactors RSS | `https://careers.nus.edu.sg/services/rss/job/?locale=en_GB&keywords=(formal)` | Works for NUS, EPFL, TU Delft, Fraunhofer and CSIRO (`/services/rss/job/?locale=en_US&keywords=(…)`). MIT Lincoln Laboratory uses `careers.ll.mit.edu/search/?q=formal+methods&searchResultView=LIST`. |
| French thesis platform | `https://app.doctorat.gouv.fr/api/propositions-these?page=N&size=100&sortField=dateMiseEnLigne&sortDirection=DESC` | Every open thesis in France (397 on 2026-12-26) as JSON with full text; records at `/proposition?id=N`. Read `financementTypes` and `profilRechercheAnglais`: many are only for École Polytechnique or ENS students. |
| French public service | `https://choisirleservicepublic.gouv.fr/nos-offres/filtres/mot-cles/{query}/` | Plain curl. Found ANSSI's formal methods expert; also carries CNRS offers. Loose search. |
| CNRS | `https://emploi.cnrs.fr/Offres/CDD/{ref}/Default.aspx?lang=EN` and `/Offres/Doctorant/{ref}/...` | Not searched as a whole yet. LIPN posts smart-contract verification roles with short deadlines. |
| Aalto CS jobs list | `https://list.aalto.fi/pipermail/job-offers-cs/{yyyy-Month}/date.html` | Theoretical computer science posts. |
| Jobbnorge | `https://publicapi.jobbnorge.no/v2/jobs` | All Norwegian public jobs, titles and summaries; `q` is ignored. |

### Discovery sources

| Source | How | Notes |
|---|---|---|
| LinkedIn guest search | `https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search?keywords=...&location=Worldwide&start=0` | No login. 429 after ~3 quick pages; wait 8–10 s between pages. Each call returns 10 cards, so step `start` by 10. `f_TPR=r1209600` limits to the last 14 days; descriptions come from `jobs-guest/jobs/api/jobPosting/{id}` (52 searches and 71 descriptions at 9–10 s drew no 429 on 2026-11-13). Stops at 100 results a query. Use exact phrases: `formal verification`, `formal methods`, `theorem proving`, `formal methods researcher` (15/15 relevant). Quotes are ignored on single tokens, so `Lean`, `Lean 4`, `Coq`, `Rocq`, `Isabelle`, `Dafny`, `TLA+` and `proof engineer` are noise. |
| Getro VC boards | `https://{board}/jobs?q=formal%20verification`, then parse `__NEXT_DATA__`. Since 2026-11-05 curl gets 403 without a browser User-Agent; with one it works again (2026-11-22). | Working boards: jobs.accel.com, jobs.generalcatalyst.com, jobs.khoslaventures.com, jobs.electriccapital.com, careers.rainfall.com, jobs.luxcapital.com, jobs.dcvc.com, jobs.8vc.com, jobs.solana.com (found Rain on 2026-11-18), and since 2026-11-22 jobs.thrivecap.com (found Neuralink), jobs.insightpartners.com, jobs.multicoin.capital, jobs.dragonfly.xyz, jobs.variant.fund, jobs.foundationcapital.com and jobs.menlovc.com. Found Pramaana, Bedrock Robotics, Mistral. |
| aisafety.com/jobs | WebFetch in chunks (~227k chars) | Found Resolution's Lean Engineer. |
| 80,000 Hours job board | `jobs.80000hours.org/?query=formal%20verification` in the browser (JS-only); `&jobPk=` exposes the employer's apply link | Found Sequent and Cogent Security on 2026-11-13. |
| HN Who is hiring | `curl https://hn.algolia.com/api/v1/items/{story_id}` and grep locally | Algolia keyword search is too fuzzy. Find the story id with `search_by_date?tags=story,author_whoishiring`. |
| Mercor / Alignerr | `work.mercor.com/jobs/list_{id}` (`"status":"active"`, and `disableApplications` must be false), `alignerr.com/jobs/{uuid}` (`isActive`); search with `alignerr.com/api/jobs?search=…` | Contract AI-training gigs; see scope calls. Alignerr's ~160 active Lean pages are city and retitled copies of a few listings. |
| CLEARSY | `POST https://clearsy.nos-recrutements.fr/api/job/list` with `{"page":N,"size":10}`; `GET /api/job/{id}` | Reads the board without a browser. Several roles are posted once per city. |
| Lean Zulip archive | `https://leanprover-community.github.io/archive/stream/284757-job-postings/index.html` | **Stale since 2026-02-28.** Still a good roster of employers to add to the watchlist. |
| Consider VC boards | a16z, Lightspeed, Sequoia, Kleiner, Felicis, Bessemer, Contrary, GV: `?titlePrefix=formal` in the browser | The search API needs a CSRF token; use the UI. jobs.a16z.com is server-rendered, so curl reads its ld+json. Lightspeed's "verification engineer" titles found Texas Instruments on 2026-11-22. |
| freehire.me | `https://freehire.me/jobs?q=...&page=N` (HTML; titles in `aria-label="Title at Company"`); `/api/v1/go/{slug}` redirects to the employer's posting | Aggregator that found ISL, Voyager, NTT DATA AIVista, Xanadu and Correct Designs on 2026-11-30. A lead source only: confirm on the employer's ATS. |
| YC company job pages | `https://www.ycombinator.com/companies/{slug}/jobs` (JSON in `data-page`) | Work without login, unlike Work at a Startup. Found Autoresearch (S26). |
| MediaTek | tRPC `job.getJobs` with curl and a cookie jar, input `{locales:"en_US", page:1, jobQueryInfo:{keywords:[...], relation:"AND"}, filters:{}, sortBy:"publishedDate", order:"DESC", limit:100}` | Postings render in the browser after a few seconds; curl gets a 307. |
| SmartRecruiters, all employers | `https://jobs.smartrecruiters.com/sr-jobs/search?keyword=...&limit=100` | Loose matching, and only the first 100 results per query. Almost nothing new on 2026-12-26. |
| The [Jobs API](https://thejobsapi.com/) | Optional `python3 scripts/check.py us-feed --json leads.json` scans titles and descriptions in a free daily feed of 500 US postings. No key needed. | Discovery only. Bare Lean hits need proof context. Check the employer page before adding a lead to the audit list. |
| ATS board scan | Public directory of about 9,900 boards at `https://datahub.io/lastroundai-hiring-data/lastroundai-hiring-data/ats-directory`: fetch each Greenhouse, Ashby and Lever board's API and grep the job text case-insensitively | The best source of new employers on 2026-12-26 (about 20 of them, almost all nice-to-have roles). 9,250 boards take under 20 minutes; Greenhouse needs `?content=true` and answers 429 above 4 workers. Much noise from "formal verification" in the V&V sense. |

## Keyword filters

Grep job descriptions, not titles. This regex works across ATS dumps:

```
\bLean ?4\b|\bLean\b|\bCoq\b|\bRocq\b|Isabelle|formal verification|formal method|theorem prov|proof assistant|autoformali|formal proof|formal math|mathlib|\bDafny\b|\bVerus\b|TLA\+|JasperGold|VC Formal|SymbiYosys|ACL2|Frama-C|SPARK|\bAtelier B\b
```

Then read the context. "Lean" hits lean manufacturing and "lean team", "SMT"
hits surface-mount technology, and "Cedar" hits Cedar Rapids. For hardware,
title filters (`Formal`, `Theorem`, `Equivalence`, `LEC`) plus counting
"formal" in the body (three or more mentions triggers a manual look) catch
mis-titled roles such as Cadence's "Software Engineer II" on Conformal LEC.

## Watchlist

The watchlist lives in [`scripts/watchlist.yml`](../scripts/watchlist.yml),
where `scripts/check.py watchlist` reads it. Each employer is listed with its ATS and slug, or
with `ats: manual` and a note on how to check it by hand. It includes
employers with nothing open that have posted Lean, Rocq or FV roles in the
past year. Add every employer a run discovers.

On 2026-10-27, the in-scope roles were spread like this:

- Several each at Harmonic, Pramaana Labs, Astera Labs, Axiomise, LUBIS EDA,
  AWS and Microsoft.
- The most hardware roles at NVIDIA, about 13, and 2–10 each at Apple, Arm,
  AMD, Qualcomm, Intel, SiFive, Samsung, Synopsys, Cadence, Marvell and IBM.

## Dead ends and blocked sources

Skip these, or handle them differently, next time.

- **Blocked or JS-only:**
  - metacareers.com: needs a browser.
  - tesla.com: 403.
  - IBM posting pages: bot challenge, but the search API works.
  - Interfolio: use the Chronicle mirror.
  - findaphd, academicpositions and Imperial jobs: 403.
  - EURAXESS ignores its keyword parameter.
  - Welcome to the Jungle: no anonymous search.
  - YC Work at a Startup, Wellfound and Indeed: 406, 404 and 403.
- **Behind anti-harvest gates** (needs a subscribed human): the Isabelle users
  list, coq-club and the Agda list.
- **Lean Zulip `#job postings`:** the public archive stopped on 2026-02-28 and
  the live API needs login. **The biggest gap in coverage.** Ask someone with a
  Zulip account to export the stream.
- **No signal this run:** web3.career tag pages, cryptocurrencyjobs.co,
  cryptojobslist, useweb3 (defunct), EuroProofNet jobs (stale since May 2025),
  ocaml.org/jobs, and the HN October 2026 thread.
- **No signal on 2026-11-02:**
  - Getro boards: 12 queries across 8 boards found only roles already on the
    board or FV as a nice-to-have, which the 2026-11-02 rule now includes, so
    search them again. Getro renders only the first 20 results, and its
    search API answers 406, so use narrow keywords.
  - aisafety.com/jobs: its FV roles were all on the board already.
  - Rail, automotive and defence: Siemens, Alstom, Hitachi Rail, Volvo,
    Zenseact, Peraton Labs, GrammaTech, JPL and NASA.
  - French and German firms: OCamlPro, AbsInt and Hensoldt.
  - Quant firms: HRT, DRW, Optiver, IMC, Jump, Tower, Two Sigma, Citadel and
    Bloomberg. FV is at most a bonus bullet there. The nice-to-have rule now
    includes those roles (Jump's Bristol verification engineer was added on
    2026-11-02), so read these boards again next run.
  - Teams with nothing open: Tarides, zkSecurity, Formal Land, Nomadic Labs,
    Reilabs and Bluerock. Ethereum Foundation's board is empty. Lean FRO has no
    jobs page.
- **Unreachable on 2026-11-02:**
  - Kestrel (connection refused again).
  - Informal Systems (server error in a browser).
  - Brevis (its careers link points to a missing Ashby board).
  - Ceva (`ceva-ip.com` doesn't resolve).
  - Columbia's `academicjobs.columbia.edu` doesn't resolve. It carries a Lean
    postdoc on agentic AI verification; check it by hand.
- **On 2026-11-05:**
  - Blocked or JS-only: Citadel 403, Two Sigma (TLS failure), Cognichip's
    Octopyd API 403, AdaCore's `/api/careers` now 400 to curl (read it in the
    browser), KU Leuven and DTU (JS-only), cra.org/ads 403, CNRS emploi and TU
    Wien (search only by submitting a form), DAMO Academy's API 403,
    ByteDance's 405.
  - Still unreachable: Kestrel (timeout), Ceva (DNS), Columbia's PeopleAdmin
    host (no A record), Siemens EDA's Avature search (timeout).
  - No FV today, so don't search them again soon: xAI, Poolside, Reflection
    AI, Thinking Machines, Magic, Cursor, Cognition, Imbue, Shield AI, Zoox,
    Skydio, Wayve, Databricks, Cloudflare, Stripe, SambaNova, d-Matrix,
    Cerebras, Quadric, Axelera AI, PsiQuantum, IonQ, PQShield, Consensys,
    Matter Labs, Aztec Labs, Offchain Labs, Uniswap Labs, Leidos, Northrop
    Grumman, Boeing and MITRE (V&V in the systems-engineering sense only).
  - The quant firms (HRT, DRW, Optiver, IMC, Tower, Bloomberg) have no FV in
    any description; they are on the watchlist so the sweep catches a change.
  - Chipstack now redirects to Cadence, which acquired it.
- **On 2026-11-09:**
  - Reachable again: Ceva (`ceva-ip.com/career/`, Comeet) and Kestrel (careers page says "Coming soon…").
  - Still unreachable: Columbia's PeopleAdmin host (no DNS), Qualitest's careers site (expired TLS certificate), rand.org (403).
  - NXP's Workday tenant was down for maintenance all day, so NXP was neither swept nor re-checked.
  - No FV today: Hashberg, GLAIVE, Entropy42, Proofinity (parked), Oraclizer, Portofino, Paradigm, Eigen Labs, TTTech (TTTech Auto is now Trustmotion, on NXP's Workday), Ferrous Systems (its January post is 404), QEDIT, Predictable Machines, Tarides, Reilabs, Informal Systems, IOG.
  - The HN November thread (story 50338728) had one FV hit, ChainSecurity, already on the board.
  - Recruiter posts (Spectrum IT, Mulya, PERSOL, Actalent) name no client; they are leads, never candidates.
  - LinkedIn: `proof assistant` returns paralegal jobs; `theorem proving` and `formally verified` match loosely.
  - Getro files acquired companies under the old name (Chronosphere = Palo Alto Networks, Swiftkey = Microsoft, Instana = IBM).
- **On 2026-11-13:**
  - The automated sweep failed on Microsoft and Qualcomm (429) and on NXP (Workday maintenance, again all day). Microsoft and Qualcomm finished by hand at 13–15 s spacing; NXP was neither swept nor re-checked.
  - Still blocked: Qualitest (expired certificate; the browser refuses it too), Siemens EDA's Avature search (timeout), academicjobs.com and scholarshipdb.net (403), Cognichip's job API (403 "authorized domains only"; read posting pages in the browser), Qubika (Cloudflare on 5 of 11 postings), YC Work at a Startup (blank without login), Wellfound (404), Zellic's Notion job subpages (do not render).
  - No FV today: about 90 Ashby, Greenhouse and Lever boards probed by lane 4 (among them MongoDB, PingCAP, CockroachLabs, Ripple, Coinbase, Cantina, Cerebras, Cohere, Scale AI, JetBrains, Thinking Machines), Groq, NextSilicon, StarkWare, SRI, Boeing (its El Segundo DV pair has no FV), UNSW Trustworthy Systems, ETH PLF, Radboud, Twente, TU/e, ILLC, the Logic List, cstheory-jobs, DBWorld (stale since 2021).
  - FV companies with no careers page: Asymptotic, Axiomat, Proofcraft, CE Labs, Atlas Computing, Hodge Labs, Grothendieck Labs, Pi Squared, Tau Ceti, Project Numina, Corca.
  - Rosters: ARIA Safeguarded AI lists only TA1.1 teams (TA2 and TA3 Phase 2 were cancelled in November 2025); DARPA expMath's teams are university-led, PROVERS names only BAE FAST Labs. FLoC 2026's sponsors add only Ndea.
  - The keyword sweep's four biggest groups are pure noise: Anduril (134, Lean manufacturing), Code Metal (37, company blurb), Relativity Space (18) and Zipline (10). CertiK, Harmonic and Pramaana match only on their company blurb.
  - URL de-duplication misses earlier candidates that run files cite only by requisition ID or title (36 of the 566 sweep leads). Match requisition IDs too.
  - The HN November thread had 28 new top-level comments since 2026-11-09, none FV.
- **On 2026-11-18:**
  - The automated sweep failed on Microsoft and Qualcomm (429) and NXP (Workday maintenance for the fourth run in a row). Microsoft's search by hand still returned 429 on every second call at 13–14 s spacing; "formal equivalence", "proof assistant", "Lean theorem prover" and "F* verification" were not run.
  - Blocked: YC Work at a Startup (406), Wellfound (404), startup.jobs and jobfluent (403), jobs.a16zcrypto.com and jobs.radical.vc (no DNS), jobs.indexventures.com (TLS name mismatch), jobs.amplifypartners.com (404), the DVCon proceedings site (Cloudflare), Veriest, IMDEA Software and jobs.acm.org (403), Jobbnorge search (404), Varbi's liu, oru, mdu, bth, his and lnu subdomains (404), Rigorous Engineering (no DNS), Verilean (403), Kestrel (timeout), ceva-ip.com (no DNS; use Comeet).
  - No FV today: TII, L3Harris, Ledger, Boundless, Tweag, o1Labs, Quantstamp, Validas, QBay Logic, Vertical Compute, Alpinum, Applied Intuition, Nuro, Kodiak, Waabi, Wayve, Pure Storage, Saronic, Lumai, Salience Labs, Datadog, Elastic, Temporal, Mysten Labs, Principia Labs, Cognichip, General Diffusion, Serokell, Tarides, Sigil Logic, zkSecurity. Alignerr's new Lean titles are retitled copies of FV-007's gig.
  - Rosters: CAV, FMCAD, POPL and CPP sponsors add only QBay Logic, Toyota, Futurewei, ahrefs, Materialize, ANSSI and Basis; DARPA AIQ names only Kitware; MATHBAC and CLARA have no performers yet.
  - De-duplication: 129 of the 674 sweep leads not on the board by URL were triaged earlier, cited by requisition ID in run files or folded into board entries' notes (whose URLs end with a full stop). Ashby's `jobUrl` can differ in case from the URL in a run file. Match requisition IDs, strip trailing punctuation, and compare URLs case-insensitively.
  - AMD's "This posting is for an existing vacancy" is on all 74 of its formal results, so only "Multiple openings" marks a PERM ad. AMD's pay is sometimes in `tags5`/`tags6` rather than `tags2`/`tags3`; read the page.
- **On 2026-11-22:**
  - The sweep failed on Microsoft (429) and NXP (Workday maintenance, the fifth run in a row). Microsoft's four skipped queries ran by hand and found nothing new beyond PD roles with formal equivalence.
  - Blocked: careers.inl.gov (Cloudflare check), applykite.com (Cloudflare), Smart-Silicon and Axiado (403), DFKI (403), tesla.com (403), Hashberg (403), Kestrel (timeout); Verilean's domain is for sale; Sandia's search API needs an `x-origin` header (the browser works).
  - No FV today: Mannarino, CS GROUP, Kearfott, GTRI's other roles, Antmicro, Guardsquare, Radiant, RobCo, Canonical, Yugabyte, Convex, Polygon Labs, XTX, Kraken, Ritual, OP Labs, Espresso, Fuel, Horizen Labs, Lemurian Labs, Diode, Credo, Charles River Analytics, ORNL, Unlikely AI, Symbolica, DFINITY, Chipright, Aedvices, Verilab; no careers page: Agnisys, Breker, Defacto, Arteris, Aldec, Sigasi, Silimate, Silogy, Excellicon, Morph Labs, Safe Intelligence, LatticeFlow, Benchify, GenLang, Imiron, Logos AI, Concordium, Anoma, TIER IV, Taalas, SCI Semiconductor, OXMIQ, HyperAccel, EUCLYD, Agentrys, Hiveware, Kandou, Akeana, Ventana.
  - Rosters: DVCon Europe 2026 exhibitors gave Pure Silicon Solutions and Chipmind; DVCon India's are mostly services firms with no reachable FV postings; FMCAD 2026's new company authors are MERCE and TIER IV; dvcon-china.org has no DNS.
  - Request shapes: IBM's search API needs a `multi_match` phrase query (`simple_query_string` returns 0); AdaCore's API wants `Referer: https://www.adacore.com/careers`.
  - Pages the checker can't settle but JSON APIs can: Ericsson and Infineon (PCSX `position_details` 404 = closed), Interfolio (`is_open`), CLEARSY (`/api/job/{id}`), iCIMS (`?in_iframe=1`), Oracle (a null `ExternalPostedStartDate` = unposted).
- **On 2026-11-30:**
  - The sweep failed on Microsoft (429), NXP (`nxp.wd3` maintenance, the sixth run in a row) and Blockstream (its Ashby board was removed; blockstream.com/careers still links the dead postings). NXP's tenant answers on `nxp.myworkdayjobs.com`, which the watchlist and FV-340 to FV-344 now use.
  - Blocked or broken: jobs.ac.uk search (site rebuilt), Cambridge jobs (rebuilt), HU Berlin pages (Anubis proof-of-work; the browser clears it on its own, curl doesn't), careers.inl.gov (interactive Cloudflare check for one lane, loaded for another), micro1 (login wall), Pure Silicon Solutions (403 to curl; the browser works), LinkedIn (429 on about 30% of pages at 9 s), Ashby's posting API (403 to Python's default User-Agent; curl works).
  - No FV today: Semgrep, Nous Research, Q-CTRL, Paxos, BitGo, Fireblocks, Anchorage, Chainguard, Neo4j, PlanetScale, MotherDuck, Restate, Commonware, Lightspark, Socket, Oxa, fly.io, Apollo Research, FAR AI, UK AISI, TensorWave, AfterQuery, JUXT, Gapfruit, DornerWorks, General Matter; no careers page: Quint, Pragma Research, AxiomCode, Symbolic Software, Aretta AI, Astrio Labs, Alpha Squared Labs, Pud.dev, Sequel, caliperforge, Giolit Labs, Midas (POPL 2027 sponsor). Two Six's new formal methods role was already 404. Rivos's Lever board is gone.
  - Rosters: POPL 2027 sponsors add only Midas, CPP 2027 adds pereq (Cryspen's new name), ARIA's TA2 cybersecurity blue teams add PentenAmio.
  - The Ceva Belgrade lead (Comeet 67.476) has no formal content; dropped.
- **On 2026-12-03:**
  - **Workday 429 on every tenant the sweep queried**, then again hours later; the board re-check left 40 Workday roles as CHECK. Tenants the sweep hadn't touched (Blue Origin, Silicon Labs, Semtech) answered at 7–12 s spacing, and NVIDIA served Cloudflare challenges to curl. Posting pages load in a browser, which settled the rest. `check.py watchlist` should space Workday calls (≥8 s) and stop on the first 429 rather than try every tenant. On Workday's loosely matching search pages, a rare term finds FV roles far better than "formal verification": "theorem" isolates RTX BBN's roles, and "méthodes formelles" was the only query that found Thales' formal methods engineer and internship.
  - Blocked: careers.rtx.com, adzuna, jobleads and phdfinder (403), Kestrel (timeout), Mercor's explore page (403), micro1's req/company links (login; jobs.micro1.ai is public), 80,000 Hours (browser site approval). LinkedIn answered 429 on most pages even at 9–15 s.
  - No FV today: about 50 newly probed employers, among them Reliable Robotics, Merlin Labs, Hedera, Ava Labs, Periodic Labs, Gensyn, VSORA, Rigetti, Factory, Replit, Sourcegraph, Liquid AI, Physical Intelligence, Snorkel, Nomic Foundation, Five Rings, Squarepoint, Aleph Alpha, Isomorphic Labs, Glean; no careers page or ATS: Prove & Run, Diffblue, XMOS, Rapita, Foretellix, Immunant, Irreducible, Parity, OtterSec, Dedaub, TigerBeetle, Well-Typed, Kernkonzept, Secure-IC, Caspia and others in the 2026-12-03 run file.
  - Rosters: seL4 Summit 2026 adds Colias Group, SafeShark, Trusted Science & Technology, Neutrality, Critical Systems Labs and RTI (no FV postings); NFM 2026 lists no affiliations; Lean Together 2026 is JS-only.
  - Method notes: Arm's `Keywords=formal` search misses roles, so search `verification` and grep the pages; Microsoft PCSX pages past `count` are wasted calls; Google retitles roles under the same ID (FV-479); amazon.jobs returns nothing for "TLA+"; AMD's single-job Jibe endpoint is 404 (use the search, which returns full text).
  - Weekday AI's Lean 4 contracts are micro1's postings (same titles, rate and text); OpenTrain AI and Crossing Hurdles syndicate them too. Lockheed's "AI Vantage" lead does not exist.
- **On 2026-12-07:**
  - Workday answered 429 to the watchlist sweep and the board re-check on every tenant again, but an hour later single CXS detail calls at 10 s spacing settled all 86 Workday board roles, and NVIDIA's search worked at 9 s spacing. Microsoft's PCSX API answered 429 on its first call; its browser search page worked at 10 s spacing.
  - tesla.com loads in the browser pane (curl still gets 403); Tesla's APAC roles are on MokaHR. Realtek's and Alibaba's boards are browser-only.
  - Blocked: MathWorks careers (Akamai 403, browser too), careers.inl.gov (Cloudflare), cs.ox.ac.uk vacancies (no listings in the HTML; use jobs.ac.uk or CoreHR), LinkedIn (429 on about half the pages).
  - No FV today: Asymmetric Research, National Laboratory of the Rockies (formerly NREL; its FV intern is gone), Signal, Apollo GraphQL, Workers IO, Simantic, Veria Labs, TU/e; no careers page: h5i, OKcontract, Nyx Foundation, QEDGen, Machina iO, Theoretical Electricity, Forall R&D, Free & Fair, Netie.AI, Verifiable Labs, Random Labs. Resonate HQ joined Replit. Atlas Computing is now Atlas Ignota (Greenhouse `atlasignotacareers`).
  - Rosters: FM 2026 sponsors add Noeon Research; TACAS 2027 sponsors not yet published.
- **On 2026-12-11:**
  - Workday answered 429 to the sweep on 25 tenants and to most single calls 30 minutes later. **New:** its browser pages on the wd1, wd3 and wd5 hosts now serve a Cloudflare "Security Check" once the IP is rate-limited, so the browser is no longer a fallback. Only `nxp.myworkdayjobs.com` and `fico.wd1` loaded. Not searched this run: Cadence, Samsung US, Micron, Cisco, Microchip, Altera, HPE, RTX BBN, Thales, Airbus, Blue Origin, Silicon Labs, Semtech, Sierra Nevada, GE Aerospace, JPL, GlobalFoundries, Axis, Ciena, Draper, Aerospace Corp, RAND, Palo Alto Networks, Boeing, Lattice, Booz Allen, NLR, U Miami. Run Workday first in the next run, before anything else touches it.
  - New endpoints: Alibaba's `/position/search`, Realtek's `GetFilterList`, BAE's Phenom widgets call, Tesla's `/cua-api/apps/careers/state` and `/cua-api/careers/job/{id}` (Akamai blocks after about 30 quick calls), Sandia's `microsites.dejobs.org/sandia-jobs/data/{GUID}.json`. The JOIN public API now answers 404 (YosysHQ, Ubitium); the company pages work. ServiceNow left SmartRecruiters for careers.servicenow.com (JBR requisitions; browser only, search ignored). CISPA fails Python's TLS; curl works. Ricursive Intelligence's Ashby slug has a space (`Ricursive%20Intelligence`).
  - Blocked: MathWorks (Akamai), JPMorganChase (WAF4SaaS block and an Oracle outage page), jobs.siemens.com and Kestrel (timeout), Safran (403), lockheedmartinjobs search (moved), Hailo, Panmnesia, Sondrel, Xsight (Cloudflare or 403), INL (Cloudflare), Microsoft PCSX (429; its browser search page worked), gu.se vacancy URLs (404), mpi-sp.org/jobs, Saarland, Innsbruck and Edinburgh vacancy URLs (404). The YC directory search needs an API key from the page, so it was not used.
  - No FV today: Majestic Labs, Ambiq, Tensordyne, Extropic, Fab2, Alice & Bob, IQM, Together AI, Zyphra, Lila Sciences, Factory, Warp, Qodo, Gauntlet, Provable, Symbiotic, Eclipse, Huawei Canada (its LLM FM role is gone), Noeon Research; no careers page: Intrinsic Technologies, Lexifina, Moores Lab AI, Functorial, InduByte, Lampson, Nectry, CratonOS, Tuple Technologies. Formal's 2026-12-08 Series A is agent access control.
  - Rosters: DVCon's new exhibitors have no FV roles; ETAPS 2027 sponsors are AWS and Axiom Math (iFM is now iFS); ICFP 2026 adds Nectry; the TLA+ Community Event adds Aneo; POPL/CPP 2027 authors add Nokia Bell Labs; YC F26/P26 adds Topos (Swarmageddon).
  - Strativ's theorem-proving FV role is a recruiter post for an unnamed "frontier AI startup", not ChipAgents; the VU Amsterdam Isabelle page is a 2021 ad. Drop both leads.
- **On 2026-12-14:**
  - Workday answered 429 to the sweep on all 30 tenants it queried, and to 46 of 64 board roles an hour later; a pass of single calls at 15 s spacing, 20 minutes after that, settled more. Microsoft's PCSX search answered 429 after its first page (6 tries over 18 minutes), but `position_details` at 21 s spacing drew none. Qualcomm's sweep answered 429.
  - Google "Job not found" pages also render a sidebar of search results, so "Minimum qualifications" can appear on a closed posting's page. Settle Google closures on the "Job not found" text (in the browser, `document.body.innerText`), not on the qualifications block. One lane reported FV-061 live this way; it is closed.
  - amazon.jobs redirects curl without a browser User-Agent to atoz; with one, live postings return 200 and closed ones 404. AMD's `/api/jobs/{id}` returns 404 even for live jobs; decide from the keyword search.
  - Endpoints: ServiceNow's `careers.servicenow.com/sitemap.xml` lists all 927 requisitions (the list page ignores paging and search); careers.inl.gov loads without a Cloudflare check, and its Oracle REST search (site `CX_1`) works from the page; Gothenburg's vacancies link to ReachMee `I005/1035` (site 7), which curl reads; NUS posting pages answer 302 to curl, but the SuccessFactors RSS (`keywords=(formal)`, `(Mathur)`) is plain XML.
  - Blocked: AdaCore's API (400), Kestrel (timeout), Sequent (no response), MathWorks (Akamai), DOU (Cloudflare), southampton.ac.uk (403), LinkedIn (429 for 30 minutes, then about half the calls).
  - No FV today: Reka, Cartesia, H Company, Relace, Greptile, CodeRabbit, Endor Labs, Theori, depthfirst, Irregular, Haize Labs, Goodfire, Vercel, Fastly, Luminal, Consensys, Starknet Foundation, Plasma AI, LIMS, XCENA, Qubika, L&T Technology Services; no ATS: Blaize, Andes, Ampere, Expedera, untyped.ai, Lanyon AI; about 600 GitHub organisations with Lean, Rocq, Isabelle, Dafny, TLA+, Verus or SymbiYosys repositories gave nothing new with a careers page.
  - Rosters: TACAS 2027 papers (notification 2026-12-22), DVCon US 2027 papers (2027-01-14) and CAV 2027 sponsors are not out yet. The Getro board jobs.ascend.vc found Athanor.
  - Tesla's four DV leads of 2026-12-11 are live but have no formal content; Qubika's LinkedIn lead has no FV posting; INL's two formal methods roles are gone; Tenstorrent's "LinkedIn-only" Bengaluru FV role is on Greenhouse (5145059007).
- **On 2026-12-21:**
  - Workday answered 429 to the sweep on all 30 tenants (the fourth run in a row) and to 44 of 70 board roles an hour later; a pass of single `check.py board --only` calls at 20 s spacing, with 60 s after each 429, settled 26 more. Lanes that searched one tenant at 10–15 s (NVIDIA, Cadence, Samsung, Marvell, Broadcom, Micron, ADI, CMU) got answers until their first burst of detail calls.
  - **Every `*.icims.com` host failed DNS** in curl and the browser (GDMS, Rambus, Peraton, Riverside Research, SRI, Stirling, MaxLinear). AMD's Jibe and JHU APL timed out all day. Mercor now serves Cloudflare to curl; use the browser.
  - Endpoints: LayerZero moved to Ashby `layerzerolabs`; Gothenburg's ReachMee `I005/1035` needs `validator=9b89bead79bb7258ad55c8d75228e5b7`; Umeå's scholarship postdocs are on `umustipendie.varbi.com`, not `umu`; GreetingHR `/o/{id}` now needs `-L` (or `/ko/o/{id}`); Leibniz AI uses Dover's `jobs.dover.com/{client}/{uuid}` pages over the same API; Academic Jobs Online's RSS is gzip-compressed (`curl --compressed`); jobs.ac.uk stalled after about 100 fetches at 1 s spacing, 3 s works; Alibaba's `/position/search` needs the `_csrf` from the getUser call's URL (`performance.getEntriesByType('resource')`).
  - Blocked: MathWorks (Akamai), Indeed (bot check), galilei.com, lean-lang.org and Kestrel (timeouts).
  - No FV today: Forward Networks, Tattvam AI, BoolSi, ThisWay, MLabs, Verse, Spice AI, Spiral, NuevoSono (device V&V), LayerZero, SpaceX, IBM (only the two known reqs), DeepMind, AdaCore, Xanadu, Codasip, zeroRISC, Bronco, Majestic; no careers page: GarryLabs, Gimle Labs, DarcStar, TenX Semi, CleverLang, Tacit Research, Lean Client, ThirdKey.AI.
  - Rosters: ARIA TA2 cyber performers are all triaged; FormaliSE 2027 adds KBR (NASA Ames) and ZGC Lab. TACAS 2027 papers, DVCon US 2027 papers, CAV 2027 sponsors, the Lean Together 2027 schedule and ICSE 2027 SEIP are not out yet.
  - De-duplication: `triaged.md` built from URLs alone missed IDs cited only in run-file tables or board notes (Apple, onsemi, Alibaba). Grep requisition IDs across `docs/search-runs/` and `data/*.yml` too.
- **On 2026-12-26:**
  - **Workday** was queried on its own, one tenant at a time at 20 s spacing, reading only the first 20 results per query and only postings from about the last 18 days that no earlier run cites. Semtech, Ambarella, Sierra Nevada Corporation, Samsung US, Cadence, SiFive, Marvell and NXP answered in full; Intel answered in part; NVIDIA, Blue Origin, Silicon Labs, RTX BBN, Thales, Airbus, GE Aerospace, NASA JPL, HPE and Analog Devices answered 429. Not reached: Cisco, Broadcom, Micron, GlobalFoundries, Altera, Microchip Technology, Axis Communications, Ciena, Draper, The Aerospace Corporation, RAND, Palo Alto Networks, Boeing, Lattice Semiconductor, Booz Allen Hamilton, National Laboratory of the Rockies (NLR), University of Miami, FICO and KBR.
  - AMD's Jibe and JHU APL timed out again (second run in a row), and every `*.icims.com` host still fails DNS. Qualcomm's PCSX answered the sweep but gave a lane 403; its browser page works. Microsoft's search answered 429 about every second call at 20 s; `position_details` drew none.
  - Blocked or down: Formal and Talmenta (Gem 503), JPMorganChase (outage page), BAE's widgets call (403), adum.fr (redirect loop), Kestrel not retried. MathWorks and Siemens answer curl again.
  - CLEARSY's job pages answer 200 even when the job is gone; only `GET /api/job/{id}` tells. AheadComputing's new URLs answer 200 for any slug.
  - No FV today: IBM, Arm (nothing new that is core), Tesla, DeepMind, AdaCore, ServiceNow, Bosch, AFRY, Inria (118 offers), CEA (573), Huawei Canada, LLNL, Majestic, secunet, TypeSafe AI, XPENG. "No FV today" ages fast: Datadog, Cloudflare, Kodiak, Applied Intuition, Saronic and Alice & Bob now have matches, so sweep such boards rather than drop them.
  - Rosters: TACAS 2027's accepted papers are still not out; POPL and CPP 2027 authors add only Standard Chartered, Adobe Research and FuriosaAI; CAV 2027 sponsors are AWS, NVIDIA, Datadog, TNO-ESI and VERSEN; Lean Together 2027 (15 to 19 February) has no schedule yet.
  - LinkedIn: `"JasperGold"`, `"VC Formal"`, `"autoformalization"` and `"machine-checked proofs"` return only noise.
  - Do not de-duplicate by URL alone: titles cited without a link in older run files (NTT DATA AIVista, CommonAI) looked new.
- **On 2026-12-28:**
  - Holiday lull: TYPES-announce's last post was 2026-12-23, and jobs.ac.uk, Inria, ETH, Academic Jobs Online and the AAR newsletter had nothing FV since about 2026-12-20.
  - Workday: the board re-check left 83 roles at 429; single `check.py board --only` calls at 20 s (60 s after a 429) settled 60, and a second pass at 30 s (90 s) settled 9 more. Broadcom, GlobalFoundries, HPE, Marvell, Microchip, RTX BBN and Semtech still answered 429. Lattice's CXS served curl a "Security Check" page; its public job page loaded in the browser.
  - Still down: AMD and JHU APL's Jibe (third run in a row), every `*.icims.com` host (no DNS), Gem (503, so Formal), IACR jobs (Cloudflare 521). Workable's public search answered 429 after two queries. Vercel-hosted startup pages time out to curl (TrustInSoft, Cajal, Kestrel, Common Prefix, Athanor, Millennium Research); try the browser.
  - New endpoints: ByteDance (`/api/v1/csrf/token`, then `POST /api/v1/search/job/posts` with `x-csrf-token`; full text for China and international postings), Tencent (`careers.tencent.com/tencentcareer/api/post/Query` and `ByPostId`, plain curl), UST (`www.ust.com/services/job-search` and `/services/job-detail?id=` with `isOpen`), NanoXplore (`wp-json/wp/v2/job`), Xanadu's HiBob board (`GET /api/job-ad` with header `companyIdentifier: xanadu`), Jane Street (`janestreet.com/jobs/main.json`), MediaTek posting pages (curl with a cookie jar; a made-up ID returns 500), doctorat.gouv (`/api/propositions-these/proposition?id=N`). STMicroelectronics' PCSX wants `domain=stmicroelectronics.com`. Sandia's dejobs `is_posted` is false on live postings too, so it does not mean closed.
  - Jobbnorge's API `summary` stops after about 100 characters, so read promising CS titles in the browser (found NTNU and Stavanger). TYPES-announce archives by year (`/2026/date.html`).
  - The checker read Cisco FV-717's "We are not accepting new applications" page as open, and took WSU FV-622's "deadline passed" from an unrelated Discourse topic. Skim pages it marks open.
  - Keyword regex noise: `\bLean\b` (705 hits) and case-insensitive `SPARK` (Apache Spark, 468) swamp ATS scans. Match `SPARK` case-sensitively or as `SPARK Ada`, and require `Lean 4`, `Lean prover` or `Mathlib` in bulk scans.
  - No FV today: Intel JR0288981, KBR, Code Metal's new roles, 138 YC company pages, 17 Getro boards, 110 Rippling boards (Common Crawl slugs), about 365 guessed ATS slugs, Ghost, Celestia (no board), Alt Research (no careers page); no careers page: SubLang, NoCompiler, Souk, TYTO Labs, Commutator IO, Quantlam, Active Group. TACAS 2027 accepted papers and the Lean Together 2027 schedule are still not out.
- **Google DeepMind's Greenhouse board is gone (404).** DeepMind roles are now
  only on Google Careers.
- **The HN "Who is hiring" thread** appears around 15:00–16:00 UTC on the
  first weekday of the month. A run earlier that day has to come back for it.
- **`site:` filters are ignored by the search tool.** Query ATS APIs directly
  instead.

## Scope calls

How borderline cases were sorted on 2026-10-27. These follow the README scope.
Reuse them so triage stays consistent.

- **Include nice-to-have FV.** A role counts when the posting names formal
  verification, formal methods or a proof tool in its duties or among its
  preferred, desired or bonus qualifications, even if the rest of the job is
  general DV, SWE, ML, cryptography or protocol work. Say in `notes` that FV
  is a nice-to-have. On 2026-11-02 the maintainer asked for this more
  permissive rule. It replaces the 2026-10-27 rule, which skipped these
  roles (OpenAI chip design, Anthropic RL, Oracle OCI TLA+, most crypto
  auditor roles).
- **Fold** twin requisitions of the same role into one entry with several
  locations (Jane Street London/NY, Cognichip, Velaura, AWS twin reqs).
- **Skip** academic posts closing within about a week of the run; they will
  have closed by the time readers see them.
- **Include** contract AI-training gigs (Mercor, Alignerr), management roles
  on FV teams, roles that build tooling *for* FV, posts evidenced only by a
  mailing-list message, and faculty calls. These were "your call" on
  2026-10-27 and the maintainer took all of them, so recommend them from now
  on. Keep "your call" for kinds of borderline case not listed here.
- **Skip** duplicate requisitions, posts closing within about a week, stale
  pages, and roles where FV is incidental: named only in the company blurb or
  a team description, not in the job's duties or qualifications. A
  nice-to-have bullet is not incidental (see above). The maintainer dropped
  every "recommended skip" on 2026-10-27, which confirms the other rules.
- **Hardware FV is in scope.** It dominates by volume, so the search caps it
  at 5 roles per employer: the board's open hardware roles plus the run's
  additions. Count by parent company (Amazon Leo and Annapurna Labs are both
  Amazon). Record the rest as counts with the search that finds them. The
  maintainer raised the cap from about 3 to 5 on 2026-11-02.
- **Open-application entries** stay only while the employer's page still
  invites applications. Empty boards (Imandra's Workable, Cryspen's JOIN)
  mean archive.
- **Over the cap means counted, not listed.** The cap covers roles found on
  employers' own sites as well as in the sweep. Give over-the-cap roles IDs
  in the audit list so the maintainer can pull one in. To fill an employer
  up to the cap, prefer core FV roles, then locations and levels the board
  doesn't have yet, and fold twin requisitions into one entry.
- **Evergreen postings** (Prover's 2023 rail role, Huawei Dresden's 2023
  intern ad) are live but old. Flag the first-published date in `notes`.
- **Core or nice-to-have** (used to split the audit list from 2026-11-05):
  core when FV, formal methods or a proof tool is in the duties or the
  required qualifications, even as one DV bullet; nice-to-have when it is
  only preferred or a bonus. FV as one of about five or more alternatives,
  or only as context, goes to "your call".
- **AI for hardware design** roles (AMD's AI-for-RTL roles, FV-173, FV-190)
  are `hardware`, so they count toward the employer's cap.
- **Filling a cap when several lanes found roles:** recommended core first,
  then recommended nice-to-have, then "your call"; within each, prefer
  locations and levels the board doesn't have.
- **Reposted or re-dated postings** keep their first `posted` date (Systerel,
  2026-11-05).
- **A freed cap slot is a material change.** When a re-check archives an
  employer's hardware role, the strongest role an earlier run held back only
  for the cap becomes eligible again (Apple, Arm and Microsoft on 2026-11-13).
- **Labour-certification (PERM) postings** ("Multiple openings", "existing
  vacancy", "various unanticipated locations") go to "your call", however
  strong (Apple and Samsung on 2026-11-05, AMD on 2026-11-13).
- **A repost of an archived role** (same SmartRecruiters uuid, new ID) is
  restores the archived entry with its ID, new URL and title (Bosch FV-249
  and FV-250, approved 2026-11-13).

## Categories and tags

Every entry needs a `category`; CONTRIBUTING.md defines the values. How the
2026-10-27 run assigned them:

- `hardware`: RTL and SoC formal (SVA, JasperGold, VC Formal, equivalence
  checking), and theorem proving about ISAs and microarchitecture (Arm's ACL2
  role).
- `software`: program verification, automated reasoning, verified compilers
  and crypto libraries, and industry labs (AWS, MSR, Galois) and government
  labs (Sandia, JHU APL, RTX BBN).
- `ai-for-proof`: the product is AI that writes or checks proofs, or
  autoformalization (Harmonic, Axiom, DeepMind's Lean role, Pramaana, Math
  Inc, Mathlib Initiative, and the Lean training-data gigs).
- `academic`: university and research-institute posts (PhD, postdoc, faculty,
  research engineer at EPFL, Inria).
- `cryptocurrency`: blockchain, smart contracts and ZK (CertiK, Runtime
  Verification, Veridise). Cryptography that is not about blockchains stays in
  `software`.

Every candidate also needs an `fv_focus` tier (`core`, `mixed` or
`peripheral`), which the board's default "Most relevant" order sorts by.
[`docs/fv-focus.md`](fv-focus.md) says how to choose one. It follows from the
core / nice-to-have split in the scope calls: core-FV candidates are `core`
when FV is the job and `mixed` when it is one part of a broader job, and
nice-to-have candidates are `peripheral`. Put the tier and the posting line it
rests on in every candidate row.

How the 2026-12-14 review of the 35 roles left unclassified settled the hard
cases:

- Unreadable duties (Workday 429, JS-only pages) are not a reason to leave a
  role unclassified. Use the qualifications, the title and the run file's
  evidence: an FV title made Intel, SiFive and RTX BBN `core`, and required FV
  methodology made Microchip, Altera and GlobalFoundries `mixed`.
- Open applications at FV companies (Runtime Verification, &Truth, pereq,
  Theorem) are `core`, like Math Inc and Cajal before them.
- Broad calls that name verification among a few areas (MPI-SWS postdocs) are
  `mixed`; calls where it is one of many (Northeastern faculty) are
  `peripheral`.
- Adjacent roles without FV duties (Topos's CatColab RSE, Mercor's
  mathematician network, a design role that only asks for familiarity with
  formal) are `peripheral`.
- Postings with no FV content at all (two compiler roles from the scaffold)
  were archived, not classified.

Tag `big-company` on big tech, the major chip, EDA and aerospace groups, and
their subsidiaries (roughly 5,000 staff or more). On 2026-10-27: Airbus,
Amazon/AWS (including Annapurna and Leo), AMD, Apple, Arm, Cadence, Google
(including DeepMind and Waymo), IBM, Intel, Marvell, Microsoft, Mobileye,
NVIDIA, Qualcomm, RTX BBN, Samsung, Snowflake, Synopsys and Thales. The
2026-11-05 run added Oracle, NXP, HPE, Bosch, Analog Devices, Cisco, Micron,
GlobalFoundries, Altera, Broadcom, AFRY and ServiceNow, and the maintainer added
Anthropic, OpenAI and Anduril. The 2026-11-09 run added Microchip, Renesas,
Infineon, General Dynamics Mission Systems, JPMorganChase and Axis
Communications (about 5,000 staff, the borderline). The 2026-11-13 run added
STMicroelectronics, Ciena, Ericsson, Palo Alto Networks and BAE Systems. The 2026-12-07 run proposes Tesla, Realtek and Alibaba; the 2026-12-11 run proposes Zoox (an Amazon subsidiary). Not tagged: Draper, Athanor, DEEPX, Arteris, Careerflow.ai, Rebellions, Semidynamics,
Positron AI, Codasip, OLIX, Fidus Systems, Cirrus Logic, Ceva,
Neurophos, Baya Systems, Architect Labs and Stirling Dynamics, and also not: Jane
Street (about 3,000 staff), Astera Labs, SiFive, Tenstorrent, Mistral,
Imagination, Graphcore, Codasip, Mirafra, Riverlane, and the national labs and
universities.

## Ideas for the next run

- **Teach `check.py board` the JSON sources it still leaves as CHECK:** Eightfold
  PCSX `position_details` for Ericsson and Infineon (404 = closed), Interfolio's
  `is_open`, CLEARSY's job API, iCIMS `?in_iframe=1`, Oracle Recruiting Cloud
  (null `ExternalPostedStartDate` = unposted), Recruitee's `status`, and the
  `wd5.myworkdaysite.com/recruiting/...` URL form (Microchip).
- **Extend `check.py watchlist`** to the TalentBrew (Arm, Synopsys), Apple, Google and
  IBM search pages, and give Microsoft and Qualcomm a slower schedule (13–15 s,
  with a 90 s back-off).
- **Add listers** for the sources still read by hand: iCIMS, Avature (Siemens,
  Sandisk), SuccessFactors (EPFL, TU Delft, MIT Lincoln Laboratory), SmartRecruiters
  (Bosch, Renesas, AFRY, ServiceNow, LLNL), PageUp (Imagination), Oracle Recruiting
  Cloud (OCI, onsemi, Texas Instruments), Comeet (Ceva), Rippling, Gem, Recruitee,
  Factorial (Openchip), Paycor (Ayar Labs), the Eightfold v2 API (STMicroelectronics),
  CLEARSY and LinkedIn guest search.
- **NXP (FV-340 to FV-344):** settled on 2026-11-30: the same tenant answers on
  `nxp.myworkdayjobs.com`. Point `check.py` at that host if it still uses `wd3`.
- **Blockstream (FV-247):** its Ashby board was removed on 2026-11-30. Find the new
  board or archive the role.
- **Follow up these leads:** Ceva's Senior Digital Verification Engineer – AI
  (Belgrade, Comeet 67.476, not read), Idaho National Laboratory's two formal methods
  roles (behind Cloudflare), the University of Missouri's formally verified AI
  hardware PhD (aggregator only), Tenstorrent's and Qubika's LinkedIn-only FV roles,
  L&T Semiconductor, Spectrum IT's Oxfordshire pair, Weekday AI's formal mathematics
  contract (recruiter for an unnamed AI lab), HCLTech's Bengaluru SoC DV role, and
  and Aarhus GSNS's February 2027 call (open; its project list completes about two
  weeks before the 2027-02-01 deadline). CEA-List's 2027 PhD topics had no formal
  methods yet on 2026-12-03. Still open: Strativ's theorem-proving FV role (likely
  ChipAgents; not on its board) and Weekday AI's JasperGold and CBMC roles in India.
  Siemens Graz's role is not on jobs.siemens.com (dropped 2026-12-07). New on
  2026-12-07: MathWorks' Automatic Code Verification role (29781, Akamai-blocked),
  Enflame's AI/GPU DV role and Iravan Technologies' FV lead (LinkedIn only), and
  Noeon Research's careers.
- **New on 2026-12-11:** the Gothenburg (Josef Urban) theorem-proving researcher post (gu.se 404), Cisco's Formal Design Engineer Lead and Arteris' hardware security researcher (LinkedIn only), Intel JR0288981, Broadcom R028151, Analog Devices R269762, NVIDIA JR2030845 and SiFive R-101353 (Workday 429), Tesla DV roles 250581, 267653, 285088 and 281127, and ServiceNow's new careers site.
- **New on 2026-12-14:** search the Workday tenants first in the next run (none was searched this run); swap candidates Cisco 2031692 and Tenstorrent 5145059007 (core FV at employers whose board roles are nice-to-have); NUS FOCS Lab (Mathur) posts; AdaCore in the browser; Acrab's IC Verification Engineer (text not in the HTML); Axiōma Search's London "frontier AI chip design" founding engineer (recruiter, client unnamed); the TACAS 2027 and DVCon US 2027 author lists once published.
- **New on 2026-12-21:** Galilei Labs (London, verified code generation in Lean and Rocq; galilei.com timed out), Talmenta's Lean 4 theorem-proving AI engineer (Indeed only), KBR's Workday tenant (not searched properly), Intel JR0288981 (fills Intel's freed slot once read), Siemens EDA's Noida RTL coverage formal role (foundit only), Weekday AI's Hyderabad FV engineer (recruiter), the about 20 Oracle Core Infrastructure twin reqs to fold into FV-350 to FV-353 and FV-683, and the unread Apple and Imagination search hits.
- **New on 2026-12-26:** teach `check.py`'s `amazon()` the atoz.amazon pages; search the CNRS portal; scan Rippling, Personio, Teamtailor and Recruitee boards in bulk (only about 50 of 197 Rippling slugs were tried); read AI for Math Fund project pages; recheck TACAS 2027 and Aarhus GSNS in mid-January; re-check CLEARSY's four roles; Workday leads Intel JR0288981 and Blue Origin R74829; UST Noida, XPENG Kuala Lumpur and China Techenergy (LinkedIn or Liepin only).
- **New on 2026-12-28:** UST's core "Formal Verification Engineer" in Penang (LinkedIn 4505568544, not yet in UST's API); Move Silicon (Milan, LinkedIn only); Microsoft's `Verus` and `model checking` queries; Workable employers; Personio, Recruitee and Teamtailor bulk scans (Common Crawl failed for them); TACAS 2027 papers and the Lean Together 2027 schedule in mid-January.
- **Kry10 (FV-183):** its careers page lists only a Project Manager, though the
  PDF still loads; the maintainer decides.

- **On 2026-12-26 (partial):** the watchlist returned 915 matches; 36 automated boards failed (34 HTTP 429, two HTTP 503). The manual watchlist and older untriaged hits were not exhaustively inspected. The run audit was reconstructed from retained observations after the raw scratch files were lost; do not treat it as a complete sweep. New useful sources: Millennium Research individual careers pages have JobPosting JSON-LD with datePosted; MIT QPAI exposes public detail JSON at `qp.mit.edu/api/position-content/{slug}`; Galilei careers now invites applications from FV experts; Aretta AI has an Ashby board. See the run file for source limitations and the proposed Google FV-172 replacement.

## Run log

| Date | Run by | Candidates | Recommended | Added to the board | Run file |
|---|---|---|---|---|---|
| 2026-10-27 | pedrotst | 149 | 100 (+25 your call) | 125 (all recommended and your call; 2 archived) | [2026-10-27](search-runs/2026-10-27.md) |
| 2026-11-02 | pedrotst | 73 | 25 (+17 your call, 12 over the cap) | 61 (all recommended and your call, 17 filling the new cap of 5, 2 under the nice-to-have rule; 1 archived) | [2026-11-02](search-runs/2026-11-02.md) |
| 2026-11-05 | pedrotst | 297 | 179: 88 core FV, 91 FV as a nice-to-have (+43 your call, 51 over the cap) | 179 (all recommended; FV-213 to FV-391) | [2026-11-05](search-runs/2026-11-05.md) |
| 2026-11-09 | pedrotst | 116 (57 + 27 your call + 23 over the cap + 9 skip) | 57: 37 core FV, 20 FV as a nice-to-have (+27 your call, 23 over the cap) | 57 (all recommended; FV-392 to FV-448) | [2026-11-09](search-runs/2026-11-09.md) |
| 2026-11-13 | pedrotst | 114 (58 + 33 your call + 23 skip; over-the-cap roles counted) | 58: 40 core FV, 18 FV as a nice-to-have (+33 your call) | 58 (all recommended; FV-451 to FV-506, and FV-249 and FV-250 restored) | [2026-11-13](search-runs/2026-11-13.md) |
| 2026-11-18 | pedrotst | 97 (49 + 22 your call + 26 skip; over-the-cap roles counted) | 49: 35 core FV, 14 FV as a nice-to-have (+22 your call) | 49 (all recommended; FV-507 to FV-552, FV-192 and FV-228 restored, one folded into FV-351) | [2026-11-18](search-runs/2026-11-18.md) |
| 2026-11-22 | pedrotst | 70 (34 + 25 your call + 11 skip; over-the-cap roles counted) | 34: 27 core FV, 7 FV as a nice-to-have (+25 your call) | 34 (all recommended, in one PR with the re-check; FV-555 to FV-583, and FV-104, FV-172, FV-213, FV-225 and FV-266 restored) | [2026-11-22](search-runs/2026-11-22.md) |
| 2026-11-28 | pedrotst | 250 read of 579 untriaged sweep matches (watchlist triage only) | 15: 9 core FV, 6 FV as a nice-to-have (+5 your call) | 15 (FV-584 to FV-597, and FV-226 restored) | [2026-11-28](search-runs/2026-11-28.md) |
| 2026-11-30 | pedrotst | 43 (19 + 11 your call + 13 skip rows; over-the-cap roles counted) | 19: 12 core FV, 7 FV as a nice-to-have (+11 your call) | 30 (all recommended and your call; FV-598 to FV-624, and FV-060, FV-477 and FV-490 restored) | [2026-11-30](search-runs/2026-11-30.md) |
| 2026-12-03 | pedrotst | 58 (32 + 26 your call; skips and over-the-cap roles counted) | 32: 25 core FV, 7 FV as a nice-to-have (+26 your call) | 32 (all recommended, in one PR with the re-check; FV-625 to FV-654, and FV-018 and FV-265 restored) | [2026-12-03](search-runs/2026-12-03.md) |
| 2026-12-07 | pedrotst | 44 (16 + 9 your call + 19 over the cap; skips counted) | 16: 13 core FV, 3 FV as a nice-to-have (+9 your call) | 16 (all recommended, in one PR with the re-check; FV-655 to FV-670) | [2026-12-07](search-runs/2026-12-07.md) |
| 2026-12-11 | pedrotst | 90 (24 + 22 your call + 44 over the cap; skips counted) | 24: 20 core FV, 4 FV as a nice-to-have (+22 your call) | 24 (all recommended; FV-671 to FV-694) | [2026-12-11](search-runs/2026-12-11.md) |
| 2026-12-14 | pedrotst | 26 (14 + 12 your call; skips and over-the-cap roles counted) | 14: 11 core FV, 3 FV as a nice-to-have (+12 your call); 8 refill cap slots freed by the same day's re-check | 14 (all recommended, in one PR with the re-check; FV-695 to FV-707, and FV-315 restored) | [2026-12-14](search-runs/2026-12-14.md) |
| 2026-12-21 | pedrotst | 47 (28 + 19 your call; skips and over-the-cap roles counted) | 28: 17 core, 9 mixed, 2 peripheral (+19 your call) | 28 (all recommended, in one PR with the re-check; FV-708 to FV-735) | [2026-12-21](search-runs/2026-12-21.md) |
| 2026-12-26 | m-ow | 92 (48 + 44 your call; skips and over-the-cap roles counted) | 48: 16 core, 14 mixed, 18 peripheral (+44 your call) | 47 (all recommended, plus SW-22 and AC-07 from your call; FV-736 to FV-781, and FV-115 restored; AI-01, SW-01 and HW-01 are new URLs on FV-087, FV-012 and FV-172) | [2026-12-26](search-runs/2026-12-26.md) |
| 2026-12-26 | thinkthoughts | 35 (29 recommended + 6 your call; 2 over cap separately; partial) | 29 | 15 (the 13 recommended that only this run found, plus AC-09 and AC-10 from your call; FV-782 to FV-796). 11 more of the 29 are on the board through the m-ow run of the same day (FV-087, FV-736, FV-748, FV-750, FV-759 to FV-761, FV-770, FV-771, FV-780 and FV-781) | [2026-12-26, partial](search-runs/2026-12-26-thinkthoughts.md) |
| 2026-12-28 | pedrotst | 33 (13 + 9 your call + 11 skip rows; over-the-cap roles counted) | 13: 8 mixed, 5 peripheral (+9 your call); with a full board re-check (17 archived) | 13 (all recommended, in one PR with the re-check; FV-797 to FV-808, and FV-533 restored) | [2026-12-28](search-runs/2026-12-28.md) |
