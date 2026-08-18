# Gurux.DLMS.AMI4 documentation catalog

This catalog routes documentation questions to the bundled snapshot under
`docs/`. It describes the corpus; it does not add operational recommendations.

## Snapshot and source

- Upstream root: <https://www.gurux.fi/Gurux.DLMS.AMI4>
- Snapshot metadata: [`docs/manifest.json`](docs/manifest.json)
- Exact navigation tree: [`docs/SUMMARY.md`](docs/SUMMARY.md)
- Mirrored source pages: 50 total (47 AMI4 book pages and 3 linked Quick Start
  reference pages)
- Local navigation aid: 1 additional Markdown file (`SUMMARY.md`)
- Local assets: `docs/assets/`

Use the manifest rather than this prose when exact counts, timestamps, source
URLs, or parent/child relationships must be machine-checked.

## How paths work

Branch pages live in a folder as `README.md`. Leaf pages live beside the branch
page as named Markdown files. Every mirrored source page begins with YAML
frontmatter:

- `title`: human-readable navigation title;
- `source_url`: canonical upstream page;
- `scraped_at`: snapshot timestamp;
- `kind`: `book` or `reference`;
- `parent`: relative local parent path when the page has a parent.

Internal content links were rewritten to local Markdown paths. Follow them when
the upstream text explicitly relates two topics.

## Topic index

| Need | Read first | Then narrow to |
| --- | --- | --- |
| Project purpose, database support, setup overview, access tokens, REST overview | `docs/README.md` | Linked branch page or Quick Start guide |
| Agent concepts | `docs/agent/README.md` | `agent-group.md`, `agent-log.md`, `download-and-configure-the-agent.md` |
| Configuration menu | `docs/configuration/README.md` | The matching file in `configuration/` |
| Authentication and authorization documentation | `docs/configuration/authentications.md`, `docs/configuration/roles.md` | `security.md`, `key-management.md` when relevant |
| General configuration behavior | `docs/configuration/system.md`, `docs/configuration/status.md` | `performance.md`, `maintenance.md`, or `statistic.md` |
| Configurable automation concepts | `docs/configuration/cron.md`, `docs/configuration/script.md` | `trigger.md`, `workflow.md` |
| Device concepts | `docs/device/README.md` | actions, group, trace, or log leaf |
| Device template concepts | `docs/device-template/README.md` | `device-template-group.md` |
| Scheduling | `docs/schedule/README.md` | `schedule-group.md`, `schedule-log.md` |
| User concepts | `docs/user/README.md` | `user-actions.md`, `user-errors.md`, `user-group.md` |
| Reporting and aggregation | `docs/report.md` | `subtotal.md`, then scheduling pages if linked by the question |
| Gateway documentation | `docs/gateway.md` | Device or agent pages only when the question crosses those concepts |
| Logs and statistics | `docs/system-log.md`, `docs/rest-statistic.md` | `configuration/statistic.md` or branch-specific log pages |
| MSSQL/MySQL startup examples | `docs/references/quick-start-guide/README.md` | Matching database guide |
| Complete coverage or unknown title | `docs/SUMMARY.md` | `docs/manifest.json` for structured lookup |

## Full hierarchy

The indentation below represents the upstream Drupal book tree. “Referenced
documentation” is a separate body-linked branch and must not be described as a
main-tree child.

- `Gurux.DLMS.AMI4` — `docs/README.md`
  - `Agent` — `docs/agent/README.md`
    - `Agent group` — `docs/agent/agent-group.md`
    - `Agent log` — `docs/agent/agent-log.md`
    - `Download and configure the agent` — `docs/agent/download-and-configure-the-agent.md`
  - `Configuration` — `docs/configuration/README.md`
    - `Authentications` — `docs/configuration/authentications.md`
    - `Block` — `docs/configuration/block.md`
    - `Component` — `docs/configuration/component.md`
    - `Cron` — `docs/configuration/cron.md`
    - `Installable agents` — `docs/configuration/installable-agents.md`
    - `Key Management` — `docs/configuration/key-management.md`
    - `Language` — `docs/configuration/language.md`
    - `Maintenance` — `docs/configuration/maintenance.md`
    - `Manufacturer` — `docs/configuration/manufacturer.md`
    - `Module` — `docs/configuration/module.md`
    - `Performance` — `docs/configuration/performance.md`
    - `Roles` — `docs/configuration/roles.md`
    - `Script` — `docs/configuration/script.md`
    - `Security` — `docs/configuration/security.md`
    - `Statistic` — `docs/configuration/statistic.md`
    - `Status` — `docs/configuration/status.md`
    - `System` — `docs/configuration/system.md`
    - `Trigger` — `docs/configuration/trigger.md`
    - `Workflow` — `docs/configuration/workflow.md`
  - `Device` — `docs/device/README.md`
    - `Device actions` — `docs/device/device-actions.md`
    - `Device group` — `docs/device/device-group.md`
    - `Device trace` — `docs/device/device-trace.md`
    - `DeviceLog` — `docs/device/devicelog.md`
  - `Device template` — `docs/device-template/README.md`
    - `Device template group` — `docs/device-template/device-template-group.md`
  - `Extensions` — `docs/extensions.md`
  - `Favorites` — `docs/favorites.md`
  - `Gateway` — `docs/gateway.md`
  - `REST statistic` — `docs/rest-statistic.md`
  - `Report` — `docs/report.md`
  - `Schedule` — `docs/schedule/README.md`
    - `Schedule group` — `docs/schedule/schedule-group.md`
    - `Schedule log` — `docs/schedule/schedule-log.md`
  - `Subtotal` — `docs/subtotal.md`
  - `System log` — `docs/system-log.md`
  - `Tasks` — `docs/tasks.md`
  - `User` — `docs/user/README.md`
    - `User actions` — `docs/user/user-actions.md`
    - `User errors` — `docs/user/user-errors.md`
    - `User group` — `docs/user/user-group.md`

Referenced documentation:

- `Quick start guide` — `docs/references/quick-start-guide/README.md`
  - `Quick start guide for MSSQL` — `docs/references/quick-start-guide/quick-start-guide-for-mssql.md`
  - `Quick start guide for MySQL` — `docs/references/quick-start-guide/quick-start-guide-for-mysql.md`

## Known limitations and quirks

- Coverage reflects what was reachable from the AMI4 book tree and its
  documentation references at the snapshot time.
- Some pages contain only a sentence or a short field description. Treat that
  sparseness as a documentation limitation.
- Upstream capitalization and terminology are inconsistent in places. Preserve
  the documented name when identifying a page, and use the local path for an
  unambiguous reference.
- The source had a broken alternate Manufacturer link. The mirror routes it to
  `docs/configuration/manufacturer.md`.
- Quick Start examples may contain historical or inconsistent placeholders and
  product-image versions. Report them as source examples, not current best
  practices.

For live-system advice, architecture choices, production hardening, or a
complete operating procedure, hand off from this documentation layer to the
companion `gurux-ami4-admin` skill.

## Disambiguation notes

- `configuration/statistic.md` describes logging controls;
  `rest-statistic.md` describes the REST-statistics view; `system-log.md`
  describes system events and errors.
- Device actions, device trace, and DeviceLog are separate documentation pages.
- `configuration/cron.md`, the Schedule branch, and the Trigger/Workflow/Script
  pages document distinct concepts despite all relating to automated work.
- The root page mentions Swagger and personal access tokens. `rest-statistic.md`
  is not a REST API reference.
- Source URL shape does not determine hierarchy: Report and Subtotal use
  `/config/` URLs but are main-tree root children, while `/agent-configure`
  belongs below Agent.
