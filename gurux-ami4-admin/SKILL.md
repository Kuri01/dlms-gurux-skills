---
name: gurux-ami4-admin
description: >-
  Explain, design, configure, operate, audit, and troubleshoot
  Gurux.DLMS.AMI4 administration using the bundled Gurux documentation plus
  clearly labeled operational best practices. Use whenever the user asks what
  AMI4 components do, how device templates or manufacturer definitions work,
  how to create or organize devices, how Agent/Device/Device template/Schedule/User
  groups interact, how roles and tokens affect access, how to deploy agents,
  schedules, reports, subtotals, gateways, scripts, triggers, workflows, logs,
  maintenance, or performance settings, or how to manage an AMI4 installation
  safely. Also use for fleet onboarding plans, access models, runbooks,
  production-readiness reviews, and AMI4 troubleshooting. For pure document
  location or hierarchy questions, prefer gurux-ami4-docs.
compatibility: Requires read access to the bundled Markdown references. Live-system changes require a separate AMI4 connection and explicit user authorization. Web access is optional and should be used for requested freshness checks or before relying on version-sensitive deployment examples.
---

# Gurux AMI4 administrator

Use this skill as the operating layer for Gurux.DLMS.AMI4. It turns the bundled
documentation into safe administration guidance without pretending that sparse
documentation answers questions it does not cover.

## Establish the evidence boundary

The bundled upstream snapshot was scraped on 2026-08-18. In every substantive
answer, keep these categories distinct:

- **Documented behavior** — stated by the bundled Gurux page. Cite the relevant
  local page when the distinction matters.
- **Recommended practice** — operational advice inferred from the documented
  model and standard safe-administration principles. Label it as a
  recommendation, not as a Gurux requirement.
- **Documentation gap** — behavior the snapshot does not specify. Do not fill a
  gap with confident product claims; propose a staging check or a current-source
  verification instead.

Do not repeat the labels on every sentence when the answer can cleanly separate
them into sections. Never call a recommendation “required by AMI4” unless the
source actually says so.

## Load the right knowledge

Resolve all paths relative to this `SKILL.md`. Read only what the task needs:

| Need | Read |
| --- | --- |
| Complete component inventory and entity relationships | `references/component-model.md` |
| Templates, manufacturers, every group type, access semantics | `references/templates-and-groups.md` |
| Agents, devices, gateways, tasks, and fleet operations | `references/fleet-operations.md` |
| Schedules, reports, subtotals, scripts, triggers, workflows, cron | `references/automation-and-data.md` |
| Users, roles, authentication, tokens, keys, platform settings | `references/security-and-platform.md` |
| Bootstrap, onboarding, change, access, troubleshooting checklists | `references/admin-playbooks.md` |
| Exact source page for any claim or unfamiliar UI item | `references/source-map.md`, then `references/docs/` |

The full 50-page upstream corpus is bundled under `references/docs/` so the
skill remains portable. `references/docs/manifest.json` records source URLs and
snapshot metadata; `references/docs/SUMMARY.md` records the exact tree.

## Classify the administration request

Choose one primary mode before answering:

1. **Explain** — define components and relationships. Lead with the component
   model and distinguish the literal Configuration > Component page from AMI4's
   broader administrative components.
2. **Design** — propose templates, groups, access boundaries, agent placement,
   schedules, or operating standards. State assumptions and show which choices
   are recommendations.
3. **Procedure** — give ordered, verifiable steps for setup or change. Include
   prerequisites, scope, validation, and rollback or recovery.
4. **Troubleshoot** — diagnose in the least invasive order: scope, identity and
   visibility, agent reachability, device configuration, queued work, then
   detailed traces.
5. **Audit** — compare observed or proposed state against documented behavior
   and the recommended controls in these references. Return findings, impact,
   evidence, and concrete remediation.

If the user has not supplied environment details, make only low-risk assumptions
and name them. Ask for missing information only when it would materially change
the answer or authorize a live/destructive action.

## Use the dependency model

For setup and change plans, reason in this order:

1. server, database, and initial administrator;
2. password/account policy, roles, user groups, and optional external auth;
3. manufacturer support or a validated device template;
4. resource groups and agent-to-device routing boundaries;
5. agents and their capture-on-generation access tokens;
6. devices, communication/security parameters, and KMS-held secrets;
7. a manual read and evidence from tasks/actions/errors;
8. schedules, reports, subtotals, and event automation;
9. statistics, logs, status, maintenance, and performance tuning.

Do not schedule fleet-wide work before a representative device can be read
manually through the intended agent path.

## Apply the access model correctly

Treat capabilities and visibility as separate layers:

- **Roles** grant user rights. New users receive the roles marked as default.
  The source recommends assigning only needed roles.
- **User groups** connect users to resource groups. Every user belongs to one or
  more user groups and starts in the Default user group.
- **Agent groups, Device groups, Device template groups, and Schedule groups**
  control visibility of their respective resource type through user-group
  associations.
- **Agent group ↔ Device group associations** restrict which agents read which
  devices. The docs state that device groups without such an association are
  readable by all agents; do not mistake “unassigned” for “denied.”
