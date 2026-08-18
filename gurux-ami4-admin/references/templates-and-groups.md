# Device templates, manufacturers, and groups

Use this reference whenever an answer involves meter modeling, fleet
segmentation, resource visibility, or Agent routing.

## Manufacturer support versus Device templates

### Documented behavior

Every meter must be described correctly because DLMS meters differ in objects,
authentication levels, communication channels, and other settings. A mismatch
can produce an error, an ignored connection, or a timeout.

AMI4 offers two documented starting points:

| Starting point | Use documented by the source |
| --- | --- |
| Manufacturer settings | Install available support for a manufacturer/model/version and configure the meter's communication parameters |
| Device template | Use when manufacturer settings are unavailable or custom settings/objects are needed; select `Custom` as Manufacturer on the Device |

Manufacturer support can offer multiple entries for different authentication
levels or interface types. Install only what is needed or all applicable
authentication levels, as the Manufacturer page permits.

### Recommended selection policy (inference)

1. Inventory manufacturer, model, firmware/version, interface/media,
   authentication, and security/ciphering profile.
2. Prefer a matching supported Manufacturer definition when its exact boundary
   is known and validated.
3. Use a custom Device template when support is missing or the required object
   selection/settings differ.
4. Never treat a near match as interchangeable merely because the vendor name
   matches.

The docs do not define precedence if both a Manufacturer definition and a
template appear applicable. Validate the actual UI flow in the target version.

## What a Device template contains and does

Documented behavior:

- It defines meter settings and what AMI4 should read.
- It can be created from a GXDLMSDirector settings/association-view file.
- Unnecessary device objects can be removed in GXDLMSDirector before import.
- Import starts through Device Templates > Add, and the new template is imported
  when Save is pressed. Large templates may take time.
- A Device can be created after the template exists.
- Each template belongs to one or more Device template groups; associated User
  groups determine who can see it.

Documentation gaps:

- no documented template schema or field-by-field template editor;
- no documented clone, export, version, draft, approval, or rollback feature;
- no documented behavior when a shared template is edited after Devices exist;
- no documented compatibility rules for firmware variants;
- no documented automatic discovery of required objects.

## Recommended template lifecycle (inference)

### 1. Define compatibility before importing

Record outside the opaque template payload:

- manufacturer, model, and firmware/version range;
- interface and media (for example HDLC/serial, HdlcWithModeE/optical,
  WRAPPER/TCP or UDP);
- authentication and ciphering/security profile;
- required DLMS objects and why they are collected;
- GXDLMSDirector/source file origin and review date;
- owner, change ticket, validation meter, and approval status.

### 2. Keep the association view intentional

Start from a representative meter and remove objects the fleet will not read,
as the docs explicitly allow. Recommended practice: retain only understood,
required objects to reduce import size, collection work, and accidental data
exposure. This performance/security rationale is inferred, not stated by Gurux.

### 3. Use a compatibility-oriented name

A useful inferred convention is:

```text
<manufacturer>-<model>-<firmware-boundary>-<interface>-<auth/security>-v<revision>
```

Example placeholders, not product values:

```text
VendorX-MeterA-fw3-HDLC-HLS-ciphered-v2
```

### 4. Group by governance boundary

Place templates in groups based on who is allowed to use/manage them, such as a
business unit, customer/tenant, region, or engineering ownership boundary. Do
not use Device template groups as a substitute for naming compatibility.

### 5. Validate before broad use

1. Import/save the template.
2. Create one test/canary Device using `Custom` and the template.
3. Verify the exact communication, authentication, security, wait, retry, and
   media settings.
4. Perform a manual read through the intended Agent route.
5. Confirm requested objects/values and inspect Tasks, Device actions, and
   DeviceLog.
6. Use temporary Verbose Device trace only if needed.
7. Record the result and then expand in small batches.

### 6. Treat edits as fleet-impacting until proven otherwise

Because propagation behavior is undocumented, first test whether a template
edit affects existing Devices, only new Devices, or both in the target AMI4
version. Preserve the previous GXDLMSDirector/settings source and a list of
affected Devices. Prefer a new explicitly versioned template over an in-place
change when the effect is uncertain.

## The five group types

AMI4 documents five group types with different purposes.

| Group | Contains / associates | User visibility path | Extra behavior |
| --- | --- | --- | --- |
| User group | Users; associations to resource groups | Starting point for sharing resources | Users start in Default; admin can add them elsewhere |
| Device template group | Device templates and User groups | User → User group → Device template group → template | No routing behavior documented |
| Device group | Devices and User groups | User → User group → Device group → device | Can associate Agent groups that may read its devices |
| Agent group | Agents and User groups | User → User group → Agent group → agent | Can associate Device groups its agents may read |
| Schedule group | Schedules and User groups | User → User group → Schedule group → schedule | No target-selection behavior documented |

