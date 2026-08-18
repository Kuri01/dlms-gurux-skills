# AMI4 administration source map

All paths are relative to this skill directory. The bundled snapshot contains
50 mirrored upstream pages: 47 pages in the main AMI4 book and 3 in a linked
Quick Start reference branch. `references/docs/SUMMARY.md` is an additional
local navigation file, not a mirrored source page.

Read a page's YAML frontmatter for its exact upstream `source_url` and
`scraped_at` value. Read `references/docs/manifest.json` for machine-readable
parent/child relationships.

## Primary administration routes

| Administration need | Primary source | Related source(s) |
| --- | --- | --- |
| Purpose, supported databases, initial admin/template/device/Agent/PAT sequence | `references/docs/README.md` | Quick Start branch |
| Agent settings and visibility | `references/docs/agent/README.md` | Agent group, Agent log, configure Agent |
| Templates and objects to read | `references/docs/device-template/README.md` | Template group, Manufacturer, Device |
| Device communication/security fields | `references/docs/device/README.md` | Actions, group, trace, DeviceLog, KMS |
| Human access | `references/docs/user/README.md` | User group, Roles, Authentications, Security |
| Agent-to-Device routing | `references/docs/device/device-group.md` | `references/docs/agent/agent-group.md` |
| Regular meter reads | `references/docs/schedule/README.md` | Schedule group/log; Tasks are only optional correlation evidence because no Schedule-to-Task link is documented |
| Reports and aggregates | `references/docs/report.md` | `references/docs/subtotal.md` |
| Event automation | Trigger, Workflow, Script pages | Gateway for Identify script use |
| Diagnostics | Tasks, Status, branch logs/actions/errors | Statistic, System log, REST statistic |

## Main book hierarchy and paths

- Gurux.DLMS.AMI4 — `references/docs/README.md`
  - Agent — `references/docs/agent/README.md`
    - Agent group — `references/docs/agent/agent-group.md`
    - Agent log — `references/docs/agent/agent-log.md`
    - Download and configure the agent — `references/docs/agent/download-and-configure-the-agent.md`
  - Configuration — `references/docs/configuration/README.md`
    - Authentications — `references/docs/configuration/authentications.md`
    - Block — `references/docs/configuration/block.md`
    - Component — `references/docs/configuration/component.md`
    - Cron — `references/docs/configuration/cron.md`
    - Installable agents — `references/docs/configuration/installable-agents.md`
    - Key Management — `references/docs/configuration/key-management.md`
    - Language — `references/docs/configuration/language.md`
    - Maintenance — `references/docs/configuration/maintenance.md`
    - Manufacturer — `references/docs/configuration/manufacturer.md`
    - Module — `references/docs/configuration/module.md`
    - Performance — `references/docs/configuration/performance.md`
    - Roles — `references/docs/configuration/roles.md`
    - Script — `references/docs/configuration/script.md`
    - Security — `references/docs/configuration/security.md`
    - Statistic — `references/docs/configuration/statistic.md`
    - Status — `references/docs/configuration/status.md`
    - System — `references/docs/configuration/system.md`
    - Trigger — `references/docs/configuration/trigger.md`
    - Workflow — `references/docs/configuration/workflow.md`
  - Device — `references/docs/device/README.md`
    - Device actions — `references/docs/device/device-actions.md`
    - Device group — `references/docs/device/device-group.md`
    - Device trace — `references/docs/device/device-trace.md`
    - DeviceLog — `references/docs/device/devicelog.md`
  - Device template — `references/docs/device-template/README.md`
    - Device template group — `references/docs/device-template/device-template-group.md`
  - Extensions — `references/docs/extensions.md`
  - Favorites — `references/docs/favorites.md`
  - Gateway — `references/docs/gateway.md`
  - REST statistic — `references/docs/rest-statistic.md`
  - Report — `references/docs/report.md`
  - Schedule — `references/docs/schedule/README.md`
    - Schedule group — `references/docs/schedule/schedule-group.md`
    - Schedule log — `references/docs/schedule/schedule-log.md`
  - Subtotal — `references/docs/subtotal.md`
  - System log — `references/docs/system-log.md`
  - Tasks — `references/docs/tasks.md`
  - User — `references/docs/user/README.md`
    - User actions — `references/docs/user/user-actions.md`
    - User errors — `references/docs/user/user-errors.md`
    - User group — `references/docs/user/user-group.md`

Linked reference branch, not a main-book child:

- Quick Start — `references/docs/references/quick-start-guide/README.md`
  - MSSQL — `references/docs/references/quick-start-guide/quick-start-guide-for-mssql.md`
  - MySQL — `references/docs/references/quick-start-guide/quick-start-guide-for-mysql.md`

## Claim-to-source lookup

| Claim | Source |
| --- | --- |
| First registered user is admin | `references/docs/README.md` |
| Default Roles are assigned to new users; only needed Roles recommended | `references/docs/configuration/roles.md` |
| New Users start in Default User group | `references/docs/user/user-group.md` |
| External login fields | `references/docs/configuration/authentications.md` |
| Password/account/lockout policy fields | `references/docs/configuration/security.md` |
| PAT creation and selected scopes | `references/docs/README.md` |
| Agent token one-time display/capture and removal behavior | `references/docs/agent/download-and-configure-the-agent.md` |
| Device secrets and key types | `references/docs/configuration/key-management.md` |
| Manufacturer variants and custom-template fallback | `references/docs/configuration/manufacturer.md` |
| Template purpose/GXDLMSDirector import/group visibility | `references/docs/device-template/README.md` |
| Device fields and trace levels | `references/docs/device/README.md` |
| Agent fields, purpose, connected flow | `references/docs/agent/README.md`, configure Agent page |
| Human resource visibility through groups | Agent/Device/Template/Schedule group pages and User group page |
| Unassociated Device groups readable by all Agents | `references/docs/device/device-group.md`, `references/docs/agent/agent-group.md` |
| Schedule expression and examples | `references/docs/schedule/README.md` |
| Report fields/delivery | `references/docs/report.md` |
| Subtotal operations/options | `references/docs/subtotal.md` |
| Trigger → Workflow → Script | corresponding Configuration pages |
| Gateway identification Script/timeout | `references/docs/gateway.md` |
| Log controls and slow REST threshold | `references/docs/configuration/statistic.md` |
| Status/version/modules | `references/docs/configuration/status.md` |
| Clear/remove irreversibility | DeviceLog, User errors, System log, and Tasks pages; REST statistic describes irreversible Clear but names an ambiguous “system errors” target |

## Source limitations to preserve

- Many pages are short field summaries, not complete operating procedures.
- Configuration > Component does not list the actual available components.
- The Role list and permission matrix are not documented.
- Template editing/propagation/versioning are not documented.
- Scheduling time-zone, overlap, retry, and missed-run behavior are not
  documented.
- Script API, sandbox, permissions, concurrency, and retry behavior are not
  documented.
- Key-management storage, master-key, rotation, backup, and audit behavior are
  not documented.
- Quick Start has inconsistent placeholders and development-oriented examples.
- Report and Subtotal source URLs contain `/config/` but they are root book
  children; `/agent-configure` is an Agent child.
- Similar names are distinct: Configuration Statistic, REST statistic, System
  log; Device actions, Device trace, DeviceLog; Schedule, Cron, and
  Trigger/Workflow/Script.
