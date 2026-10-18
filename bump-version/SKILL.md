---
name: bump-version
description: >-
  Prepare a NOCA uv-workspace release: update versions, refresh the roadmap
  and changelog, rebuild the Android client, validate, commit, and tag.
  Use when explicitly asked to prepare or publish a NOCA release; confirm
  before pushing. Not a generic version-bump workflow for other projects.
---

# Prepare a NOCA release

Invoke explicitly as `$bump-version` or `/bump-version`, optionally followed
by a semantic version such as `1.4.0`. Omit the version to derive it from
commits. Treat that input as `$ARGUMENTS` throughout this workflow.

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
    version, and keep a copy named for the release:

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

    If the build fails for any reason — no Docker daemon, a Gradle error, or a
    version Android rejects (non-semver, or a minor/patch past 99, fails the
    Gradle build by design rather than shipping a version code that sorts
    wrongly) — STOP and report it. Do not commit and do not tag: a release
    whose client cannot be built is not a release. Fixing it is the user's
    call, not this command's.

    Both the root-level `animator-client-*.apk` copies and everything under
    `clients/animator-remote/` are gitignored, so nothing here reaches the
    release commit.

14. Prepend the new release section to the changelog:
    `uvx git-cliff --tag v<target> --unreleased --prepend CHANGELOG.md`.
15. Capture the release notes for the commit/tag body (this release only,
    no header/footer) into a temporary file:
    `uvx git-cliff --tag v<target> --unreleased --strip all > <notes-file>`.
16. Create the release commit `chore(release): v<target>` using those notes
    as the commit body — subject line, blank line, then the notes, passed via
    `git commit -F <file>` rather than repeated `-m` flags, so the Markdown
    survives verbatim. Stage `ROADMAP.md`, when it changed, along with the
    version and changelog changes.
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

## Publish (confirm before running)
19. Ask the user to confirm the push. On approval: `git push --follow-tags`.
