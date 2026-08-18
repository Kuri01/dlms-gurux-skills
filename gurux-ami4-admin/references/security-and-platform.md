# Identity, secrets, security, and platform administration

## Bootstrap trust boundary

Documented behavior:

- The first user is created through Register and becomes the administrator.
- Default roles for new users are configured under Configuration > Roles.
- Each new User belongs to the Default User group; it contains no other users by
  default.

Recommended bootstrap practice (inference):

1. Restrict initial network access until the intended administrator is created.
2. Use a unique named admin account and strong stored credentials.
3. Immediately review default Roles, Default User group exposure, password and
   lockout policy, site email, and registration/confirmation behavior.
4. Create separate day-to-day operator accounts; reserve elevated access for
   administration.
5. Record a tested account-recovery procedure before requiring confirmations or
   external authentication.

The docs do not explain concurrent first-registration behavior, disabling open
registration, break-glass accounts, MFA, sessions, or recovery. Verify those in
the deployed version before exposure.

## Roles and resource visibility

Documented behavior:

- Roles limit user rights.
- New Users receive Roles marked as default.
- The Roles page recommends assigning only needed Roles.
- User groups determine which associated resources Users can access.

Recommended practice (inference):

- Mark only minimal baseline Roles as default.
- Separate admin, template/configuration, operations, read-only, and integration
  duties where the live role catalog allows.
- Review Role capability and User-group visibility together.
- Test effective access with representative accounts; the docs contain no
  permission matrix.
- Remove access in small steps and preserve at least one verified recovery path.

Never invent role names or capabilities. Read the live Available roles list.

## User groups

The Default User group is automatic for new users. User groups are the sharing
bridge to Devices, Device templates, Agents, and their resource groups.

Recommended practice (inference): keep Default minimally privileged, use stable
team/site/tenant User groups, require an owner, and review membership on join,
role change, transfer, and departure.

## Password, confirmation, and lockout settings

Documented Security settings:

- required password length and unique-character count;
- require non-alphanumeric, lowercase, uppercase, and digit;
- allowed username characters and unique-email requirement;
- confirmed email, phone, or account requirements;
- lockout allowed for new users;
- maximum failed attempts and default lockout time.

Recommended practice (inference): choose values from the organization's current
identity policy and threat model, protect recovery paths, and test registration,
login, lockout, unlock, password reset, and email delivery before broad rollout.
Do not prescribe arbitrary numeric values as Gurux defaults; the docs list fields
but no secure values.

## External authentication

Documented fields: Authentication service, Client ID, and Client Secret.
External services such as GitHub can be used for login.

Recommended practice (inference):

- register an environment-specific client and exact redirect URLs;
- keep Client Secret in an approved secret store and rotate it;
- request minimum provider scopes;
- map and test identity uniqueness, group/role assignment, deprovisioning,
  failure behavior, and a recovery admin path;
- avoid enabling a provider until the callback and account-linking behavior is
  tested.

The docs do not define supported providers, claim mapping, automatic role/group
mapping, MFA inheritance, account linking, or rotation behavior.

## Agent access tokens

Documented behavior:

- Generate a token when adding/configuring an Agent.
- Save it immediately because it is not stored for later display.
- It lets the Agent connect without a password.
- Removing the token or Agent prevents server access.

The capture/display step is one-time; the credential itself is not documented
as single-use. It remains the Agent's credential until it or the Agent is
removed.

Recommended practice (inference): one token per Agent and environment, transmit
it only at provisioning, store it in a secret manager or protected service
configuration, rotate on exposure/personnel change, and revoke on
decommissioning. The docs do not describe expiration, token scopes, multiple
active tokens, or a rotation-without-downtime sequence.

## Personal Access Tokens

Documented behavior:

- Other applications access AMI4 services through REST.
- A PAT is created from the user's profile/Identity account management page.
- It has a Name and selected scopes.

Recommended practice (inference):

- use a dedicated service identity if AMI4 supports the desired model;
- issue one PAT per consumer/environment/purpose;
- select the smallest scopes, store securely, and never put it in URLs or logs;
- inventory owner, purpose, issuance, expected rotation, and last use outside the
  token value;
