# AMI4 component and relationship model

This reference describes the administrative model exposed by the bundled
Gurux.DLMS.AMI4 documentation. “Documented” statements come from the snapshot;
recommendations are explicitly labeled.

## Two meanings of “component”

When a user asks for “all components,” clarify which meaning is intended:

1. **AMI4 administrative components** are the server, database, agents, device
   model, identity/access model, automation, reporting, integrations, and
   operational surfaces described throughout the documentation.
2. **Configuration > Component** is a literal UI configuration page. The page
   only says it lists available UI components and that Components can be placed
   in the UI with Blocks. It does not enumerate component names. Blocks can
   contain HTML or a selected Component plus parameters.

Do not invent a list for the literal Component page.

## End-to-end runtime model

```text
Users / external applications
  |  roles + user-group visibility / PAT scopes
  v
AMI4 server  <---->  database
  | administers tasks, schedules, reports, subtotals, workflows
  v
Agent(s)  -- communication/media -->  DLMS devices/meters
  ^                                      |
  | Agent-group <-> Device-group route   | settings and objects
  +--------------------------------------+
                                         ^
                       Manufacturer definition or Device template
```

Documented behavior:

- AMI4 is a meter-reading application that can schedule or order reads of
  selected DLMS objects and save values to a database.
- The server supplies work to Agents. An Agent connects to the server, waits for
  tasks, and performs actual device reading.
- A Device holds communication and security settings needed to connect to a
  meter.
- A Manufacturer definition or Device template supplies model-specific
  settings. A Device template also defines what to read.
- A manual object read creates a Task; an Agent executes it and the UI updates
  when the value has been read.

Documentation gap: the root page says the project consists of “three different
part” but does not name a formal three-component architecture. Do not turn that
sentence into a definitive architecture claim.

## Administrative surface inventory

### Platform and storage

| Surface | Documented purpose |
| --- | --- |
| AMI4 server | Web application, task coordination, REST surface, persistence |
| Database | Stores read values and administrative/log data; documented support includes MySQL, MariaDB, Microsoft SQL Server, and Oracle |
| System | Database connection-pool size, Swagger enablement, site email, rows per page |
| Status | Site version, last start time, uptime, loaded modules and versions |
| Maintenance | Reject user connections while maintenance is active and show a localized message |
| Performance | Enable/disable user notifications to reduce load for large meter volumes |
| Statistic | Enable action logs and set a duration threshold for REST-operation logging |

### Fleet model

| Surface | Documented purpose |
| --- | --- |
| Manufacturer | Install predefined model/version/authentication/interface support |
| Device template | Define meter settings and objects to read; can be imported from GXDLMSDirector |
| Device template group | Control template visibility through User groups |
| Device | Represent a meter and its connection/authentication/security/media settings |
| Device group | Control device visibility and associate devices with allowed Agent groups |
| Key Management | Hold device passwords and ciphering keys after device creation |

### Execution and connectivity

| Surface | Documented purpose |
| --- | --- |
| Agent | Perform meter reads, using configurable threads, task wait time, alive time, and trace |
| Agent group | Control Agent visibility and associate Agents with Device groups |
| Installable agents | List available Agent packages; Cron or a manual check discovers updates |
| Tasks | Show created work items; removal/clear deletes them from the database |
| Gateway | Bridge connections when an Agent cannot directly initiate them; may be identified by message or stable IP |

### Identity and access

| Surface | Documented purpose |
| --- | --- |
| User | Human account with Roles and one or more User groups |
| Roles | Available rights; roles marked default are assigned to new users |
| User group | Share access to Devices, Device templates, Agents, and related resource groups |
| Authentications | Configure external authentication with service, Client ID, and Client Secret |
| Security | Password, account-confirmation, and lockout settings |
| Agent access token | Credential captured when generated and then used by an Agent instead of a password; not documented as single-use |
| Personal Access Token | Scoped token for other applications using AMI4 services |

### Scheduling, reporting, and event automation

