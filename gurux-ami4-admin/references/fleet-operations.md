# Fleet, Agent, Device, Gateway, and Task operations

## Fleet dependency chain

```text
validated Manufacturer/template
  -> intentional resource groups
  -> connected Agent with valid token and route
  -> Device with correct communication/security settings
  -> manual read Task
  -> evidence and value validation
  -> scheduled fleet operation
```

Use this order for onboarding and troubleshooting. A Schedule should not be the
first test of a new meter definition.

## Agents

### Documented purpose and fields

Agents perform actual Device reads. Multiple Agents may be used when meters are
not publicly reachable or fleet size is large.

- Name and Description identify the Agent.
- Version reports the Agent version.
- Threads controls how many threads read meters.
- Task wait time controls how often the Agent asks for work when not notified.
- Alive time controls how often it reports liveness.
- Trace level controls Agent action/connection logging; the source wording is
  internally inconsistent, so consult both Agent and Agent log pages.
- Every Agent belongs to one or more Agent groups; User-group associations
  control who can see it.

### Documented installation flow

1. In Agents, add a new Agent and download the package for its computer.
2. Generate an Agent access token and save it at once; it is not stored for later
   display.
3. Unzip the package and run `dotnet Gurux.DLMS.AMI.Agent.dll`.
4. On first start, supply the AMI4 address, a unique Agent name, and the token.
5. Confirm the Agent is connected/ready in Agents.

The Agent uses the token instead of a password. Removing either the Agent or
the token prevents access.

### Recommended Agent practice (inference)

- Use one unique Agent identity and token per Agent instance and environment.
- Place an Agent near the meters it can reach; align Agent groups with network,
  site, or physical connectivity boundaries.
- Capture the token at generation and store the credential in an approved secret
  store during provisioning; it remains in use until removed and is not
  documented as single-use. Never paste it into tickets, examples, or chat.
- Confirm time synchronization, DNS/certificate trust, firewall path, and server
  address before tuning AMI4-specific timeouts.
- Start with conservative Threads and change one capacity control at a time,
  observing Agent health, meter reliability, task backlog, database pool, and
  REST latency. The docs supply no sizing formula.
- Monitor Alive time/connected status and Agent log; establish an alerting method
  outside AMI4 if the product does not expose one.
- Remove/revoke an Agent token when decommissioning or after suspected exposure.
  Test replacement on a canary before removing the old working path.

## Devices

### Documented fields

| Field | Meaning in the docs |
| --- | --- |
| Create the device immediately | Creates it when added; documented as convenient/faster for very large additions |
| Manufacturer | Installed support; choose `Custom` to use Device templates |
| Model / Version | Meter model and version |
| Name | Device name |
| Interface type | HDLC for serial, HdlcWithModeE for optical probe, WRAPPER for TCP/IP or UDP |
| Authentication / Password | User authentication level and password |
| Security | Ciphering security level |
| Wait time | How long to wait for a reply before the next attempt |
| Resend count | Number of read retries |
| Media | Communication medium |
| Trace level | Off, Info for Device actions, Verbose for communication traces |

Secrets are shown when a Device is created and later are accessed through Key
Management. Each Device belongs to one or more Device groups.

### Recommended Device naming and inventory (inference)

Use a stable unique identifier, not only a friendly label. Record:

- site/tenant and physical location;
- meter serial/asset ID;
- Manufacturer/template and approved revision;
- interface/media endpoint;
- authentication/security profile (never secret values);
- Device group and expected Agent group;
- commissioning date, owner, and last successful test.

### Safe onboarding procedure

1. Confirm the target environment and Device owner.
2. Select the validated Manufacturer definition or custom template.
3. Put the Device in the intended Device group and confirm Agent-group routing.
4. Enter exact model/version/interface/media/authentication/security settings.
5. Capture creation-time Device secrets directly into the approved secret
   handling/KMS flow.
6. Confirm the intended Agent is connected.
7. Select a small object and perform a manual read.
8. Observe Tasks; confirm the value and Device actions/errors.
9. If needed, temporarily use Verbose trace for this Device only, then return it
   to the normal level.
10. Only after success, add the Device to the intended Schedule/report/subtotal
    targets and expand the batch.

## Wait time, retries, and trace tuning

The documentation defines the knobs but no recommended values.

Recommended diagnostic order (inference):

1. Verify template/Manufacturer, interface, media, endpoint, authentication, and
   security before raising retry counts.
2. Confirm Agent-to-meter network/serial reachability.
3. Use a single test read and inspect the actual trace/error.
4. Increase Wait time only when evidence shows a slow valid response.
5. Increase Resend count cautiously; retries can multiply load and latency.
6. Revert diagnostic trace and document the final value.

Do not recommend blanket Verbose tracing or high retries across the fleet.

## Tasks

Documented behavior:

- Tasks shows all created tasks.
- A manual object read adds a Task and an Agent begins the read.
- Removing a Task or clearing all Tasks removes it from the database and cannot
  be undone.

Recommended operations (inference):

- Use Tasks as the first queue/execution checkpoint after a requested read.
- Before removing anything, capture task identity, target, age, state/error, and
  related Agent/Device evidence.
- Diagnose why work is stuck before clearing it. Confirm whether removal stops
  execution or only removes a record in the deployed version; the docs do not
  specify cancellation semantics.
- Require explicit scope for bulk clear.

## Gateways

### Documented behavior

A Gateway is used when an Agent cannot directly establish the meter connection,
for example because inbound/dynamic addressing is involved. It can be an
RS-232/RS-485-to-TCP/IP converter that initiates the connection.

- A Gateway should identify itself with a message when the Agent does not know
  the meter IP.
- A stable Gateway IP may be used as the identifier if no identify message can
  be configured; a dynamic IP is unsuitable for that method.
- Because the initial message is not standardized, a C# Script handles
  identification.
- Select the Identify script on the Agent's auto-connect tab.
- Identification waiting time controls how long the message is expected; the
  connection closes if none arrives.
- The source example automatically adds an unknown Gateway.

### Recommended Gateway practice (inference)

- Prefer a cryptographically or operationally trustworthy stable identifier;
  do not assume an arbitrary sender string proves identity.
- Review and stage the Identify C# script like production code.
- Avoid automatic enrollment of unknown Gateways in production unless a
  separate approval/quarantine control exists. The example's auto-add behavior
  is illustrative, not a security recommendation.
- Test known, unknown, malformed, duplicate, delayed, and missing identification
  messages.
- Set waiting time from measured network behavior, then monitor rejected or
  unidentified connections.
- Document the Gateway-to-Device mapping and the Agent group that owns it.

The docs do not specify transport security, identifier authentication, script
sandboxing, or duplicate-identifier behavior. Treat these as verification items.

## Fleet rollout pattern (inference)

Use progressive batches:

1. lab/representative meter;
2. one Device at one site;
3. small canary Device group;
4. one site or low-risk cohort;
5. wider fleet.

At each stage, compare task completion, error rate, read latency, value quality,
Agent utilization, database/REST behavior, and trace volume to the prior
baseline. Pause expansion when the failure pattern changes.