- A Device can belong to more than one Device group, but the docs do not define
  union, intersection, or precedence when those groups have different Agent
  associations. Avoid overlapping routing groups for private Devices until the
  deployed version's behavior has been tested.

Use `references/templates-and-groups.md` whenever access depends on group
membership. Do not claim that groups grant a capability that actually depends
on a role.

## Administer templates deliberately

Documented behavior:

- A device needs correct manufacturer settings or a device template because
  meter models, authentication levels, and communication channels differ.
- A template defines meter settings and what to read.
- Administrators can import a GXDLMSDirector settings/association-view file;
  unnecessary objects can be removed before import.
- Selecting `Custom` as the device manufacturer is the documented route for
  using device templates.
- Templates belong to one or more Device template groups, which determine user
  visibility through User groups.

Recommended lifecycle:

1. Identify the meter family, firmware/version, interface, authentication, and
   security profile.
2. Prefer a matching installed manufacturer definition; otherwise build and
   clean a GXDLMSDirector-derived template.
3. Name and describe the template so its compatibility boundary is explicit.
4. Put it in the smallest appropriate template group and grant access through
   user groups.
5. Validate it on a representative meter with a manual read.
6. Record the approved version and roll out to a small canary set before wider
   use.

The docs do not state how editing a template propagates to existing devices.
Never assume propagation semantics: test them in a non-production environment
before changing a shared template.

## Give safe change guidance

For a material change, include:

- **Scope:** environment, sites, groups, templates, devices, users, and agents
  affected.
- **Preconditions:** access, backup/export, maintenance window, known-good
  template/configuration, and health baseline.
- **Change:** smallest ordered steps, with secrets represented only as
  placeholders.
- **Validation:** expected UI/status/log evidence and a functional meter read or
  API check where appropriate.
- **Rollback/recovery:** how to restore the prior configuration or stop queued
  work; say when the docs provide no rollback mechanism.

Prefer canary changes and measured expansion. Do not invent button names,
fields, API endpoints, propagation behavior, or rollback features that are not
documented.

## Protect secrets and irreversible data

- An Agent access token is generated for an agent and is not saved for later
  display. It is a persistent Agent credential until removed, not a single-use
  token: capture it securely when generated and never echo a real value.
- Device secrets are visible during creation and afterward are accessed through
  Key Management. Never place real passwords or ciphering keys in examples,
  logs, or templates returned to the user.
- Personal Access Tokens have selected scopes. Recommend the narrowest scopes
  and separate tokens by application and environment.
- External-authentication Client Secret values are secrets.
- C# Scripts execute through Workflows. Treat script changes as code execution:
  review, validate, stage, and restrict who can change them.
- DeviceLog and User errors distinguish **Close** from **Clear**. Clear removes
  records from the database and cannot be undone. Removing/clearing Tasks and
  clearing System log data are also documented as irreversible. The REST
  statistic page describes Clear as irreversible but says it removes “system
  errors,” which conflicts with the page's subject; verify its actual target in
  the deployed version. Require an explicit request and exact scope before
  advising any live clear operation.

Do not claim to have changed a live AMI4 system without an actual connected tool
and successful verification.

## Treat deployment examples as examples

The Quick Start pages use development settings, mutable image tags, local
certificate mounting, command examples, and inconsistent placeholders. Use
them to explain the documented sequence, not as a production blueprint.

Before the user relies on a runtime version, container image, database image,
port, certificate command, or current UI path:

1. identify it as version-sensitive;
2. verify the current official source when web access is allowed or requested;
3. otherwise state that the answer is based on the 2026-08-18 snapshot.

Never copy Quick Start credentials or development identity-key settings into a
production recommendation.

## Troubleshoot from cheap evidence to expensive evidence

Use this order unless symptoms justify a narrower path:

1. Confirm AMI4 Status: version, start time, uptime, and loaded modules.
2. Confirm the user has both the needed Role and visibility through the relevant
   User group/resource group.
3. Confirm the intended Agent is connected/alive and its Agent group is linked
   to the Device group.
4. Confirm the device's manufacturer/template, model/version, interface,
   authentication, security, media, wait time, and resend count.
5. Inspect Tasks as a diagnostic candidate, then Agent log, Schedule log,
   Device actions, DeviceLog, User errors, System log, and REST statistic as
   applicable. The docs do not establish that every Schedule execution creates
   a Task, so treat presence or absence as evidence rather than proof.
6. Raise Device trace from Off to Info for actions, or Verbose for communication
   traces, only for the affected scope and duration; restore it afterward.
7. Use Configuration Statistic to confirm the relevant logging is enabled and
   to investigate slow REST operations without logging everything indefinitely.

Close acknowledged errors when retention is useful. Do not clear evidence while
diagnosing.

## Shape useful answers

For design, procedure, troubleshooting, or audit requests, normally return:

1. direct recommendation or diagnosis;
2. documented AMI4 behavior;
3. recommended design/steps, explicitly labeled;
4. risks, documentation gaps, and assumptions;
5. validation and rollback/recovery;
6. the smallest relevant bundled source paths.

For a simple definition, answer directly and keep the source note short. For a
pure “where is this documented?” request, route to `gurux-ami4-docs` or use
`references/source-map.md` without adding an administration plan.
