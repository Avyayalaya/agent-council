# Release status and upgrading

Source on the default branch, a version tag, a GitHub Release and the code
loaded in your client are different states.

| Version line | Contents and status |
|---|---|
| Plugin/APM 0.1.5; Python 0.1.0 | Published source through PRs #6, #7 and #8: review/runtime improvements, task records, reports and the article website. The December 8 assessment found no published GitHub Release; latest visible tag was v0.1.4. |
| Plugin/APM 0.1.6; Python 0.1.1 | Unreleased document-host candidate. One bounded Windows/Copilot path completed; see the [recorded example](../examples/document-workflow/README.md) and its checker limitation. This is not a tag or GitHub Release. |

Use the repository's [Releases](https://github.com/Avyayalaya/agent-council/releases)
and [tags](https://github.com/Avyayalaya/agent-council/tags) for live publication
state. The changelog's candidate entry alone does not publish an artifact.
The [prepared v0.1.6 notes](release-notes-0.1.6.md) are for a future prerelease
after review, merge and separate publication authorization.

## Choose the installation you intend to run

For a source installation, select the reviewed commit or published tag in a
clean clone, use its own Python environment, and install with
`python -m pip install -e .`. The source's `pyproject.toml` identifies the Python
package version. MCP additionally needs its dependency in that interpreter.

Plugin users update their marketplace/plugin and restart the host. A Python
version is not the plugin release version, and a plugin update does not retarget
a manually registered MCP server or a private host configuration.

Keep personal configs, voice/goals files and records outside the clone or plugin
cache. Preserve their paths and authority choices; never overwrite them with
examples. Retain the previous known installation/config for deliberate rollback.

After an update, verify the actual loaded source/config with the selected
server's `council_provenance`, or inspect the local `revise --dry-run`
`engine_path` and runtime selection. A version string or successful install is
not proof that an already-running process loaded the new code.

The existing Copilot ACP controls still require CLI 1.0.119 and inherited
authentication. A package upgrade does not upgrade the CLI, sign in, switch
providers or qualify another version. Read `docs/copilot-acp.md` for the
remaining reliability and data-handling limits.

An isolated installation check upgraded published-source Python `0.1.0`
(commit `d27820a`) to candidate `0.1.1` (`a3c5b7f`), verified both loaded paths
under Python's isolated mode and completed the new command's dry-run without
model calls or record creation. This checks package selection and preparation,
not an already-running client's restart or a private host migration.

## Publishing the candidate

Before creating a release, merge the approved change, identify that exact public
commit, require its relevant checks and inspect the actual install/run evidence.
Create the tag and release against that commit only after publication is
authorized. A release must name its supported host/runtime combination and any
remaining qualification gaps.

Do not tag an unmerged worktree, label an offline fixture as a live workflow,
describe a model criterion check as independent fact verification, or silently
move an existing release tag. The new document command preserves the selected
source; source application and publication remain separate host actions.
