# AMI4 administrator playbooks

These playbooks combine documented order with explicitly inferred operational
controls. Adapt exact UI details to the installed AMI4 version.

## Playbook: first controlled deployment

### Inputs

- target environment and exposure boundary;
- selected supported database and backup/restore design;
- server URL/certificate and outbound email design;
- intended first administrator;
- one representative meter and its manufacturer/template data;
- an Agent host with network/media reachability.

### Procedure

1. **Deploy server and database.** Follow a current supported installation
   method. Treat bundled Quick Start as a development sequence only.
2. **Verify platform status.** Confirm the UI is reachable, Status has expected
   version/start/uptime/modules, and database operation is healthy.
3. **Create the initial admin.** Register the intended first user while initial
   access is controlled; the first user is documented as admin.
4. **Harden identity defaults.** Review Security, default Roles, Default User
   group, registration/confirmation behavior, recovery, and site email.
5. **Create the access model.** Establish named User groups and the required
   Device template, Device, Agent, and Schedule groups. Keep capabilities
   (Roles) separate from resource visibility (groups).
6. **Prepare meter support.** Install the exact Manufacturer definition or
   import a cleaned GXDLMSDirector Device template and associate its template
   group/User groups.
7. **Add an Agent.** Download it, generate and securely capture its
   one-time-display token, configure a unique name/server URL, and confirm
   connected status. The token remains the Agent credential until removed; it
   is not a single-use token.
8. **Bind connectivity.** Associate the Agent group with the Device group. Do
   not leave a sensitive Device group unassociated because the docs describe
   that state as readable by all Agents.
9. **Create one Device.** Set exact manufacturer/template, model/version,
   interface/media, authentication, security, timeouts/retries, and group.
10. **Validate manually.** Read one object, observe Tasks and values, and inspect
    actions/errors. Use temporary trace only if necessary.
11. **Add automation gradually.** Create a canary Schedule, then reports or
    subtotals only after regular reads are reliable.
12. **Establish operations.** Define log/statistic settings, retention outside
    undocumented product behavior, access reviews, backups, health checks,
    incident handling, and change ownership.

### Acceptance evidence

- known version and loaded modules;
- recoverable administrator access;
- role/group matrix reviewed;
- Agent connected and in intended group;
- Device in intended group using approved meter definition;
- successful manual read and expected value;
- no unexplained Device/User/System error;
- tested backup/restore plan and secret inventory without secret values;
- canary Schedule completes before wider rollout.

## Playbook: onboard a new meter family

1. Record manufacturer/model/firmware/interface/authentication/security variants.
2. Search installed Manufacturer support for exact matching entries.
3. If unavailable, read the association view in GXDLMSDirector and remove
   unnecessary objects before importing a template.
4. Give the template an explicit compatibility/revision name and record its
   source.
5. Associate the template with the intended Device template group and User
   groups.
6. Create one canary Device with `Custom` when using the template.
7. Confirm the Device group ↔ Agent group route and Agent connection.
8. Perform manual reads for required objects and validate data meaning/units.
9. Capture errors/actions; temporarily use Verbose trace if needed.
10. Return trace to normal, approve the template revision, and onboard in
    progressive batches.

Rollback/recovery: preserve the prior template/source, do not edit a shared
template until propagation is tested, and remove the canary from schedules if
validation fails. The docs do not define template rollback.

## Playbook: design groups for multiple sites

Recommended pattern:

```text
User group: ops-site-a
  -> Device group: device-site-a
  -> Agent group: agent-site-a
  -> Device template group: template-region-or-tenant-a
  -> Schedule group: schedule-site-a

Agent group: agent-site-a <-> Device group: device-site-a
```

Procedure:

1. Identify human ownership/access boundaries and Agent connectivity boundaries
   separately.
2. Create stable, type-prefixed names.
3. Put Users in team/site User groups and assign only needed Roles.
4. Link User groups to each appropriate resource group.
5. Link each restricted Device group to the Agent groups allowed to read it.
6. Audit for unassociated Device groups and unintended Default-group access.
7. Test representative permitted visibility/action and an unauthorized case.
8. Record owner and review date.

Do not claim this alone creates hardened multi-tenancy; the documentation only
describes visibility and Agent routing relationships.

## Playbook: add or replace an Agent

### Add

1. Confirm host reachability to AMI4 and its meters/gateways.
2. Create/download an Agent and generate a new token.
3. Capture the token securely once; configure unique Agent name and server URL.
4. Start it and confirm connected/alive status.
5. Add it to intended Agent group(s); verify Device-group associations.
6. Run a canary manual read and observe Tasks/Agent log/Device evidence.
7. Tune Threads only with measurement.

### Replace/rotate

1. Provision the replacement with a distinct identity/token.
2. Add equivalent group routing and validate canary reads.
3. Shift workload in a controlled window.
4. Confirm no stranded/stuck tasks.
5. Remove/revoke the old Agent/token and verify it can no longer connect.

The docs state that removal blocks access but do not specify zero-downtime token
rotation or task redistribution. Validate those behaviors in the target version.

## Playbook: introduce a Schedule

1. Confirm manual reads and data quality for every target family.
2. Define target, objects, execution expression, time zone assumption, owner,
   and expected duration.
3. Put the Schedule in the intended Schedule group.
4. Test the expression and one canary target.
5. Check Schedule log, Agent/Device outcomes, values, and any correlated Task
   evidence the deployed version exposes. Do not require a Task record: the docs
   do not state that a Schedule creates Tasks.
