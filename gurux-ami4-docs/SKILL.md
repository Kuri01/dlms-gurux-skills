---
name: gurux-ami4-docs
description: >-
  Navigate and interpret the bundled Gurux.DLMS.AMI4 documentation mirror:
  locate the right page, explain the documentation scope and hierarchy, route
  questions to the relevant Markdown files, summarize what the docs state, and
  preserve source provenance. Use this skill whenever the user asks where the
  AMI4 docs are, which AMI4 document covers a concept, how the docs are
  organized, what the docs say about agents, configuration, devices, schedules,
  users, reports, gateways, or related UI concepts, even when they do not name
  this skill. Do not use it to invent operational procedures, administer an
  AMI4 system, or recommend deployment/security best practices; those
  responsibilities belong to the companion gurux-ami4-admin skill.
compatibility: Requires read access to the bundled Markdown references. Web access is optional and only needed for an explicitly requested freshness check.
---

# Gurux AMI4 documentation navigator

Use this skill as the documentation layer for Gurux.DLMS.AMI4. It contains a
portable snapshot of the upstream documentation plus a catalog that explains
the corpus. Its job is to find, read, relate, and accurately report documented
information—not to turn sparse source material into unverified administration
advice.

## Keep the docs/admin boundary clear

This skill handles documentation work:

- locate a document or source URL;
- explain the documentation tree and coverage;
- identify which pages are relevant to a question;
- summarize, compare, or quote what those pages say;
- point out missing, ambiguous, or conflicting documentation;
- report the snapshot date and verify upstream freshness when requested.

Reserve these tasks for `gurux-ami4-admin` when that skill is available:

- choosing production settings or architecture;
- recommending operational, deployment, security, or maintenance practices;
- converting the docs into a complete runbook;
- troubleshooting a live installation beyond what the docs explicitly state;
- carrying out AMI4 administration.

If a request mixes both concerns, use this skill for the documented facts and
label any operational judgment as outside this skill's scope. You may still
summarize a documented procedure such as “Download and configure the agent” or
the Quick Start guides; do not silently upgrade that procedure into a best
practice.

## Know the bundled sources

Resolve every path relative to this `SKILL.md` file.

- Read `references/catalog.md` first when you need topic routing, corpus
  conventions, or the full branch map.
- Read `references/docs/SUMMARY.md` when the exact upstream book hierarchy is
  the question.
- Read `references/docs/manifest.json` when you need page counts, scrape time,
  source URLs, parent/child relationships, or a machine-readable page lookup.
- Read `references/docs/README.md` for the AMI4 overview and upstream getting
  started material.
- Read only the relevant branch or leaf page for a focused question. The main
  routes are listed below.

The snapshot contains 47 pages from the AMI4 book tree and 3 pages in a linked
Quick Start reference branch. `SUMMARY.md` is a navigation aid, so there are 51
Markdown files but 50 mirrored source pages.

## Route topics before reading

Use the narrowest relevant route:

| Topic | Start with |
| --- | --- |
| AMI4 purpose, databases, initial setup, tokens, REST overview | `references/docs/README.md` |
| Agents, agent groups, logs, agent download/configuration | `references/docs/agent/README.md` |
| Configuration sections and configuration-page index | `references/docs/configuration/README.md` |
| Devices, device groups/actions/traces/logs | `references/docs/device/README.md` |
| Device templates and template groups | `references/docs/device-template/README.md` |
| Schedules, schedule groups, logs | `references/docs/schedule/README.md` |
| Users, user groups/actions/errors | `references/docs/user/README.md` |
| MSSQL or MySQL startup examples | `references/docs/references/quick-start-guide/README.md` |
| Complete tree or an unfamiliar title | `references/catalog.md`, then `references/docs/SUMMARY.md` |

Top-level leaf pages cover Extensions, Favorites, Gateway, REST statistic,
Report, Subtotal, System log, and Tasks. The catalog maps each one to its exact
path.

## Read progressively

1. Classify the request as location, hierarchy, page routing, content lookup,
   comparison, or freshness.
2. Open the catalog or summary only if routing is needed. If the user already
   names a precise topic, start from that branch instead.
3. Read the branch `README.md`, then the smallest set of leaf pages that can
   answer the question. Follow local Markdown links when the source itself
   connects concepts.
4. Inspect each page's YAML frontmatter. `source_url` is the upstream provenance,
   `scraped_at` records snapshot freshness, `kind` distinguishes book pages from
   linked references, and `parent` records local hierarchy where applicable.
5. Search with a case-insensitive text search when titles do not reveal the
   answer. Search Markdown files only; avoid loading the asset directory.
6. Stop once the evidence is sufficient. Reading the whole corpus wastes
   context and makes unrelated fragments easier to mix together.

For example, search from the skill directory with:

```shell
rg -n -i "agent group|role|access" references/docs --glob '*.md'
```

## Answer from evidence

- Lead with the requested answer, not the search process.
- Distinguish a documented statement from your inference. Use phrases such as
  “The AMI4 docs state…” when the distinction matters.
- Prefer concise paraphrase. Quote only a short passage when exact wording is
  important.
- Name the local document paths you consulted and include their `source_url`
  links when provenance is useful to the user.
- If the relevant page is sparse, say so. Do not fill gaps with assumed AMI4
  behavior or general DLMS knowledge.
- Preserve source examples faithfully. You may flag apparent typos, stale
  commands, inconsistent names, or security-sensitive examples, but do not
  silently rewrite them as authoritative guidance.

A useful response shape is:

1. Direct answer or routing recommendation.
2. Brief documented details and any source limitation.
3. `Docs consulted` with the smallest relevant set of local paths and, when
   helpful, upstream links.

Do not force this shape when the user only wants a path or a one-line answer.

## Handle freshness deliberately

The mirror is a dated snapshot, not a promise that the website never changes.
Read `references/docs/manifest.json` for the exact `scraped_at` value. If the
user asks for the latest/current docs or requests verification, open the
relevant page's `source_url`, compare it with the local page, and clearly state
whether the answer comes from the snapshot or the live page. Do not refresh or
overwrite bundled references unless the user explicitly requests that change.

## Account for corpus quirks

- Folder branches use `README.md`; leaf pages use descriptive `.md` filenames.
- Treat `SUMMARY.md` and manifest parent/child relationships as hierarchy truth,
  not URL shape. For example, Report and Subtotal have `/config/` source URLs
  but are root book children, while `/agent-configure` belongs under Agent.
- The Quick Start branch is a body-linked reference, not a child in the main
  AMI4 book tree. Keep that distinction when explaining hierarchy.
- Some upstream pages are extremely short and several retain inconsistent
  capitalization or wording, such as `DeviceLog`.
- The mirror repairs one broken Manufacturer link by routing it to
  `configuration/manufacturer.md`; the local content still records its original
  source URL.
- Examples are historical documentation, not an endorsement that commands,
  images, ports, credentials, or security settings are suitable for production.
- Outgoing external links were not recursively archived. The bundle is the AMI4
  documentation corpus, not a mirror of every external website it mentions.
- Similar names can describe different pages: Configuration Statistic concerns
  logging controls, REST statistic is a view, and System log concerns system
  events and errors. Likewise, device actions, device trace, and DeviceLog are
  separate concepts.
- The Quick Start source contains visible inconsistencies, including MSSQL-named
  placeholders in the MySQL guide. Preserve and flag those quirks rather than
  silently normalizing the examples.

These quirks are reasons to report the sources precisely and avoid presenting
inference as documentation.