Resource membership is one-to-many in the source wording: each Device,
template, Agent, Schedule, and User belongs to one or more of its group type.

## Exact documented group operations

- Device template group: use the **Device templates** tab to select templates;
  use **User groups** to select associated User groups.
- Device group: use **Devices** to select Devices; use **User groups** for human
  visibility; select an Agent group for allowed reading Agents.
- Agent group: use **Agents** to select Agents; use **User groups** for human
  visibility; select Device groups for Agent routing.
- Schedule group: use **Schedules** to select Schedules; use **User groups** for
  human visibility.
- User group: the docs describe its sharing purpose but do not give a detailed
  tab-by-tab procedure.

Do not invent UI control names beyond these documented labels.

## Roles versus groups

Roles and groups answer different questions:

| Question | Mechanism |
| --- | --- |
| What may this user do? | Role(s) |
| Which Agents can this user see? | User group association to Agent group |
| Which Devices can this user see? | User group association to Device group |
| Which templates can this user see? | User group association to Device template group |
| Which Schedules can this user see? | User group association to Schedule group |
| Which Agents may read these Devices? | Agent group ↔ Device group association |

The docs do not publish a role-to-permission matrix. Do not infer role contents
from role names without inspecting the live available-role list.

## Open-by-default Agent routing

The group pages document an important fallback:

- if a Device group is not associated with any Agent groups, all Agents can read
  its meters;
- the Agent group page similarly says all Agents can read meters not joined to
  an Agent group.

Recommended practice (inference): in segmented deployments, treat every
unassociated Device group as an exception requiring review. Explicitly link
private-site Device groups to the Agent groups with the necessary network or
physical reachability. Test both an allowed and a deliberately disallowed route
where the product exposes enough evidence to do so.

The docs also do not define how Agent eligibility combines when one Device is in
multiple Device groups with different Agent-group associations. Until union,
intersection, or precedence behavior is verified, avoid overlapping Device
groups for private routing boundaries; prefer one unambiguous routing group per
Device and use naming/metadata for secondary classification.

## Recommended group design patterns (inference)

### Pattern A: Site/network boundary

```text
Agent group: site-warsaw-agents
Device group: site-warsaw-meters
Association: site-warsaw-agents <-> site-warsaw-meters
```

Use when Agents are placed behind site firewalls or meters are not publicly
reachable. This directly matches the use case described by the group docs.

### Pattern B: Tenant/customer boundary

Create separate User groups and corresponding Agent/Device/Template/Schedule
groups for each tenant. Recommended practice: avoid shared resources unless the
sharing is intentional and reviewed. AMI4's docs establish visibility links but
do not claim formal multi-tenant isolation; verify isolation requirements in a
security test.

### Pattern C: Operations versus engineering

Use Roles to separate capabilities and User groups to separate resource scope.
For example, operators may see Devices/Schedules for their sites while template
engineers see the relevant Device template groups. Exact roles must come from
the live Available roles list because the docs do not enumerate them.

### Pattern D: Environment separation

Recommended practice: separate production from development/test at the AMI4
installation and credential level when possible. If one installation must hold
multiple environments, use distinct names and groups, but do not claim groups
alone provide hard security isolation.

## Group design rules (inference)

- Group by stable access, ownership, or connectivity boundaries—not temporary
  projects or individual users.
- Use names that encode type and boundary, such as `device-site-a` and
  `agent-site-a`; avoid identical ambiguous names across group types.
- Grant access to User groups, then manage user membership; avoid designing a
  one-off group per person unless isolation requires it.
- Keep the Default User group minimally privileged because every new user starts
  there.
- Review users, roles, User groups, resource-group links, and Agent/Device-group
  links together. Reviewing only one layer misses effective access.
- Give every resource at least one intentional group membership, even though the
  docs do not fully define behavior for ungrouped human-visible resources.
- Record owners and review dates for groups; remove stale memberships carefully.

## Access review checklist

1. Export or record current Users and their Roles.
2. Record each User's User groups, including Default.
3. For each User group, record associated Agent, Device, Device template, and
   Schedule groups.
4. For each Device group, record associated Agent groups.
5. Identify Device groups with no Agent-group association; these are documented
   as readable by all Agents.
6. Identify users with excess Roles separately from excess resource visibility.
7. Test a representative permitted path and, if possible, a denied path.
8. Change one relationship layer at a time and validate before continuing.

The product documentation does not describe an access-report/export function;
adapt this checklist to what the deployed UI/API actually exposes.
