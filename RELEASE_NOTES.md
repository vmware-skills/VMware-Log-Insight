## Unreleased — shared MCP failure contract dependency

Require vmware-policy >=1.26.0 and refresh its lock to 1.26.0. Failed MCP calls
retain their text and transport verdict while exposing structuredContent.vmware_error
with error and nullable hint. Successful business payloads and existing
Policy/RBAC, confirmation and audit behavior retain their contracts. Other
locked package versions are unchanged.

中文：Policy 声明下限及锁提升至已发布1.26.0。失败 MCP 帧保留原文本和失败标记，
新增统一 structuredContent.vmware_error（error、可空hint）；成功业务结果及既有
Policy/RBAC、确认和审计契约保持，其它锁定包版本不变。

<!-- weekly-highlights:2026-12-07:start -->
## This week — 7–13 December 2026

Based on main and published releases at the time of this update.

- No new runtime changes or GitHub release during 7–13 December. Existing log-query behavior is unchanged.
- The family release does not add new Log Insight APIs or platform compatibility evidence.

### 中文

- 12 月 7–13 日没有新的运行时代码变更或 GitHub Release，既有日志查询行为不变。
- 本次家族发布没有新增 Log Insight API 或平台兼容性验收。
<!-- weekly-highlights:2026-12-07:end -->

## v2.4.3 — Gemini extension packaging

Released 2026-11-09.

Add the root Gemini CLI extension manifest and discovery metadata, using the existing canonical skill and exact MCP package version. No duplicate skill entrypoint is introduced.

Runtime infrastructure operations, permissions, TLS defaults and confirmation behavior are unchanged. No new vSphere/VCF 9.x or live product compatibility is claimed. ClawHub skill and bundle verdicts are checked separately after publication; documentation corrections are not a clean-scan claim.

## v2.4.4 (2026-11-10) — Do not replay uncertain writes

Restrict transient HTTP transport/gateway retries to GET reads even with a supplied retry budget; writes may already have reached the service. Preserve bounded authentication recovery and teaching errors. This does not add Log Management 9.1 query/authentication support.

Validation: existing suites, complete CLI/MCP surface comparison, structural guard checks and security scanning; exact results are retained in the private release record. Live 9.1/Supervisor, PAIS, NSX and Horizon validation is not established by synthetic tests.

中文：本轮修复和重构范围见上述说明；保留既有 Policy、审计及确认门。合成测试不代表 9.1/Supervisor、PAIS、NSX 或 Horizon 正向真机验证。

## v2.4.2 — target proxy bypass and dependency security (2026-11-08)

* Update public author/project contact metadata to `zhouwei008@gmail.com`.

### system proxy bypass
* The Log Insight REST client now honors system proxy bypass rules for the configured origin while preserving TLS verification and CA environment settings.

## v2.4.1 — fixed against a real 8.18.7 appliance (VMware-AIops#45)

First run of every tool on real hardware (Aria Operations for Logs 8.18.7-25423541, ingesting ESXi and vCenter
syslog). Three of the seven tools failed on every call, because the tests mocked response shapes the appliance
never sends. The regression tests now replay responses captured from that appliance
(`tests/fixtures/li_8_18_7.json`).

* **`get_log_alert_history` returns real records.** Captured from a temporary alert that fired on 8.18.7 (then
  deleted): each record is `{triggerTimestamp, acknowledged, messages, ...}`. The code read keys a record does not
  have, so every row would have been `{timestamp_ms: null, info: ""}`. Rows are now `{timestamp_ms, acknowledged,
  message_count, messages}` (at most 3 events per record). History is paged by the appliance (up to 50), so a full page now
  says `truncated: true` with `total: null` instead of claiming to be the whole history.
* **`list_log_fields`, `list_log_alerts`, `get_log_alert_history` work.** 8.18.7 answers these with a bare JSON
  array; the code read it as an object and every call failed with `AttributeError: operation failed.` Field items are
  now `{name, internal_name, type}`. For a content-pack field `name` is the qualified
  `<pack namespace>:<display name>`, the only form a query accepts (verified on 8.18.7). These fields also carry
  `display_name` and `content_pack`. This costs one extra read of the content-pack list.
* **`aggregate_logs` bins have timestamps.** Bins carry `minTimestamp`/`maxTimestamp`; every `timestamp_ms` was
  `null`, so spikes could not be placed in time. Bins are now `{timestamp_ms, end_ms, value}`, oldest first.
* **`aggregate_logs` takes `field`** (CLI `--field`). UCOUNT, AVG, MIN, MAX, SUM, STDDEV and VARIANCE need one and
  answered HTTP 400 without it; COUNT and SAMPLE refuse one. Both are now checked before the call. An unknown field
  returns an empty series with a `note`. A SAMPLE bin's value (a raw event) is now sanitized.
* **`search_logs` fills `hostname`, `appname` and `procid`.** On 8.18.7 these carry a position in the event text
  instead of a value, and always came back as `""`.
* **`search_logs` returns at most 200 events and says when it lowers `limit`.** The cap was 20000 and silent; 20000
  events was a 16 MB result that took 31 s and was stored whole in the audit database.
* **Windows longer than ~24.8 days work.** The appliance reads `LAST` as a 32-bit millisecond count and answered
  HTTP 400; such a window is now sent as an absolute start time.
* `begin_ms` after `end_ms`, and a value that looks like epoch seconds, are refused with the fix.
* An alert id containing `/`, `?`, spaces or `..` is refused (`../version` used to reach `/version`). An unknown id
  (HTTP 404, or 500 for a non-UUID) now says "copy an exact id", not "retry".