6. Stagger cohorts and expand gradually.
7. Observe failures, task backlog, Agent Threads, database pool, and REST latency.
8. Define missed-run and overlap handling externally because docs are silent.

## Playbook: create a Report or Subtotal

### Report

1. Define consumer, target Devices/groups, attributes, Range, Count, Interval,
   delivery, and data sensitivity.
2. Explicitly select attributes unless all are truly required.
3. Test Caller JSON on a small sample before email delivery.
4. Verify site email and destination handling.
5. Compare output to known Device values and document retention/ownership.

### Subtotal

1. Define source attribute/unit, target cohort, operation, interval, Delta/Total,
   and missing-data rule.
2. Decide whether “fill empty with zero” is semantically correct.
3. Calculate a small sample independently and compare.
4. Validate late/missing data behavior in the deployed version.
5. Monitor data completeness before consuming aggregates.

## Playbook: change a shared template

1. Identify every intended Device/user/site and current source/template revision.
2. Reproduce the change in a new template or non-production copy.
3. Determine actual propagation behavior to existing Devices; it is not
   documented.
4. Test representative interfaces, authentication/security profiles, and
   required objects.
5. Back up/export what the installed version permits and record rollback inputs.
6. Roll out to a canary Device group in a maintenance/change window.
7. Validate manual and scheduled reads, data continuity, errors, and load.
8. Expand gradually or restore the prior definition/assignment.

Never promise an in-product rollback when the docs do not describe one.

## Playbook: troubleshoot “user cannot see or manage a Device”

1. Identify the exact User, Device, intended action, and comparison account.
2. Check the User's Role(s) for the action capability using the live role list.
3. Check User membership in the intended User group.
4. Check that User group's association with the Device's Device group.
5. Confirm the Device is actually a member of that Device group.
6. Check User errors and User actions for evidence.
7. Compare with a least-privilege test account; avoid granting admin merely to
   make the symptom disappear.

Roles and groups are both necessary diagnostic layers. External user login is a
different scope from Agent authentication: Agents use Agent tokens, not human
Roles/User groups for server login.

## Playbook: troubleshoot “Device cannot be read”

1. Confirm AMI4 Status and that the intended Agent is connected/alive.
2. Confirm Device group ↔ Agent group association and network/media reachability.
3. Inspect the Task created by one manual read.
4. Verify correct Manufacturer/template, model/version, interface, media,
   authentication, security, password/key availability, wait time, and retries.
5. Inspect DeviceLog, Device actions, and Agent log.
6. Set only that Device to Verbose trace temporarily and reproduce once.
7. Classify timeout versus meter error versus Agent/server failure.
8. Correct the smallest proven cause, retest, and restore trace level.

Do not compensate for a wrong template/security/interface by blindly raising
timeouts, retries, Threads, or database pool size.

## Playbook: troubleshoot “Schedule did not produce data”

1. Confirm manual reads still work.
2. Confirm Schedule expression/time-zone interpretation and intended target.
3. Confirm the user can see both Schedule and target Devices through their
   separate resource groups.
4. Inspect Schedule log and Configuration Statistic logging control.
5. Look for Tasks at the expected time, then their Agent/Device outcomes.
6. Check Agent status/routing and Device errors.
7. Check server uptime/restart and System log around the expected execution.
8. Re-run on one canary target if supported; do not bulk replay without knowing
   overlap/misfire behavior.

## Playbook: troubleshoot “REST integration is slow or failing”

1. Confirm Status/uptime/version and whether Swagger/API exposure is intended.
2. Confirm PAT identity and required scopes without printing the token.
3. Check target resource visibility/rights where applicable.
4. Inspect System log and REST statistic.
5. Set Configuration Statistic's slow-operation threshold to capture meaningful
   latency without logging every request indefinitely.
6. Correlate with database pool, Agent/task workload, schedules, and notification
   volume.
7. Reproduce a minimal request and compare server/database latency.
8. Tune one constraint at a time and restore diagnostic logging afterward.

## Playbook: maintenance and upgrade

1. Verify current official upgrade/runtime/image guidance; the bundled snapshot
   is dated.
2. Inventory server, database, modules, Agents, templates, groups, integrations,
   and outstanding Tasks.
3. Capture baseline Status/logs/read success and test backup restoration.
4. Announce the window and use Maintenance mode for user connection rejection.
5. Quiesce schedules/tasks only with controls confirmed in the installed
   version; Maintenance alone is not documented to stop them.
6. Change one layer (server, module, Agent, database) at a time.
7. Validate login/access, group visibility, Agent connections, manual read,
   schedule, report/API consumer, and logs.
8. Exit Maintenance and monitor a full scheduled cycle.

## Destructive-operation gate

Before Clear/Remove operations on Tasks, DeviceLog, User errors, System log, or
REST statistic:

1. confirm the exact record set and why Close/retention is insufficient;
2. preserve/export evidence if the installed version permits it;
3. obtain explicit authorization for irreversible deletion;
4. execute only the narrow scope requested;
5. verify the intended records—not unrelated evidence—were affected.

The relevant pages call these database removals irreversible. The REST
statistic page's stated deletion target conflicts with its subject, so verify it
before any use. Do not recommend clearing logs as a routine troubleshooting
step.
