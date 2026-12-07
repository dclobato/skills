# Internal version inventory

Use this inventory during release preparation to decide which markers need
one increment relative to the last release. Do not increment every marker on
every release. Read current values from source; the inventory deliberately
does not duplicate them. Update this list when adding or removing a marker.

## Cache and rendering versions

These markers invalidate derived data. Review both the producer and consumer,
including indirect rendering and calculation dependencies.

| Constant | Source | Increment when |
| --- | --- | --- |
| `RENDER_TEMPLATE_VERSION` | `shared/services/render_spool.py` | Templates, print CSS/JavaScript, shared Markdown rendering, or other renderer changes alter PDF output for the same job input. |
| `LAYOUT_VERSION` | `web/services/contest_event_service/report.py` | Contest event report PDF data or layout changes for the same job. |
| `PAYLOAD_VERSION` | `shared/services/contest_report_cache.py` | Contest report payload shape or meaning changes, including report/chart calculations that can reuse an old cache key. |
| `_VERSION` | `web/services/submissions_history_cache.py` | Submission-history snapshots change shape or meaning, including data-builder changes that can reuse an old cache key. |
| `SNAPSHOT_VERSION` | `shared/services/scoreboard_cache.py` | Scoreboard snapshots change shape or meaning, including ranking, penalty, freeze/release, or view-serialization changes that can reuse an old key; changes to the policy fields folded into the key fingerprint do not need it. The per-contest purge uses the same prefix helper; update the tests that spell out `scoreboard:v<N>:`. |

## Formats and protocols

These versions describe persisted or exchanged contracts. Increment only for
an actual contract change, preserving existing meanings and reviewing the
compatibility rules. Supporting readers, writers, typed literals, fixtures,
and migrations must agree with the new version.

| Constant | Source | Contract |
| --- | --- | --- |
| `FORMAT_VERSION` | `shared/services/problem_package/constants.py` | Exported problem ZIP metadata, members, and field semantics. |
| `JOURNAL_VERSION` | `shared/services/problem_package/journal_model.py` | Durable import/promotion recovery journal. |
| `FORMAT_VERSION` | `web/services/contest_backup_service/models.py` | Contest backup ZIP layout and restoration semantics. |
| `_FORMAT_VERSION` | `web/services/problem_set_service.py` | Public problem-set archive's top-level manifest; independent of embedded problem ZIP versions. |
| `REVEAL_STATE_VERSION` | `animator/models/reveal_session.py` | Persisted reveal state and recovery compatibility. |
| `REVEAL_EVENT_VERSION` | `shared/reveal_schema.py` | Reveal event wire schema. |
| `PROFILE_SCHEMA_VERSION` | `shared/services/valkey_service/autojudge_profile.py` | Autojudge runtime profile JSON published with worker presence (#407): field names, units, the per-role identity object and the `started_at` binding. Readers treat any other schema as `INVALID`, so autojudges and readers of different schemas coexist without misreading. Adding an optional field that old readers ignore and new readers default to unknown does not need it. |
| `ARENA_API_VERSION` | `arena/api/version.py` | Public Arena REST API contract (OpenAPI `info.version`, see `docs/API.md`), independent of the NOCA version. MAJOR must equal the URL version (`/v1`) and changes only with a new `/v<N+1>` router for an incompatible change; MINOR for backward-compatible additions (new operations, optional request fields, new response fields); PATCH for description-only changes. Keep the initial contract at `1.0.0` through NOCA v27.2.0 (its first public release); only thereafter increment once per release relative to the published contract. |

## Calculation contracts

These markers identify the rules that produced stored or resumable results.
Review their full dependency surface, not only the declaring file.

| Constant | Source | Increment when |
| --- | --- | --- |
| `BADGE_RULES_VERSION` | `shared/services/arena_badges.py` | Rules, thresholds, anchors/time zones, population SQL, staging schema/content, page order, or cursors change what a pending badge pass depends on. |
| `ENGINE_ADAPTER_VERSION` | `similarity/engine/types.py` | Dolos parameters, source-comparability policy, tie-breaking, language mapping, or other adapter changes alter scores, witnesses, or emitted pairs for the same input. |

## Values with a different lifecycle

These values are not independent release counters and must not be blindly
incremented by this skill.

- The root `pyproject.toml` supplies the workspace release version. Workspace
  members resolve it dynamically. `APP_VERSION`, `SERVER_VERSION`, Android
  `versionName`/`versionCode`, and asset query strings derive from it; update
  the root metadata, lockfile, environment, and client build as the skill
  already directs, without replacing runtime lookups with literals.
- Historical thresholds stay fixed: `LEGACY_FORMAT_VERSION` and
  `PER_RUN_TIME_LIMIT_VERSION` in problem packages; `REJUDGE_AUDIT_VERSION`,
  `TASK_AUTO_CONCLUDED_VERSION`, and `PER_RUN_TIME_LIMIT_VERSION` in backups.
  Add a new threshold for a new historical boundary instead of moving an old
  one. `SUPPORTED_FORMAT_VERSIONS` and `SUPPORTED_JOURNAL_VERSIONS` are
  compatibility sets to review, not counters to increment.
- `VALIDATED_DOLOS_VERSION`, language/compiler versions, container build
  arguments, Gradle/plugin/library versions, and fetched vendor versions are
  dependency pins. Change them through their dependency-upgrade workflows.
- Encryption-key version labels (`DEFAULT_VERSION` in
  `scripts/secrets_config.py`, `ACTIVE_ENCRYPTION_VERSION`, and version
  prefixes/separators) belong to key rotation and ciphertext compatibility.
- `SESSION_VERSION_MODULUS`, `PENDING_2FA_SESSION_VERSION_CLAIM`, and
  `CLIENT_VERSION_*` header, validation, and error constants are protocol or
  authentication parameters, not release counters. Per-user session versions
  and per-entity generation values change at runtime.
- Test client-version examples and version-matching regular expressions are
  fixtures and parsers; change them only when their tested contract changes.
