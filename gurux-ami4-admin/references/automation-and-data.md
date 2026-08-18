# Scheduling, reports, subtotals, and automation

AMI4 documents three distinct periodic/event mechanisms. Keep them separate:

| Mechanism | Purpose |
| --- | --- |
| Schedule | Regular Device reads |
| Cron | Internal periodic administration such as checking for updates |
| Trigger → Workflow → Script | Event/activity-driven execution of compiled C# methods |

## Schedules

### Documented behavior

- A Schedule reads Devices regularly.
- It has a Name and Execution time.
- An asterisk causes a field to be ignored; ranges are not allowed.
- Documented examples are `*/*/* *:00:00` for hourly and `*/*/* 00:00:00` for
  daily midnight execution.
- Every Schedule belongs to one or more Schedule groups. User-group associations
  control who can see it.
- Schedule log records actions; Configuration Statistic can disable them.

Documentation gaps: the page does not document time zone, daylight-saving
behavior, misfire/catch-up behavior, overlap policy, concurrency, target
selection UI, retry policy, or how the examples map to all parser fields.

### Recommended Schedule lifecycle (inference)

1. Prove a manual read on representative Devices.
2. Define the exact Device/Device-group target and required objects.
3. Confirm time zone and expression parsing in the deployed version.
4. Put the Schedule in the appropriate Schedule group and verify User access.
5. Start with a canary target and a non-peak execution time.
6. Observe Schedule log, Agent/Device evidence, read duration, data completeness,
   and any correlated Tasks. Task presence is only a diagnostic candidate: the
   docs do not state that scheduled reads create Tasks.
7. Stagger large cohorts rather than launching every Device at the same instant.
8. Expand only while Agent capacity, database pool, and error rate remain within
   the agreed baseline.

Do not infer that a visible Schedule grants access to its target Devices; verify
both Schedule-group and Device-group visibility.

## Reports

### Documented behavior

Reports generate JSON for selected Devices or Device groups. If no attributes
are selected, all Device attributes are included.

Documented fields:

- Name and Description;
- Report target, such as Devices or Device groups;
- Report delivery and Destination;
- Range;
- Count: `0` retrieves all values in the range, `1` only the most recent;
- Interval;
- Trace level.

Delivery options documented are Email and Caller; Caller returns JSON.

### Recommended Report practice (inference)

- Select only required attributes. The documented “all attributes” fallback can
  make scope and data exposure larger than intended.
- Use a least-privilege recipient/destination and test with non-sensitive sample
  data.
- Validate Range/Count/Interval on a small Device group before broad use.
- For email delivery, verify site email configuration, destination ownership,
  transport security, and handling of attachments/data outside AMI4.
- Give the report an owner, business purpose, retention expectation, and review
  date.

The docs do not describe report groups, report access control, email provider
configuration, failure retries, or retention. Do not invent them.

## Subtotals

### Documented behavior

Subtotals precompute attribute aggregates for selected Devices or Device groups
and save results at an interval. They are intended to avoid repeatedly computing
an aggregate such as an average across many meters.

Operations: Sum, Average, Minimum, Maximum, Count.

Other documented options:

- Delta saves a delta value;
- Total counts across all selected Devices or Device groups;
- Fill empty value with zero writes zero when there are no values in the
  interval.

### Recommended Subtotal practice (inference)

- Define units, source attribute, interval boundary, time zone, and expected
  missing-data semantics before creating the subtotal.
- Treat “fill empty with zero” as a business decision: missing is not always
  equivalent to zero.
- Validate Sum/Average/Minimum/Maximum/Count manually on a known small sample.
- Establish how late-arriving or corrected meter values affect stored subtotals;
  this is not documented.
- Name the aggregate with operation, attribute/unit, cohort, and interval.
- Monitor source data completeness before trusting the aggregate.

## Trigger, Workflow, and Script

### Documented chain

```text
Trigger activity -> Workflow -> Script method (compiled C#)
```

- Trigger activities show the operations that invoke the Trigger.
- A Workflow selects the Trigger and the Trigger activity that starts it.
- Scripts contain C# and are invoked by Workflows.
- Scripts are compiled; compilation may take time. The docs recommend validating
  before adding, and AMI4 checks a Script when it is added or updated.

### Recommended automation controls (inference)

- Treat Scripts as privileged code, not harmless configuration.
- Require code review, named owner, input/output contract, failure behavior,
  timeout/resource limits, and rollback before production activation.
- Test in a non-production environment with representative Trigger activities.
- Make handlers idempotent where repeat delivery is possible; delivery
  semantics are undocumented.
- Prevent recursive/cyclic Trigger chains and uncontrolled creation of Devices,
  Gateways, Tasks, or messages.
- Log a correlation identifier and outcome without logging credentials or meter
  keys.
- Roll out one Workflow at a time and monitor System/User errors and resource
  load.

Documentation gaps include available Trigger types/activities, Script API,
permissions, isolation/sandboxing, dependency support, timeout, retry,
transaction, ordering, and concurrency behavior. Inspect the deployed version
or official current developer sources before implementing nontrivial code.

## Cron, installable Agents, languages, and modules

Documented behavior:

- Cron has last execution, run frequency, and next estimated run time.
- Cron performs periodic tasks such as checking for module updates.
- It checks for new installable Agents and languages; the admin can also check
  manually.
- A language is installed/activated with its Active setting.
- Modules add functionality and are installed from Manage.

Recommended practice (inference):

- Monitor last and next Cron times for stalled periodic administration.
- Review release source, compatibility, integrity/signing, permissions, and
  rollback before installing an Agent package, language, Module, or Extension.
- Test updates in non-production and record versions using Status/loaded modules.
- Do not equate “available” with “approved.”

The docs do not define update provenance, automatic installation behavior,
signature verification, dependency resolution, or downgrade mechanics.

## UI Blocks and Components

Documented behavior:

- Blocks configure UI content as HTML or a Component.
- Active controls visibility; Closable allows users to dismiss it.
- Location, type, language, title, publish/start and end time shape display.
- HTML Blocks have Body, CSS class, CSS role, and HTML style.
- Component Blocks select a Component and component-dependent Parameters.

Recommended practice (inference):

- Restrict who may publish HTML and review it for script/content-injection risk;
  the docs do not state sanitization behavior.
- Use localized, dated, closable Blocks for operational notices, with a tested
  end time and owner.
- Preview UI Components and parameters in non-production because the available
  Component list is not documented.
- Avoid using Blocks as the sole channel for critical incident communication.