- revoke on compromise/decommission and test replacement first.

The docs do not define scope names, token display/expiration/rotation, audit
events, or service-account support. Do not invent these.

## Device Key Management

Documented behavior:

- Device secrets are added at Device creation.
- Afterward secret information is accessed only through Key Management.
- A Key Management record has Description (new Device name), System title,
  Device, and Keys.
- Key types listed are Low Level Security password, High Level Security
  password, Unicast key, Broadcast key, and Authentication key.
- System title is used for pre-established connections and encrypted push
  messages.

Recommended practice (inference):

- do not place real key material in tickets, exported templates, sample code, or
  chat;
- restrict KMS access separately from routine meter operation;
- verify meter/Device identity and System title before entering keys;
- use unique keys where the meter/security architecture supports them;
- define dual-control, rotation, backup/recovery, and compromise procedures;
- validate a rotation on one Device before fleet rollout.

AMI4's page does not document encryption at rest, master-key protection,
rotation, import/export, audit events, backup, or disaster recovery. Do not call
the feature a hardware or external KMS without current evidence.

## Server and database settings

Documented behavior:

- Supported databases listed in the snapshot: MySQL, MariaDB, Microsoft SQL
  Server, and Oracle.
- System's database connection-pool size caps connections; documented default is
  10.
- System also configures Swagger, site email, and rows per page.
- AMI4 can run with dotnet or the documented Docker image examples.

Recommended practice (inference):

- give AMI4 a dedicated database and least-privilege database account consistent
  with schema migration/runtime needs;
- encrypt network connections, back up the database, and test restore;
- monitor pool saturation and database latency before changing pool size;
- change Threads, schedule concurrency, and pool size as a coordinated capacity
  model, one controlled step at a time;
- restrict or disable Swagger in production unless it has an explicit secured
  operational purpose;
- configure monitored outbound email before relying on registration/reset/report
  delivery;
- pin and verify container/runtime versions rather than copying `latest`.

The Quick Start database grants and development settings are examples, not a
least-privilege or production-hardening specification.

## Quick Start security caveats

The MySQL and MSSQL guides demonstrate local Docker startup. They include:

- Development environment and identity-key settings;
- local certificate mounting;
- a mutable `latest` AMI4 image;
- plaintext placeholder credentials in command lines;
- broad MySQL grant examples;
- inconsistent placeholder names, including MSSQL wording in the MySQL guide;
- a preview MSSQL image in the snapshot.

Recommended practice: never reuse those exact settings as a production design.
Verify current official images/runtime requirements; use managed secrets,
production certificates, network restrictions, pinned images, database backups,
and organization-approved identity configuration.

## Maintenance, Status, and updates

### Documented behavior

- Maintenance mode rejects user connections and presents a localized message.
- Status reports version, last start, uptime, and loaded Modules/versions.
- Cron checks for available Agents/languages/module work; manual checks are also
  documented for Agents and languages.
- Modules extend functionality; Extensions expand basic functionality.

### Recommended change window (inference)

1. Record Status, versions, module inventory, connected Agents, task backlog,
   and last successful read baseline.
2. Back up configuration/database and test that recovery material is usable.
3. Notify stakeholders and use Maintenance mode when appropriate.
4. Stop or pause new scheduled work using the capabilities actually available;
   the docs do not specify a global pause.
5. Make one version/module/configuration change.
6. Validate server health, login/access, Agent connectivity, manual read,
   schedules, REST consumer, and logs.
7. Exit Maintenance and monitor the next scheduled cycle.

Do not claim Maintenance mode stops Agents, Tasks, Schedules, APIs, or background
work; the page only says it rejects users from connecting.

## UI content and third-party code

Blocks may contain HTML; Scripts contain compiled C#; Modules/Extensions add
functionality. Treat all three as privileged change surfaces. Recommended
practice: restrict editors/installers, review provenance and code, stage changes,
record versions, and have a rollback. The documentation does not state HTML
sanitization, Script sandboxing, or Module/Extension signature verification.