* Errors say "run doctor" only when doctor can help (config, credentials, reachability). An unexpected error says it
  is not an input problem.
* `doctor` now reads `GET /fields` through the same code the tools use, so a broken query API no longer passes.
* **Roles: a target-limited role can use this skill.** The role resolver read a `name` field that this skill's
  target config does not have, so it raised on every call. Every call by a token whose role lists targets was
  refused as "cannot be resolved", and the audit row could not name the default target.
* A refused argument now logs one warning line; real failures keep their traceback.
* **Spikes are measured against quiet, not only against bursts.** The appliance omits bins with no events. For
  COUNT and UCOUNT those bins are now added back as 0 (`filled_empty_bins: true`), so a burst after a quiet stretch
  is reported as a spike.
* A content-pack field whose pack is missing from the pack list is marked `unresolved` with a note. Fields the
  appliance lists twice are listed once. A non-JSON answer (e.g. a proxy's login page) is reported as the
  appliance or proxy answering wrongly, not as an argument error.
* **An empty text search says why.** `text` matches whole words: on 8.18.7 `agt-w2` returned 0 events
  (`complete: true`) while `agt-w2*` returned 50+. When a text search without `*` matches nothing, `search_logs` and
  `aggregate_logs` now add a `note` suggesting the wildcard, instead of an empty result that reads as "no such logs".
* Docs: `search_logs` has no field-filter parameter (the docs said it had); `text` matches whole words, not
  substrings, and `*` is a wildcard; corrected token estimates.

## v2.4.0 — roles for network callers (HLD §18)

* Declares the role metadata vmware-policy ≥ 1.24.0 needs to apply **roles** to this server over HTTPS
  (HLD §18): how a missing target resolves. With an older vmware-policy nothing changes. Once an operator runs
  `vmware-audit roles enable`, a token's role decides which tools and targets it may use here; a refused call is
  audited as `denied`. See vmware-policy's README, "Roles for network callers".
* A target-limited role is checked against the same config the connection uses: the copy the server's connection manager loaded on its first connection. Edit `config.yaml` and restart for both to see the change.
* README and setup guide: one endpoint for several people or roles.

## v2.3.0 — calls on one target run side by side over HTTPS

When `vmware-log-insight mcp` serves the network (`--transport https` or `http`), calls no longer queue behind each other.
Calls that name the same target, or name no target, now run side by side instead of one at a time (HLD §16
D-13(2), via vmware-policy 1.22.0):

- Each call gets its own session to the Log Insight for as long as it runs, so two calls never share a login.
- Each target keeps up to `VMWARE_MCP_POOL_SIZE` sessions (default 2). Each session is a login on the target, so
  raise it only as far as the account's session limit allows.
- A call that finds every session busy waits at most 300 s for one, then fails with a message saying so.
- A session that has expired or stopped answering is closed and replaced the next time a call needs it.

stdio and the CLI are unchanged: one session per target, reused.

## v2.2.0 — serve MCP over HTTPS

`vmware-log-insight mcp` can now serve the network as well as stdio (HLD §16, via vmware-policy 1.21.0):

```bash
vmware-audit token create alice          # once per caller; shown once
vmware-log-insight mcp --transport https --host 0.0.0.0 --port 8443 \
    --cert server.pem --key server-key.pem --public-name mcp.example.com
```

Connect a client and manage callers (Claude Code shown; any MCP client with streamable HTTP and custom headers works):

```bash
claude mcp add --transport http vmware-log-insight https://mcp.example.com:8443/mcp \
    --header "Authorization: Bearer $VMWARE_MCP_TOKEN"
vmware-audit token list                  # names only
vmware-audit token revoke alice          # refused from its next request, no restart
```

* Every request needs `Authorization: Bearer <token>`; the server will not start without a token, refuses Host or
  Origin values outside `--public-name`, and checks itself (unauthenticated requests must get 401) before it
  binds. `--transport http` binds loopback only, for a TLS-terminating reverse proxy.
* Audit rows record the caller as `token:<name>` and the surface as `mcp-https`. Calls naming different targets
  run in parallel; calls naming no target run one at a time.
* stdio remains the default; the `vmware-log-insight-mcp` console script and `python -m` are unchanged.
* Everyone who can reach the endpoint acts with this server's account; run one endpoint per privilege level.
* Requires `vmware-policy>=1.21.0` and `mcp>=1.28`.

## v2.1.0 — `mcp --expose` options; the account is the boundary

`vmware-log-insight mcp` accepts the family's new `--expose` / `--allow-write` options (vmware-policy 1.20.0). This server has
no write tools, so `--expose read` offers the same tools as the default; the options exist so every server in the
family can be started the same way. `references/setup-guide.md` now says why the service account must itself be
read-only: an agent with a shell can reach the platform without this skill. Requires `vmware-policy>=1.20.0`.

## v2.0.0 — MCP tools renamed verb-first

**Breaking for MCP clients: all 7 tool names changed.** The family now uses one naming convention, verb
first (`list_…`, `get_…`, `search_…`), so an agent that learns one skill can guess the next. Where two skills
would otherwise ship the same name, a domain word is added: vmware-aria already has `get_alert` /
`list_alerts`, so this skill's alert tools are `log_` alerts.

| Old name (≤ 1.9.1) | New name (2.0.0) |
|---|---|
| `log_search` | `search_logs` |
| `log_aggregate` | `aggregate_logs` |
| `log_fields` | `list_log_fields` |
| `log_version` | `get_log_insight_version` |
| `alert_list` | `list_log_alerts` |
| `alert_get` | `get_log_alert` |
| `alert_history` | `get_log_alert_history` |

- Parameters, results and behaviour are unchanged (including the v1.9.1 query-constraint fix for issue #3).
  The audit log records the new names; CLI reads record their MCP twin's new name.
- **CLI commands are unchanged** (`vmware-log-insight search`, `aggregate`, `fields`, `alert list|get|history`).
- Deny rules in `~/.vmware/rules.yaml` written with old names keep working with vmware-policy ≥ 1.18.0 (it
  matches both names); `vmware-audit policy` lists any rule that now matches more.

## v1.9.1 — searches no longer fail with HTTP 400 (issue #3)

**Every `log_search` / `log_aggregate` call (and `vmware-log-insight search`) was rejected by a real appliance with
HTTP 400, while `doctor` passed.** The query builder sent each constraint as three path segments —
`timestamp/LAST/3600000`, `text/CONTAINS/error` — but Log Insight reads a constraint as a field followed by ONE
segment holding the operator and value separated by a space: `timestamp/LAST%203600000`, `text/CONTAINS%20error`.
`doctor` never builds a query, which is why it stayed green. Reported in
[#3](https://github.com/vmware-skills/VMware-Log-Insight/issues/3); the reporter's hand-written curl had the right
form.

* All constraints now use `field/<OPERATOR value>`: relative window, absolute `>`/`<` window, `text CONTAINS`, and
  every `(field, operator, value)` filter. `EXISTS` is sent as `field/EXISTS` (it previously got a trailing
  empty segment).
* The operator+value segment is percent-encoded as a whole, so a value containing `/` or spaces still stays one
  segment.
* New regression `test_constraint_wire_grammar.py` checks the path that actually leaves the HTTP client (not just
  the builder's string), including the exact request from the issue. Reverting the fix turns all three tests red.

**Dependencies.** `uv.lock` moves `pyjwt` 2.13.0 → 2.15.0 (supersedes Dependabot
[#2](https://github.com/vmware-skills/VMware-Log-Insight/pull/2); 2.15.0 carries an upstream fix for deeply nested
token payloads). `pyjwt` reaches this skill only transitively through `mcp`; the published wheel's requirements are
unchanged, so this only moves the locked dev/test environment.

## v1.9.0 — the MCP instructions name the configured targets

`initialize` hands the client this server's `instructions`, and for a skill whose every tool takes a target that
text is the only place the client learns which targets exist. Until now this one shipped a static description that never named them. The model then
called tools with no target, got whatever the default was, and answered confidently about the wrong system —
measured in vmware-monitor on 2026-09-15, where a standalone ESXi host was the default, so "how many VMs does the
vCenter have" was answered from that host.

The instructions now carry, built from the loaded config on every server start:

* **`Configured targets:`** — each configured target with its host, and which one answers when none is named.
* **`Choosing a target:`** — how to pick one from what the user asked, and to ask rather than guess when the
  request does not say and the targets would answer differently.

**A config that cannot be read is said out loud, not dropped.** On a machine that has not run `init` yet — every
new install — this server now reports `Configured targets: could not be read (FileNotFoundError) — run `vmware-log-insight doctor`.` instead of falling silent. A client shown no listing cannot
tell "this skill has no targets worth naming" from "this skill could not read them", and only the first reading
produces a confident answer about a system nobody chose. Only the error's type is included; its text quotes the
config path.

No tool, parameter or result shape changed. A new family gate (`mcp_instructions_name_targets.py`, in
`family_smoke`) probes every server under an empty HOME, so the check runs in the state a new user is in rather
than the one the developer happens to be in.

## v1.8.17 — CLI reads are audited

No CLI read wrote `~/.vmware/audit.db` — only MCP calls and CLI writes (`@guarded`) did. A live
`vmware-aria resource list` left the audit row count unchanged while the same read over MCP added a row.

Every CLI command that reaches Log Insight now passes the same `guard()` as its MCP twin and writes one
audit row under that tool's name (7 commands, `@audited`). Commands that reach nothing remote say so, with a reason (2, `@cli_local`).
A family gate now fails any CLI command that declares none of `@guarded` / `@audited` / `@cli_local`.

**Behaviour change:** a deny rule in `~/.vmware/rules.yaml` whose `operations` name a read tool now stops
that CLI command too, as it already stopped the MCP call.

Requires `vmware-policy>=1.15.0`.

## v1.8.16 — OpenClaw can load the skill

**OpenClaw could not show this skill to the model.** `metadata.openclaw.requires` listed
config *file paths* under `requires.config`, which OpenClaw reads as `openclaw.json` keys that
must be truthy — so the skill was "needs setup / not visible to the model" whatever was on disk
(verified on OpenClaw 2026.6.35). `requires.env` named an optional override and `requires.bins`
demanded a CLI that a plugin install (uvx) never has. `requires` is now `anyBins: [<cli>, "uvx"]`;
the variables are still declared, under `optional.env`.

**Install commands in the skill pin this release.** ClawHub reviews SKILL.md and references/,
not the package they install, so an unpinned `uv tool install` vouched for code nobody reviewed.
Every install command for this package in the skill now names this version.

**A config path written as `~/…` now resolves.** Every MCP example config and setup-guide snippet
sets `VMWARE_LOG_INSIGHT_CONFIG` to `~/.vmware-log-insight/config.yaml`, but MCP clients pass env values verbatim and the
path was used unexpanded, so copying the snippet gave "Config file not found" for a file that was
there. `~` is now expanded in the variable and in `--config`.

## v1.8.15 — one answer per .env, on every platform

`.env` permissions are decided by `vmware_policy.fsperms` instead of POSIX mode
bits. On Windows a single command printed both a red "has permissions 0o666
(should be 600). Run: chmod 600" from this hot path — where `chmod` does nothing
— and a green "this platform does not express file permissions as POSIX mode
bits ... run: icacls" from `doctor`, about the same file in the same run. `doctor`
had been moved to the three-state check and the path that runs on *every* command
had not. An unmeasurable platform is now silent here rather than loudly wrong.

## v1.8.14 — the test suite runs on a non-UTF-8 machine, and the guardrail tests with it


**The suite now runs on a cp936 machine.** Round 3 of the VCF 9 field testing ran
on Windows Server 2025 with locale cp936. Across the family four repos' suites --
1687 tests -- never executed at all, dying at collection reading our own UTF-8
sources, and 101 more failed the same way. Most of those were the tests that
verify the destructive-operation guardrails: the guardrails were fine, the tests
that check them could not open a file. On the UTF-8 CI every one of them was
green. A security test that cannot run is not a security test.

Every text read and write here names its encoding now, `tests/` included -- the
previous round fixed only the package, which is why this came back. A gate in
`family_smoke` scans both trees by AST, and the whole family's suites were re-run
under an ASCII locale to confirm: 15 of 15 green, from 1 of 15.

**`--help` no longer dies on a console that cannot encode it.** On any console
whose encoding cannot carry the characters in our own help text, `--help` exited
with a `UnicodeEncodeError` traceback -- unavailable exactly on the machines
where it is most needed. Four repos were affected; the handler is now relaxed in
all fifteen so a glyph degrades instead of killing the command.

**Its environment resolver no longer answers for other skills.**
`set_environment_resolver` wrote one process-global slot and twelve servers
registered into it at import time, so the last one won for all of them --
measured taking a `freeze-production-writes` rule from DENY to ALLOW on another
skill's production target. Registration is keyed by skill now (requires
vmware-policy 1.12.0).

**The `.env` permission check stopped being permanently red on Windows.** It was
POSIX-only, and `chmod 600` there exits 0 without changing any bits -- so
`doctor` printed a failure on every run with a remedy that could not clear it.
Three states now, via `vmware_policy.fsperms`: only a demonstrated exposure
fails, and "this platform cannot answer" says so and offers `icacls`.

**Unknown tool arguments are refused instead of dropped.** The schema declared
`additionalProperties: false` and the runtime accepted them anyway, so a filter
argument whose name a model guessed wrong returned the *unfiltered* result with
nothing to indicate anything had been discarded. Fixed in vmware-policy 1.12.0
and in force here.

Requires vmware-policy 1.12.0.

## v1.8.13 — text I/O declares its codec

Text I/O now declares its codec. Reading a UTF-8 file with no `encoding=` uses
the machine's locale codec, which on the cp936 hosts this family is aimed at is
not UTF-8. A gate fails the suite on any undeclared read from here on.

**The `vmware-policy` floor moves to >=1.11.0.** Policy 1.11.0 stops the engine
failing open: on a host whose locale is not UTF-8, reading `rules.yaml` raised a
decode error that was swallowed, and a `freeze-production-writes` rule came back
ALLOW. No new API is used here, so the floor could have stayed — it is raised
because leaving it low means a user resolving 1.10.0 keeps the permissive engine
and the fix never reaches them. One behaviour travels with it: on a host whose
rules file cannot be read, operations move from all-allowed to all-denied.
`VMWARE_POLICY_DISABLED=1` is checked above the rules, so the escape hatch does
not itself depend on them loading.

Also in this release: the suite no longer appends to the operator's real
`~/.vmware/audit.db`. It held over 30,000 rows dominated by tool names nobody
had invoked, including 1,400 entries for a destructive operation that never
happened — an audit trail carrying test fiction cannot answer the question it is
kept for.

## v1.8.12 — the schema an agent reads now carries the descriptions

Parameter descriptions reach the JSON schema for the first time. An MCP client
sees the schema, not the docstring, and this repo's coverage of `description`
and `additionalProperties` was 0% — while nearly every parameter was already
described in an `Args:` block no client ever receives.

Measured on a real VCF 9.1 estate, the gap produced a silent failure with no
error at any stage: a parameter name guessed wrong is discarded and the tool
returns the full unfiltered result; a value guessed wrong (`power_state=
"running"`) returns 0 rows where there were 11.

vmware-policy 1.10.0's `describe_tool_parameters` copies what is already
written, so the docstring is now load-bearing and the two cannot drift apart. It
removes the `Args:` block from the description once copied — both travel in
every `tools/list` response, so leaving it bills the same sentences twice
against the manifest's token budget. `additionalProperties` is closed: an open
schema is room for a model to invent arguments that are then silently
discarded, which is the other half of the same failure.

**The `vmware-policy` floor moves to >=1.10.0.** Older releases have no
`describe_tool_parameters`, and resolving one gives an ImportError at server
start rather than a missing feature.


## v1.8.11 — three things that could not work when followed

Found against a real VCF 9.1 estate.

**`verify_ssl: false` needed a package this skill never declared.** On a clean
install from PyPI, authenticating against a self-signed target — the VCF default,
and the entire reason that setting exists — died with `No module named
'urllib3'`. The import sat behind `if not target.verify_ssl:`, so it never ran
in this repo's own tests, and the development environment has no urllib3 either,
which is why it survived. The code it guarded was already inert: this client is
httpx, which does not use urllib3 and does not raise `InsecureRequestWarning`.
So it is removed rather than declared — declaring it would have made the clean
install work while keeping a line that does nothing.

**A 404 on login was diagnosed as a bad object id.** The remedy printed was
"list the parent collection first (e.g. `vmware-log-insight alert list`) and copy
an exact id". A login has no id, and `alert list` performs the very
authentication that just failed, so following the advice reproduced the error.
404 and 405 on the login endpoint now say what they actually mean: nothing
answers at that path — check host and port, and whether a proxy forwards
`/api/v2`. The message is deliberately terse, and a test asserts every
login-failure message survives the MCP layer's 300-character truncation intact,
because a message that loses its own closing remedy leaves the agent with a
diagnosis and no next step.

**`doctor` reported on a different config file from the one the tools load.**
With `VMWARE_LOG_INSIGHT_CONFIG` set it inspected the default path, found it
fine, and printed PASS. The precedence now lives in one `resolve_config_path`,
with a structural test keeping the callers from drifting apart again.

Also: `server.json` never started the MCP server — it carried only the package
identifier, so a registry client composed `uvx vmware-log-insight`, which runs
the CLI and exits.

## v1.8.10 — two wrong numbers: the server's own version, and the advertised tool count

Both defects were invisible to the test suites and both were user-facing.

- **The MCP server reported the SDK's version as its own.** `FastMCP` accepts no
  `version` argument and leaves the lowlevel server's at `None`; with it `None`
  the SDK answers `initialize` with its OWN version. Every skill in the family
  therefore told its client it was mcp 1.29.1 — a number that exists for no
  package here, and one that would change with an SDK bump and no code change of
  ours. Verified end to end rather than by reading: unset the field and a probe
  server reports the installed SDK's version; set it and it reports ours.

Also new: this repo is installable as a Claude Code plugin
(`/plugin install vmware-log-insight@vmware-skills`). The skill and its MCP server arrive in
one step; nothing is duplicated, the manifest points at the existing `skills/`
tree. family_smoke gained three gates — the server's reported version, the plugin
manifest's agreement with pyproject, and the advertised tool count against the
live registration.

## v1.8.9 — moved to vmware-skills org + MCP Registry namespace io.github.vmware-skills/vmware-log-insight

Repo transferred from github.com/zw008 to github.com/vmware-skills (redirects preserve old links).
MCP Registry server renamed to `io.github.vmware-skills/*`; the old `io.github.zw008/*` entry is deprecated.
All in-repo links updated. No functional code change on this line beyond the org move.

## v1.8.8 — test suite validated against the shipped Policy; docstring correction

Two developer-facing fixes:
- the `environment` config-field docstring now describes it accurately (an optional
  label a `deny` rule may scope to; the "warn now / refuse next major" gate was
  removed in 1.8.7)
- the regression suite now runs against vmware-policy 1.8.x's current shape (a stale
  test asserting the removed declared-environment enforcement is retired)

No runtime behavior change; this read-only skill is unaffected by the family's CLI
`@guarded` rollout.

## v1.8.7 (2026-07-21) — the skill-level read-only switch is removed; read/write authorization is the vCenter account's job (RBAC)

### Removed: `VMWARE_READ_ONLY` / `read_only:` — give the agent a read-only service account instead

The skill-level read-only switch is gone. It was enforced only on the MCP tool
registry, and any agent with a shell (every SKILL.md grants `allowed-tools: Bash`)
could reach the same change one CLI command away — so it withheld the *tool*, not
the *capability*. It was never a real boundary.

To run an agent read-only, give it a **read-only vCenter/NSX service account
(RBAC)**. Writes are then refused at the platform, un-bypassably, regardless of
surface or shell — the one place read/write control cannot be stepped around. A
config still carrying `read_only: true` is ignored, with a one-time warning that
names the replacement (no silent behavior change).

### Removed: approval tiers and the declared-environment gate (via vmware-policy)

The graduated-autonomy approval tiers (`confirm`/`dual`/`review`) and the "declare
an environment or be refused" baseline are removed — they only ever fired on the
rarest configuration while carrying the family's most complex machinery. Opt-in
`deny` rules and the maintenance window remain, and apply identically wherever a
tool runs.

### Added: offline / air-gapped install docs

The README now covers installing from source without editable mode (for older
`pip`) and building wheels to carry onto an air-gapped host — the modern PEP 517
layout has no `setup.py` by design, which is expected, not a missing file.

This release also carries the accumulated fixes staged since 1.8.5.

## v1.8.5 (2026-07-20) — the two fixes v1.8.4 announced now actually work

Four adversarial reviews of v1.8.4 found that both of its headline fixes were
incomplete in ways the release notes did not reflect. This release makes them
real. If you are on 1.8.4, this is the one to take.

### Fixed — a failure that was *returned* was still audited as a success

vmware-policy 1.8.4 added `report_tool_failure()` for tools that catch an
exception and return an error payload instead of raising. **No skill called it.**

Every string-returning tool therefore kept doing exactly what 1.8.4 said it had
stopped doing: writing `status=ok` to `~/.vmware/audit.db` for an operation that
failed, recording an undo token for a change that never happened, and telling the
circuit breaker the call succeeded so repeated failures never tripped it.

The surface this covered is not marginal:

| Skill | What was mis-audited |
|---|---|
| vmware-aiops | 25 of 49 tools, including **every undo-bearing write** — a failed `vm_power_on` left an undo token saying "power it back off" |
| vmware-avi | all 28 tools, including `vs_toggle` and `ako_restart` |
| vmware-storage | all 4 write tools |
| vmware-nsx | the 5 delete tools |

vmware-avi is worth calling out: before 1.8.4 its exceptions propagated and the
audit was correct. 1.8.4 caught them and returned a string, so **that release made
its audit trail worse than it had been.**

Skills whose tools already return dict payloads (vmware-monitor, vmware-vks,
vmware-aria, vmware-log-insight, vmware-harden, vmware-debug, vmware-pilot) were
already detected correctly. They gained a test proving it rather than a redundant
call.

### Fixed — narrowing `OSError` did not close the leak it was meant to close

1.8.4 narrowed the `_safe_error` passthrough because bare `OSError` let TLS and
DNS failures reach the agent with hostnames and certificate subjects in them.
That narrowing had no effect on the error it was written for:

```
ssl.SSLCertVerificationError → ssl.SSLError → OSError, ValueError
```

`ValueError` has been on every allowlist since long before 1.8.4, so a
certificate failure kept passing through — the commonest self-signed-certificate
failure in this family, carrying the hostname it was checked against. An
allowlist structurally cannot express "not this one".

Where `ssl.SSLError` can actually surface — the pyVmomi skills — it is now
reduced *ahead* of the allowlist. In the httpx skills TLS arrives wrapped as
`httpx.ConnectError`, and in vmware-avi as `requests.exceptions.SSLError`, so the
guard cannot fire there; in those skills the leak was the raw exception
interpolated into an already-allowlisted `*ApiError`, and that is now authored
text naming the config target and `verify_ssl` instead of the exception.

The missing-password error — this family's most common first-run failure, whose
entire remedy is the environment variable name it carries — keeps its message
through a narrow `ConfigError(OSError)` rather than the base class. Connection
failures are translated at the connection layer into an authored remedy that
names the target and the setting to change, with the raw detail left on
`__cause__` for the server log.

### Also fixed

- **vmware-vks**: the quickstart documented a password variable the code never
  reads — following `README.md` verbatim produced "Password not found". Five
  places, plus six references to a `doctor` command this CLI has never had, two
  descriptions promising fields the tools do not return, and eight teaching
  messages that `RuntimeError` was masking.
- **vmware-nsx**: an error cited `--route-advertisement`; the flag is `--advertise`.
- **vmware-pilot**: `get_workflow_status` told the model to call `approve` — a
  tool the read-only gate withholds — as the required next step; and a hint
  pointed at a filename that could never appear in that message.
- **vmware-aiops**: `vm_task_status` polling a *failed task* returned
  `{"state": "error", "error": ...}` from a successful read, which the new
  detection read as the call itself failing. The field is now `task_error`.
  **This is a breaking change for anything parsing that payload.**
- Several remedies that were still being cut by the 300-character cap the 1.8.4
  notes claimed to have addressed.

### Known and not fixed

`ConnectionError` remains one type from two sources in several skills — a
skill's own authored message and urllib3's `HTTPSConnectionPool(host=..., port=...)`
share it, and an allowlist cannot separate them. vmware-vks is converted; the
rest need their own domain type and are deferred rather than half-done.

## v1.8.4 (2026-07-20) — errors that teach, and tool descriptions a small model can route from

A capability eval was rolled out across the family and asked two open questions:
when a call fails, is the model told enough to fix it, and can it pick the right
tool from the description alone? Both answers were worse than anyone thought, and
in several places the reason was that the measurement was looking somewhere other
than where the model reads.

### Fixed — teaching messages were being discarded on the way to the agent

`_safe_error` reduces unrecognised exceptions to `"<Class>: operation failed."`
so raw API text, credentials in URLs and internal paths cannot reach an agent.
Its allowlist held only the builtin validation errors — so this skill's **own**
domain exceptions, the ones that exist precisely to carry a corrected next step,
had their messages replaced by their class names.

The effect was invisible from the CLI, which prints those messages in full.

The worst case was shared by nine skills: `config.py` raises exactly one
`OSError`, the missing-password error, whose entire remedy is the environment
variable name it names. An agent hitting an unconfigured target received
`OSError: operation failed.` and had nothing to act on. That is the family's most
common first-run failure, and it landed one release after the documented variable
names were corrected — so the message that would have unstuck the operator was
the one being thrown away.

The rule is now the property it always meant: **every exception this skill raises
on purpose passes through**, and only genuinely unplanned ones are reduced.
`RuntimeError` stays reduced — it is the generic catch-all and in several skills
carries raw upstream text.

### Fixed — error messages now carry the correction

Every message that reported a failure without saying how to recover was
rewritten: it names the offending value, gives an imperative remedy, and names
something concrete to act on — a tool that exists, a real CLI command, a config
file, an environment variable. Recovery becomes an instruction-following problem
rather than an inference one, which is what a weak model can still do.

Three classes of defect surfaced while doing it:

- **Remedies that were never delivered.** `_safe_error` truncates with no
  ellipsis, so a message longer than the cap loses its closing sentence
  silently. One message had been shipping at 396 characters against a 300-char
  cap — its remedy had never once reached an agent. Messages now lead with the
  remedy so a long interpolated value truncates the expendable detail instead.
- **Commands that do not exist.** One skill's error hints named a `doctor`
  subcommand it does not have.
- **Tools that do not exist.** A tool description pointed at two sibling-skill
  tools that had been renamed, and another named a tool that had moved to a
  different skill entirely.

### Improved — tool descriptions state when to use them and what to call next

The description is the API for a small model: an unstated routing rule is a
routing rule that does not exist, and a tool with no stated next hop is one the
model stops at. Descriptions now say when to prefer this tool over a sibling,
what shape comes back, the caveat that bites, and which tool to call after.

**Manifest size did not grow.** Descriptions load into every session, so the
routing clauses were paid for by cutting duplicated reference material —
repeated boilerplate, examples that restated the parameter list, and prose
copies of the pagination contract.

### Note

Every tool and CLI command named anywhere in this release was verified against
the live MCP registry and the live command tree, not against documentation.

## v1.8.3 (2026-07-20) — credentials resolve as a pair; documented env vars now exist

### Added — the per-target username can come from the environment

Adapted from [VMware-AIops#33](https://github.com/vmware-skills/VMware-AIops/pull/33) by
@wright-bench, with thanks. The password already resolved from an env var; the
username did not, so a deployment injecting credentials from a secret store
(systemd `EnvironmentFile`, container secrets, a vault sidecar) could externalise
only half of the pair — and a config-file username paired with an env password
from a different account logs in as nobody.

`<PASSWORD-KEY-PREFIX>_USERNAME` now overrides the `username:` in config.yaml,
using that skill's own password-key convention. Absent, config.yaml still wins;
nothing changes for anyone not setting it.

**Resolved on every access, like the password.** The contributed version read the
username once at load time while the password stayed a property, which
reintroduces exactly the split the override exists to prevent: a sidecar rotating
both halves mid-process moves the password and leaves the username behind. A test
pins that both halves resolve at the same moment.

### Fixed — documented credential variables that the code never read

Rolling the above across the family surfaced a separate defect: four skills
documented a password variable their own loader does not look up. An operator
following the documentation exactly — correct file, correct place, correct-looking
name — got "Password not found".

| Skill | Documented | Actually read |
|---|---|---|
| vmware-nsx | `VMWARE_NSX_<TARGET>_PASSWORD` for target `nsx-prod` → `VMWARE_NSX_PROD_PASSWORD` | `VMWARE_NSX_NSX_PROD_PASSWORD` |
| vmware-nsx-security | `VMWARE_<TARGET>_PASSWORD` | `VMWARE_NSX_SECURITY_<TARGET>_PASSWORD` |
| vmware-aria | `VMWARE_<TARGET>_PASSWORD` | `VMWARE_ARIA_<TARGET>_PASSWORD` |
| vmware-vks | `VMWARE_<TARGET>_PASSWORD` | `VMWARE_VKS_<TARGET>_PASSWORD` |
| vmware-avi | three different forms across three files | `<CONTROLLER>_PASSWORD` |

The prefixes genuinely differ per skill, so nothing could be fixed by
standardising a pattern — each repo's docs were corrected against its own code.
The code was left alone: changing a key would break every existing deployment.

`family_smoke.sh` now compares the credential variables named in each repo's docs
against the ones that repo's code builds, so the two cannot drift apart again.

## v1.8.2 (2026-07-20) — the MCP server moves into the package namespace

### Fixed — co-installing two skills broke all but the last one

Every skill shipped its MCP server as a **top-level `mcp_server` package**. Python
has one top-level namespace, so installing any two of them into one environment let
the second overwrite the first — silently, with no error and no warning.

    uv tool install vmware-aiops   ->  49 tools   (correct)
    uv pip  install vmware-aiops   ->  27 tools   (Monitor's read-only server)

vmware-aiops depends on vmware-monitor, so this was not an edge case: **every pip
install hit it**, and the operator got 27 read-only tools where 49 were expected,
with all 35 write tools missing. Docker images, shared MCP hosts and CI runners that
install more than one skill were affected the same way.

The server now lives at `vmware_<skill>/mcp_server/`, a name only this package can
claim. Introduced 2026-02-26; it survived 70 releases because every test ran against
a single package in its own repo, where the local directory shadows site-packages —
the conflict was invisible by construction.

**Migration.** Console scripts are unchanged: `vmware-<skill>` and
`vmware-<skill>-mcp` work exactly as before, as does `"command": "vmware-<skill>",
"args": ["mcp"]` in an MCP client config. Only a direct `python -m mcp_server`
breaks; use `python -m vmware_<skill>.mcp_server`.

### Added — `references/agent-guardrails.md` in every skill

The operating rules for local and small models (Llama 3.3 70B, Qwen, Mistral via
Goose / Ollama / OpenShift AI) existed in two skills. They now ship in all 13, each
with its own tool counts and failure modes, and are linked from every SKILL.md.

### Changed — Python floor is 3.10 across the family

vmware-debug and vmware-log-insight demanded 3.11 on the grounds that FastMCP schema
reflection was unreliable on 3.10. That was the symptom of PEP 604 `X | None` in the
server's own signatures, fixed in 1.8.0. 3.10 was verified end to end on 2026-07-19 —
every tool's schema built, zero failures — so the stricter floor was rejecting a
version that works.

## v1.8.1 (2026-07-19) — read-only mode reaches the surfaces that teach it

v1.8.0 put read-only mode in the code and documented it in the README only.
Every other layer was empty, and each serves a different reader: SKILL.md is what
the agent loads, setup-guide is what an operator reads while configuring, `doctor`
is where they verify it took. The gap had two concrete costs.

An agent read SKILL.md, called a write tool the gate had withheld, and got nothing
back — with no way to learn that the absence was a deliberate lockdown rather than
a fault. It reads as a broken tool, so the model retries or hunts for a workaround.

An operator who set the switch had no way to confirm it. The only signal was a line
in the MCP server's start-up log.

### Added — the feature is now documented where each reader looks

- **SKILL.md** — a short section telling the agent that a missing write tool is a
  lockdown, not a fault: name the blocked operation, do not retry, do not route
  around it.
- **references/setup-guide.md** — the operator's view: how to enable it, the
  precedence chain, and how to verify.
- **references/capabilities.md** — which tools the gate withholds.

### Added — `doctor` reports the read-only state

`vmware-log-insight doctor` now shows whether read-only mode is on, **which** of the three
switches decided it, and the value as written. A typo'd value (`ture`) is called
out as a typo rather than reported as a confident ON — it resolves to on, which is
fail-closed but almost never what was meant.

The resolution runs through `vmware_policy.read_only_status()` rather than a local
copy of the precedence chain: a doctor that disagrees with the gate it reports on is
worse than no doctor. Requires `vmware-policy>=1.8.1`.

## v1.8.0 (2026-07-18) — read-only mode, working policy defaults, declared environments

Family release driven by [VMware-AIops#31](https://github.com/vmware-skills/VMware-AIops/issues/31),
where an operator running Llama 3.3 70B (Goose / OpenShift AI, on-prem H100) had to
hand-write 17 prompt guardrails to make tool calling reliable. A prompt is advisory — a
model can ignore it. Every guardrail that could move into the harness has.

### Added
- **Read-only mode.** Set `VMWARE_READ_ONLY=true` (or `VMWARE_<SKILL>_READ_ONLY`, or
  `read_only: true` in config.yaml) and every write tool is removed from the MCP registry
  at start-up. `list_tools()` never offers them, so the model cannot call what it cannot
  see. **Off by default** — nothing changes unless you turn it on. Fail-closed: if the
  mode is requested but cannot be guaranteed, the server refuses to start rather than
  running open.
- **`environment:` on each config target**, declaring which environment it is
  (production / staging / lab). Policy rules scope by this value.

### Added — list results now state whether they are complete

Every `[READ]` list tool returns the family envelope instead of a bare array:

    {"items": [...], "returned": 50, "limit": 50, "total": 213,
     "truncated": true, "hint": "Showing 50 of 213. Raise limit or narrow the query..."}

This closes the reported failure where long responses were summarised as "no data
returned": a bare list gives a model no way to tell a complete answer from page one, so
it guessed. `truncated: false` now positively states completeness — including when
`items` is empty, which means "checked, found none", not "the call failed".

- **3 tool(s) converted** across ops, MCP and CLI. Real totals at no extra cost: the appliance returns each collection in one GET and the
  limit was applied client-side, so the match count was already in memory. `alert_list`
  counts matches, respecting `name_filter`.

### Changed — migration, read this
- **Approval tiers now actually run.** They shipped in v1.6.0 but the engine only ever
  read `~/.vmware/rules.yaml`, and a fresh install has no such file — so every deny rule,
  maintenance window and approval tier had been inert on every install that never
  hand-authored one. A packaged baseline now loads when you have written no rules of your
  own. Writes at medium risk and above are stamped with their tier in the audit log;
  irreversible work and guest execution against a target declared `production` require a
  named approver via `VMWARE_AUDIT_APPROVED_BY`.
- **`environment:` will become required for writes.** Today a state-changing operation
  against a target that declares none still runs and logs a warning. **The next major
  release refuses it.** Declare it now and that upgrade is a no-op:

      targets:
        prod-vc01:
          host: vc01.corp.local
          environment: production

  Read-only operations are never affected, in this release or the next. Check what applies
  to your targets before upgrading: `vmware-audit policy --operation vm_delete --env <env>`.

### Fixed
- **Policy glob patterns with a leading wildcard silently matched nothing.** A rule written
  `operations: ["*_delete"]` parsed fine, read correctly, and never fired — only a trailing
  `*` was honoured. Now full glob matching, for operations and environments alike.
- Config-path overrides (`VMWARE_<SKILL>_CONFIG`) are honoured when reading `read_only`
  and `environment`, so a setting in a custom config file is no longer silently ignored.

### Notes
- Requires `vmware-policy>=1.8.0`; publish that package first.
- `vmware-audit policy` reports which rules are in force and where they came from —
  including the case where your rules file exists but failed to parse, which previously
  looked identical to "policy is working".

## v1.6.1 (2026-06-24) — initial release

First release of **vmware-log-insight**: read-only log search and aggregation for
VMware Aria Operations for Logs (vRealize Log Insight). The centralized-log data
source for the VMware skill family.

### Added
- **7 read-only MCP tools**: `log_search` (time-window + text + filter event
  search), `log_aggregate` (COUNT/UCOUNT/AVG/… time series with z-score spike
  detection), `log_fields`, `log_version`, `alert_list`, `alert_get`,
  `alert_history`.
- **Typer CLI** mirroring the tools: `search`, `aggregate`, `fields`,
  `alert list/get/history`, `doctor`, `mcp`, `version`.
- **Session auth** (`POST /api/v2/sessions`, Bearer token, TTL refresh) with
  **centralized HTTP error translation** to teaching `LogInsightApiError`
  (status + path + fix hint); transient 502/503/504 + transport errors retry once,
  401 re-auths once, 4xx are not retried (CLAUDE.md 错误恢复三层 / 踩坑 #37).
- **Path-encoded constraint builder** with human duration shorthand ("1h", "30m",
  "7d") and URL-escaped values; never issues an unbounded query (defaults to last hour).
- **`.env` password obfuscation** built in from day one: plaintext `*_PASSWORD`
  auto-rewritten to grep-safe `b64:` via python-dotenv's own parser (obfuscation,
  not encryption; secret-manager injection documented). CLAUDE.md 踩坑 #38.
- **Spec-conformance test** (踩坑 #36): AST-scans every HTTP call against the
  official API index in `tests/eval/spec/` so a hallucinated endpoint fails CI.
- Regression evals: MCP tool exposure (踩坑 #34), read-only invariant, b64 parity.

### Notes
- Strictly **read-only** — no ingest/write tools.
- Exact v2 response schemas are parsed defensively across documented wire variants;
  confirmation against a live appliance's `/rest-api` reference is tracked in BACKLOG
  (same real-hardware-verification status as VKS `/wcp/login`).