---
description: Bump workspace and affected internal versions, refresh docs and changelog, commit, tag and push (Conventional Commits)
argument-hint: <semver, e.g. 1.4.0 — omit to derive from commits>
allowed-tools: Bash(uv:*) Bash(uvx:*) Bash(git:*) Bash(mypy:*) Bash(ruff:*) Bash(set:*) Bash(clients/animator-remote/tools/build-apk.sh:*) Bash(docker:*) Bash(cp:*) Bash(ls:*) Read Edit Write
disable-model-invocation: true
---

## Context
- Requested version (may be empty): $ARGUMENTS
- Current version: !`grep -m1 '^version' pyproject.toml`
- Last tag: !`git describe --tags --abbrev=0 2>/dev/null || echo "none"`
- Suggested next version (derived from commits): !`uvx git-cliff --bumped-version 2>/dev/null || echo "unknown"`
- Working tree: !`git status --short`
- Commits since last tag: !`git log $(git describe --tags --abbrev=0 2>/dev/null || echo HEAD)..HEAD --oneline`

## Preflight (abort with a clear message if any check fails)
1. Resolve the target version:
   - If $ARGUMENTS is non-empty, the target is $ARGUMENTS.
   - Otherwise, the target is the suggested next version above (strip any
     leading "v"). If that value is "unknown" — meaning git-cliff could not
     derive a bump (e.g. no relevant commits since the last tag) — STOP and
     ask the user to supply a version explicitly.
   - State the resolved target and how it was obtained (given vs. derived),
     and ask the user to confirm before proceeding.
2. The resolved target is valid semver (MAJOR.MINOR.PATCH).
3. The resolved target is strictly greater than the current version.
4. Tag v<target> does NOT already exist (`git tag --list v<target>`).
5. The working tree state is acceptable to include in the release commit.

## Internal versions (before quality gates)

Feature work leaves internal version markers unchanged. This release workflow
owns their increments; do not perform a release merely because the user asks
to inspect versions or edit this skill.

Read [the internal version inventory](references/internal-versions.md). Compare
the complete release candidate with the last release tag, including committed,
staged, unstaged, and intended new files. With no prior tag, retain initial
versions and document that baseline. Search for newly introduced version
markers as well as those in the inventory.

- Review each marker's trigger, not just changes to its declaration. For
  example, the render audit includes templates, print CSS, print JavaScript,
  and the shared Markdown pipeline; a rules audit includes its callers and
  data queries.
- Increment each affected marker once relative to its last released value,
  retaining its type. Multiple feature commits affecting one marker require
  one increment. Leave unaffected markers unchanged. If a feature already
  incremented one, reconcile it to the single intended release increment
  rather than incrementing again; never rewrite historical thresholds.
- For format and protocol changes, review readers, writers, supported-version
  declarations, typed literals, fixtures, migrations, and documentation
  together. Preserve released meanings and compatibility policy; an integer
  increment alone is insufficient. If compatibility work is missing, stop and
  report it instead of inventing a migration during release preparation.
- Stage the marker changes with the release and report which changed, their
  old/new values, and why. New markers keep their initial version.

These planned version changes and their version-dependent expectations must
be complete before the checks below. The quality-gate rule against fixing
failures still applies; do not use this step to make unrelated code changes.

## Quality gates
6. Run: `uv run ruff format .`, `uv run ruff check .`, `uv run mypy .`.
7. Run the full test suite. If anything is red, STOP and report the failures.
   Do not modify source or tests to make them pass — this command does not
   fix code. Return control to the user.

## Documentation freshness (before the release commit)

A release must not ship a roadmap that disagrees with Gitea. It is refreshed
here so the corrections land *inside* the release commit, not in a follow-up.