| Surface | Documented purpose |
| --- | --- |
| Schedule | Read devices regularly using an execution-time expression |
| Schedule group | Control Schedule visibility through User groups |
| Schedule log | Record Schedule actions when enabled |
| Report | Produce JSON for selected Devices or Device groups and return it to a caller or email it |
| Subtotal | Precompute Sum/Average/Minimum/Maximum/Count for selected Devices or Device groups at intervals |
| Trigger | Represent operations/activities that invoke a Workflow |
| Workflow | Bind a Trigger activity to Script methods |
| Script | Compiled and executed C# code invoked by Workflows |
| Cron | Run internal periodic work such as checking module/agent/language updates |

Schedule and Cron are different: a Schedule reads devices; Cron runs AMI4's
periodic administrative tasks. Trigger → Workflow → Script is a third automation
path.

### UI, extension, and integration surfaces

| Surface | Documented purpose |
| --- | --- |
| Block | Place localized HTML or a UI Component at a configured location and publish window |
| Component | List UI components available to Blocks; exact list not documented |
| Module | Install additional functionality from the Manage tab |
| Extensions | Expand AMI4 basic functionality; no further behavior documented |
| Language | Activate available languages; Cron/manual check discovers new ones |
| Favorites | User bookmark mechanism in the UI |
| REST/Swagger | Other applications can access services with a scoped PAT; Swagger can be enabled |

Do not treat the REST statistic page as REST API documentation. It is an
operational view.

## Observability surfaces

| Surface | What it records | Control / caution |
| --- | --- | --- |
| Agent log | Agent actions | Agent trace level and Configuration Statistic |
| Device actions | Device actions | Device trace level `Info` |
| Device trace | Communication trace | Device trace level `Verbose` |
| DeviceLog | Device errors | Close retains; Clear irreversibly deletes |
| Schedule log | Schedule actions | Configuration Statistic can disable logging |
| User actions | User operations, such as deletion | Saved by default; Configuration Statistic can disable |
| User errors | User errors | Close retains; Clear irreversibly deletes |
| System log | System events and errors | Clear irreversibly deletes |
| REST statistic | REST statistics | Its Clear text is irreversible but says “system errors”; actual deletion target is ambiguous |
| Status | Version/start/uptime/modules | Current-state view, not an event log |
| Tasks | Created tasks | Removal or clear deletes from database |

The upstream Agent page has internally inconsistent trace wording (it mentions
Verbose and later lists Off/Info). Treat the Agent log page as the narrower
source for logged Agent actions; do not invent unsupported Agent trace options.

## Relationship rules

### Template-to-device dependency

```text
Manufacturer support --or-- Device template
                    \       /
                     Device
                       |
             documented manual read
                       |
                     Task -> Agent

Schedule -> regular Device read
            (whether this creates a Task is undocumented)
```

- Use installed Manufacturer support when it matches the meter.
- Select `Custom` when using a Device template.
- A wrong setting can cause a meter error, ignored connection, or timeout.
- The docs do not define template versioning, inheritance, or propagation after
  a Device is created.

### Human access dependency

```text
User --member of--> User group --associated with--> Resource group --> Resource
  |
  +--assigned--> Role(s) --> allowed capabilities
```

Both sides matter: a role does not by itself document visibility to a specific
resource, and resource visibility does not by itself document permission to
perform every action.

### Agent routing dependency

```text
Agent --> Agent group <----association----> Device group <-- Device
```

This association limits which Agents can read Devices in that Device group.
According to the docs, absence of an association is permissive: all Agents can
read those meters. Recommended practice: explicitly associate sensitive/private
Device groups with the intended Agent groups and audit for unassociated groups.

A Device may belong to multiple Device groups, but the docs do not define how
conflicting Agent-group associations combine. Recommended practice: do not use
overlapping Device groups as a private routing boundary until union,
intersection, or precedence behavior is verified in the deployed version.

## Recommended ownership model (inference)

Assign an owner and review cadence for each administrative object:

- platform owner: server, database, status, maintenance, upgrades;
- identity owner: users, roles, authentication, security policy, tokens;
- metering engineer: manufacturers, templates, device communication/security;
- operations owner: agents, groups, schedules, tasks, logs;
- data owner: reports, subtotals, retention and consumers;
- automation owner: scripts, workflows, triggers, gateways;
- UI/content owner: blocks, components, language, modules/extensions.

AMI4 does not document this ownership scheme. It is a recommended control to
avoid unreviewed cross-cutting changes.
