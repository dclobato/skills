---
name: sync-github
description: >-
  Replay release tags from an explicitly supplied local source repository
  into a local GitHub replica as one squashed commit per release, with
  optional path exclusions. Use when explicitly asked to sync release
  snapshots or publish their GitHub release notes. Not a full-history mirror;
  pushing and publishing releases require explicit authorization.
---

# Sync release snapshots to GitHub

Invoke explicitly with both local repository paths; there are no defaults:

```text
/sync-github <source-path> <replica-path> [--exclude relative-path]...
```

For example, `/sync-github ~/projects/app ~/public/app --exclude manual
--exclude .claude` omits two paths from every exported snapshot. Expand
user-provided home-directory shorthand and pass each argument separately.
Locate the scripts relative to this skill's directory, not the target project
or the current working directory.

## Inputs and behavior

The source supplies version-sorted tags and release trees. The replica's
`origin` must be an HTTPS or SSH `github.com` URL; derive `owner/repo` from
that remote. Report the target URL, current replica branch, and exclusions
before replaying anything. Do not change remotes to make a target fit.

Every source tag is treated as a release tag. Both repositories must already
share a tag whose filtered source tree matches the replica. The replica's
HEAD must point to its latest shared tag. This workflow updates an existing
replica; it does not initialize one. Subsequent tags must follow source
ancestry in version order.

The replica must be clean, including untracked and ignored files, because
replay replaces its working tree. Source and replica must be separate,
non-nested working-tree repositories. A dirty source is allowed: exports
read committed tags and never check out or modify the source.

Exclusions are optional, repeatable, literal repository-relative file or
directory paths. They apply recursively to a named directory. No globbing,
absolute paths, `.` or `..` components, or `.git` components are supported.
Use paths without trailing slashes. Without exclusions, export every file
in the tagged tree. The same exclusions must match the existing replica;
a changed exclusion set can cause a baseline mismatch requiring explicit
reconciliation before this workflow can continue.

For each pending tag, `sync.sh` writes its filtered tree into the replica,
creates one commit and an annotated tag, and preserves the source commit's
date. It uses the matching `## [version]` section of `CHANGELOG.md` when
present; otherwise it uses commit subjects since the previous tag. It strips
an initial `v` when looking up the changelog version. Other changelog formats
use the fallback. No branch name is assumed.

Dependencies are Bash, Git, tar, rsync, diff, find, and Python 3. Release
publication additionally needs curl and a configured Git credential helper
providing a GitHub token. Keep credentials out of reports and prompts.

## Preview and replay

Run the script with quoted paths, using its actual location:

```bash
bash <skill-directory>/sync.sh --dry-run <source-path> <replica-path> --exclude manual
```

Omit `--exclude manual` unless that exclusion was requested. The preview
verifies the existing baseline and lists pending tags without modifying
repositories. Review the pending tags and exclusions with the user and
obtain confirmation for replay unless already authorized in this session.
Then run the same command without `--dry-run`.

Stop on drift, missing prerequisites, or script failure. Do not overwrite
unexpected replica changes to force the operation through. A failure may
leave a partial replay; inspect and report its state before retrying.

After replay, independently confirm the newest filtered source tree matches
the replica, the replica is clean, commits and tags grew by the pending
count, and each annotated tag points to the corresponding new commit.
Report the source, replica, GitHub target, exclusions, and tags replayed.

## Push and release publication

The scripts never push. Give the user the push command with their actual
replica path and current branch, safely quoted:

```text
git -C <replica-path> push origin <replica-branch> --follow-tags
```

Push only when explicitly authorized in this session. Before pushing,
review the exact files and release notes being published; exclusions alone
do not establish whether the content is suitable for public access.

Once tags have been pushed, release creation is a separate authorized action:

```bash
bash <skill-directory>/releases.sh --dry-run <replica-path>
bash <skill-directory>/releases.sh <replica-path>
```

`releases.sh` requires the replica path and derives the target from its
`origin`. The preview performs authenticated reads but creates no releases.
Release notes come from each tag's commit message body, falling back to the
subject. Tags are processed in version order and new releases are marked
latest. Existing releases and unpushed tags are skipped. Verify publication
results and report failures rather than assuming a preview is offline or
that local tag creation published anything.