8. Rewrite `ROADMAP.md` so it matches the current Gitea issues.

   `ROADMAP.md` is hand-written prose, not generated, so this is an editing
   task rather than a command. Read the open issues per module label and
   reconcile every claim the roadmap makes. It goes stale silently — its
   sections keep naming items that have since been implemented — so verify, do
   not skim:

   - Each `## <section>` against the open issues carrying that module's label:
     the item summaries it gives, and whether any have since closed. An item
     that was implemented must leave the section prose.
   - New issues that appeared in a section since the last release must be
     described.
   - Whether an issue is an accepted contract or carries the `idea` label; the
     roadmap distinguishes the two.
   - Every label-filter link still points at the right label id.

   Keep the roadmap a reading guide: a short paragraph per section plus the
   label-filter link, never a copy of the contracts themselves, and never a
   count or a link to an individual issue — both are copies of what Gitea
   already answers.

9. If `ROADMAP.md` changed, it is part of this release and must be staged
   into the release commit below. Mention the refresh in your report.

## Release
10. Set the version to <target> in pyproject.toml (root and any workspace
    member that carries its own version).
11. Regenerate the lockfile: `uv lock`.
12. Sync the environment: `uv sync --all-packages --reinstall`.
13. Rebuild the animator remote client so the shipped APK carries the new
    version, and keep a copy named for the release. Check the host architecture
    with `uname -m` first. On `x86_64` (amd64), use the local build below.
    On `aarch64` (arm64), use the [native AMD64 remote build](#native-amd64-remote-build)
    instead; do not start an emulated SDK install by default.

    ```bash
    clients/animator-remote/tools/build-apk.sh --debug
    cp clients/animator-remote/app-debug.apk animator-client-<target>.apk
    ```

    Order matters: `app/build.gradle.kts` reads `versionName` from the root
    `pyproject.toml` and derives `versionCode` from it, so this must run after
    step 10 and can never run before it.

    The build runs in Docker (`noca/animator-remote-build`) and needs a local
    daemon; the first run downloads roughly 1 GB of Android SDK, later runs
    take a couple of minutes. The script prints each artifact it links into
    `clients/animator-remote/`, which is where `app-debug.apk` comes from —
    confirm that line appeared rather than assuming the copy is fresh.

    Then assert the version the APK actually carries, rather than trusting that
    a green build read the right one:

    ```bash
    docker run --rm -v "$PWD:$PWD" -w "$PWD" \
        "${NOCA_ANDROID_BUILD_IMAGE:-noca/animator-remote-build}" \
        aapt2 dump badging animator-client-<target>.apk | grep '^package:'
    ```

    The line must report `versionName='<target>-debug'` and a `versionCode` of
    `major * 10000 + minor * 100 + patch` — 21.2.0 gives `210200`. Anything
    else means the Gradle build did not read the root `pyproject.toml` you just
    edited: a stale copy, or a fallback to `-PanimatorRemoteVersion`. Treat a
    mismatch exactly like a failed build.

    The image already carries `aapt2`, so this needs no host Android SDK and no
    keystore. It is a plain `docker run` rather than a `build-apk.sh` flag
    because the script's only non-Gradle entry point, `--shell`, is
    interactive. The `-debug` suffix on `versionName` is expected, and the
    animator's client gate admits it — see `_VERSION_RE` in
    `animator/models/client_version.py`, whose grammar names this exact form.

    The **debug** variant is deliberate: it needs no release keystore, so a
    version bump never depends on a secret being present on the machine. It
    carries `applicationIdSuffix = ".debug"`, so it installs alongside a signed
    release build and cannot update one. Cutting the signed `app-release.apk`
    that operators install remains the manual procedure in
    `clients/animator-remote/README.md`.

    If the selected build path fails — no Docker daemon, a Gradle error, or a
    version Android rejects (non-semver, or a minor/patch past 99, fails the
    Gradle build by design rather than shipping a version code that sorts
    wrongly) — STOP and report it. Do not commit and do not tag: a release
    whose client cannot be built is not a release. Fixing it is the user's
    call, not this command's.

    The root-level `animator-client-*.apk` copies and generated client build
    artifacts are gitignored, so none reaches the release commit.

14. Prepend the new release section to the changelog:
    `uvx git-cliff --tag v<target> --unreleased --prepend CHANGELOG.md`.
15. Capture the release notes for the commit/tag body (this release only,
    no header/footer) into a temporary file:
    `uvx git-cliff --tag v<target> --unreleased --strip all > <notes-file>`.
16. Create the release commit `chore(release): v<target>` using those notes
    as the commit body — subject line, blank line, then the notes, passed via
    `git commit -F <file>` rather than repeated `-m` flags, so the Markdown
    survives verbatim. Stage `ROADMAP.md`, when it changed, along with the
    version, internal marker, and changelog changes.
17. Create an annotated tag from the same file:
    `git tag -a v<target> --cleanup=verbatim -F <notes-file>`.

    `--cleanup=verbatim` is REQUIRED. `git tag` defaults to `--cleanup=strip`,
    which deletes every line beginning with `#` — silently removing the
    `## [<target>]`, `### Features`, and `### Bug Fixes` headings and leaving
    the tag body as unlabelled bullet groups. (`git commit -F` is unaffected:
    it defaults to `whitespace`, which strips nothing.) Passing the notes
    inline with `-m` has the same failure plus shell-quoting hazards from the
    backticks in commit subjects.
18. Verify the tag body survived before publishing:
    `git for-each-ref refs/tags/v<target> --format='%(contents)'` must still
    show its headings, and `git rev-parse v<target>^{commit}` must equal
    `HEAD`. An unpushed tag can be corrected with `git tag -d` and recreated.

## Native AMD64 remote build

Google's Linux Android SDK tools are built for x86-64. The pinned command-line
tools delegate to a native Android CLI that fails on an ARM64 Linux container;
even under QEMU the installer may hang or report spurious repository errors.
Avoid rebuilding the SDK under emulation when a native AMD64 Docker host is
available. The v27.1.0 APK build verified this path on the configured SSH
host `bacuri`, which already had the AMD64 build image.

For step 13 on ARM64, propose `bacuri` (or another user-selected native AMD64
host) and obtain authorization before connecting or transferring files. Run
all commands from the **release worktree**, after editing its root version.
Do not use the remote host's existing checkout, which may contain another
version or uncommitted work.

1. Verify over SSH that the host reports `x86_64` from `uname -m`, Docker
   reports `amd64`, and there is available disk space. Check whether
   `noca/animator-remote-build` already exists; the normal build script builds
   it if absent. Create a fresh remote directory with
   `mktemp -d /tmp/noca-release-XXXXXX` and capture its returned path.
2. Transfer only the release candidate's Android client sources and root
   `pyproject.toml`. For a committed client tree, use
   `git archive HEAD clients/animator-remote pyproject.toml` piped over SSH to
   `tar -xf - -C <remote-dir>`, then copy the **edited** root
   `pyproject.toml` over it with `scp`. If the candidate includes intended
   uncommitted Android source changes, also transfer those exact changes
   (including deletions); verify the remote inputs match the candidate.
   Never transfer a signing keystore, local credentials, unrelated work,
   or pre-existing APKs/build caches.
3. From the isolated remote directory, execute the same step 13 debug build
   and artifact-copy commands. Require the `Linked into ... app-debug.apk`
   output and a successful exit; verify the artifact there using the same
   step 13 `aapt2 dump badging` command and exact versionName/versionCode
   assertions. Compute `sha256sum animator-client-<target>.apk` on the host.
4. Use `scp` to retrieve that exact APK into the **local release worktree's**
   root, named `animator-client-<target>.apk`. Compare its SHA-256 to the
   remote result. Only after both version and checksum checks succeed
   continue to steps 14–18.

A failed remote build, invalid version, failed transfer, or checksum mismatch
is a failed release gate: STOP without creating the release commit/tag.
Do not install or change the host toolchain or retry on another host without
authorization. Leave the remote temporary directory available for diagnosis;
remove it only when requested.

## Publish (confirm before running)
19. Ask the user to confirm the push. On approval: `git push --follow-tags`.
