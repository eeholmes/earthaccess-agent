# AGU 2026 Workflow and Journal

This file is both a short guide to the hackathon workflow and the participant's working journal. The agent maintains the journal under `AGENTS.md`. Preserve this guide and existing entries, and append new milestones; never rewrite the file from scratch.

This is not the final report. The final report is written separately under `reports/`.

## How this works

### Before you start

1. Fork this repository to your GitHub account, or use **Use this template** to create your own copy.
2. Clone your copy and open the folder in Claude Code, ChatGPT Codex, OpenCode, or Pi.
3. Optional: run `./start` to configure the Earthaccess inference connection and launch your agent. In a Codespace, run `./start` in the terminal.
4. Start working on your scientific question. The agent will fill in the journal sections below as the work develops.

### During the hackathon

- Work normally on your Earthdata question.
- The agent records only meaningful milestones: dataset discovery, data access, preparation, processing, analysis, visualization, interpretation, failures, blockers, and human decisions.
- You do not need to write a diary or continuously evaluate the agent.
- Do not record every prompt, response, shell command, or tool call.

### Data and work directories

- Put downloaded or staged NASA data in `data/`. Raw and staged files are ignored by Git.
- After downloading or staging data, update `data/manifest.tsv` with one row per staged file: relative path, size in bytes, modified time in UTC, and optionally a SHA-256. The manifest is tracked; the data files are not.
- Put notebooks, analysis scripts, small figures, and notes in `work/`. Commit the code and small artifacts; large intermediate outputs are ignored by `work/.gitignore`.
- Review `data/manifest.tsv` before committing. It contains only relative paths and file stats; never add credentials, signed URLs, or private filenames.

### At the end

1. Ask the agent to finalize the workflow report. A universal prompt is:

   > Finalize the AGU workflow report and prepare it for submission to the earthaccess-agu26/reports repository.

2. Review the report for accuracy and privacy.
3. Complete the participant assessment questions at the end of the report.
4. Explicitly approve submission.
5. The agent opens a pull request to `earthaccess-agu26/reports`.
6. Share the pull request URL with the organizers if you wish.

The report will be visible to people with access to the central repository. Remove or redact anything you do not want to share before approving. The agent must not submit without explicit approval, and it must not merge the pull request automatically.

Submission uses the GitHub CLI (`gh`). If it is not installed, not signed in, or your account lacks access to the central repository, the agent will explain the issue and give you the report file for manual submission.

### Platform notes

- **Claude Code:** reads `CLAUDE.md`, which imports `AGENTS.md`, and discovers the skill in `.claude/skills/`. Use your installed version's skill mechanism.
- **ChatGPT Codex:** reads `AGENTS.md` and can follow `.agents/skills/workflow-postmortem/SKILL.md` directly.
- **OpenCode:** reads `AGENTS.md` and discovers `.agents/skills/`. Mention `@workflow-postmortem` in a prompt to load the skill.
- **Pi:** reads `AGENTS.md` and discovers `.agents/skills/`. Use `/skill:workflow-postmortem` when skill commands are enabled.

The agents share the same instructions, so the workflow is the same in all four. Skill invocation differs by agent and installed version. If the skill cannot be invoked directly, use the universal prompt above.

Final submission uses `gh` and `git`, which work in PowerShell on Windows and in POSIX shells on macOS and Linux.

## Privacy

Do not record API keys, credentials, tokens, passwords, unnecessary personal information, raw NASA datasets, large data files, or private research data that has not been approved for sharing. Only the approved Markdown report is submitted to the central repository.

---

## Research objective

_Record the scientific question or research objective as soon as it is known._

## Agent and tools

- Claude Code (Sonnet 5.5)
- `earthaccess` 0.18.0 (Python)
- NASA `earthdata-mcp` (hosted CMR MCP server, `https://cmr.earthdata.nasa.gov/mcp/v1`), added at local scope

## Milestones

_Append short, factual entries below. Include only the fields that are relevant._

### YYYY-MM-DD HH:MM — Short milestone title

- **Task:** What the agent was trying to accomplish.
- **Resources:** Relevant datasets, dataset identifiers, NASA services, APIs, tools, and libraries.
- **Outcome:** Successful, partially successful, failed, or blocked.
- **Evidence:** Relevant output, artifact path, result identifier, or other verifiable evidence.
- **Human involvement:** Important participant decisions, corrections, or interventions.

### 2026-12-10 — Configured NASA earthdata-mcp

- **Task:** Add the NASA CMR MCP server to Claude Code for dataset discovery.
- **Resources:** NASA `earthdata-mcp` (CMR), `claude mcp add --transport http`.
- **Outcome:** Successful.
- **Evidence:** `claude mcp list` reports `earthdata-mcp ... ✔ Connected`.
- **Human involvement:** Participant chose the NASA server over the Datalayer and midstac options.

### 2026-12-10 — Virtual Icechunk of PACE chlor_a (3 days, 4 km)

- **Task:** Build a small local virtual Icechunk store of PACE OCI chlorophyll-a from 3 daily 4 km files via `earthaccess.virtualize`.
- **Resources:** `PACE_OCI_L3M_BGC` v3.2 (`C4184125847-OB_CLOUD`), variable `chlor_a`; `earthaccess[virtualizarr]` 1.0.0, `virtualizarr` 2.8.0, `icechunk` 2.4.1 in `~/venvs/pace-virtual`; `ocean-icechunks-skills` (`virtual-icechunk`) as guidance.
- **Outcome:** Successful, after two failed starts. (1) `PACE_OCI_L3M_AOP` has no chlorophyll variable; chlor_a is in the BGC product. (2) Virtualizing all variables of an AOP file stalled for minutes (no `.dmrpp` sidecar, `HDFParser` scanning the chunk index of the 172-band Rrs array); killed. Dropping every variable except `chlor_a`, `lat`, `lon` made the build take ~57 s.
- **Evidence:** `work/build_chla_icechunk.py` committed a local repo (`data/pace_chla_icechunk`, 224 KB, snapshot `3T6PC8FGBG41Q5BH5T40`). `work/check_chla_icechunk.py` reopened it read-only and read a 240x240 off-California subset in 4.1 s: 1451 finite values, range 0.047–1.97.
- **Human involvement:** Participant asked for `earthaccess` virtualizarr + Icechunk, loaded the ocean-icechunks skills, and narrowed the scope to 3 files and one variable (CHL).

### 2026-12-10 — Published the chlor_a virtual Icechunk to Source Cooperative

- **Task:** Write the same 3-day `chlor_a` virtual store to `ocean-icechunks/test-repo` under `pace/`, and read it back from the public URL.
- **Resources:** Source Cooperative (S3-compatible, `data.source.coop`), `icechunk.s3_storage`; temporary credentials from `~/.source-coop` (not recorded here).
- **Outcome:** Successful.
- **Evidence:** Store at `https://data.source.coop/ocean-icechunks/test-repo/pace/icechunk`, snapshot `Z5P24SQMV6YK5PMQRC3G`. `work/check_chla_remote.py` opened it over the public URL (no destination credentials) and read the same 240x240 subset as the local store: 1451 finite values, range 0.047–1.97. The target prefix was empty beforehand.
- **Human involvement:** Participant chose the destination and supplied the credentials file.
