# Gurux.DLMS.AMI4 documentation and skills

This repository contains an offline Markdown mirror of the Gurux.DLMS.AMI4
documentation. The generated documentation preserves the source site's book
hierarchy, includes documentation pages referenced by the book, and stores
images and downloadable attachments locally.

The [`gurux-ami4-docs`](gurux-ami4-docs/SKILL.md) skill packages this corpus as
a portable documentation navigator. It is intentionally limited to finding,
reading, explaining, and citing the docs.

The [`gurux-ami4-admin`](gurux-ami4-admin/SKILL.md) skill is the companion
operating layer. It explains the complete AMI4 component model and provides
documented workflows plus explicitly labeled best practices for templates,
groups, access, fleet onboarding, Agents, schedules, reporting, automation,
security, monitoring, maintenance, and troubleshooting.

## Install the skills

Both skills are standalone. Each skill directory contains its own complete
documentation corpus, so an installed skill does not depend on this
repository's `docs/` directory or on the other skill.

Install both globally for Codex with the
[`skills` CLI](https://github.com/vercel-labs/skills):

```shell
npx skills add Kuri01/dlms-gurux-skills \
  --skill gurux-ami4-docs \
  --skill gurux-ami4-admin \
  --agent codex \
  --global \
  --yes
```

To install only one, keep just its `--skill` option. Omit `--global` for a
project-local installation, or omit both `--agent codex` and `--yes` to choose
the target agent interactively.

Prebuilt standalone archives are also available as
[`gurux-ami4-docs.skill`](dist/gurux-ami4-docs.skill) and
[`gurux-ami4-admin.skill`](dist/gurux-ami4-admin.skill).

## Repository structure

```text
docs/gurux-dlms-ami4/  Canonical scraped documentation mirror
gurux-ami4-docs/       Standalone documentation-navigation skill
gurux-ami4-admin/      Standalone AMI4 administration skill
dist/                  Prebuilt standalone skill archives
scripts/               Documentation scraper and validation support
```

The `evals/` directories contain reusable skill evaluations. Generated local
evaluation runs use `*-workspace/` directories and are intentionally ignored.

## Read the mirror

Start reading at [`docs/gurux-dlms-ami4/README.md`](docs/gurux-dlms-ami4/README.md)
or browse the complete tree in
[`docs/gurux-dlms-ami4/SUMMARY.md`](docs/gurux-dlms-ami4/SUMMARY.md).

## Refresh the mirror

Install the Python dependency and make sure `pandoc` is available, then run:

```shell
python3 scripts/scrape_gurux_ami4.py
```

The scraper checks `robots.txt`, uses a descriptive user agent, spaces out
requests, follows each page's immediate Drupal book children, and validates all
generated local Markdown links.
