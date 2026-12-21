# Auditing a release

Work in a fresh temporary folder, never inside the repository, and parse anything downloaded with `python3 -I`. Everything below reads a release without running it.

## npm packages

1. **Compare the metadata.** Run `npm view <package>@<old> --json` and the same for the new version, and compare these fields:
   - `dependencies`: note every one added or removed.
   - `scripts`: note any of `preinstall`, `install`, `postinstall` or `prepare`, since an install script runs the moment someone installs the package.
   - `maintainers`: a new publisher account is a finding.
   - `dist.attestations`: the provenance record. Read where it was built with `curl -s "https://registry.npmjs.org/-/npm/v1/attestations/<package>@<version>"`, decode the base64 `payload` of the SLSA entry, and read the source repository and the workflow file.
2. **List what changed.** Run `npm diff --diff=<package>@<old> --diff=<package>@<new> --diff-name-only`. Set aside bundled and hashed files such as `dist/frontend/assets/*.js`, and read the rest. Diff a single file with the same command followed by its path.
3. **Search the changed code that isn't minified** for:
   - process or shell access: `child_process`, `exec(`, `spawn(`, `sh -c`, `curl`, `wget`;
   - dynamic code: `eval(`, `new Function`, long base64 or hex strings;
   - network calls to hosts that the old version didn't use;
   - reads of `process.env`, `~/.ssh`, `~/.aws`, `~/.config` or `.env` files.
4. **Read the release notes** with `gh release view <tag> --repo <owner/repo>`, taking the repository from `npm view <package> repository.url`. Compare what the notes claim with what the diff does, since a release called a documentation fix that adds network code is a finding.

## PyPI packages

Download both source archives from `https://pypi.org/pypi/<package>/<version>/json`, taking the `url` of the entry whose `packagetype` is `sdist`, into two empty folders. Unpack them with `tar` without installing, then run `diff -ru`. Check `Requires-Dist` in the metadata, the entry points, and any change to `setup.py` or the build backend, which run code when the package is built.

## The gateway

MCPProxy is a compiled Go program, so its binary can't be read. Audit its source instead:

1. **List what changed.** Read `gh api repos/smart-mcp-proxy/mcpproxy-go/compare/v<old>...v<new>` for the commits and files, and compare them with the release notes. GitHub lists at most 300 files, so for a larger release fetch both tags and use `git diff`.
2. **Read `go.mod` and `go.sum`** for dependencies added or replaced.
3. **Search the changed Go code** for `os/exec`, network calls to new hosts, and changes to telemetry, update checks or how sign-ins are stored.
4. **Check that the release is still signed:** a `checksums.txt.cosign.bundle` file sits next to `checksums.txt`, and its absence is a lost provenance.

## Reaching a verdict

- **Upgrade** when the diff matches the release notes, nothing in the search turned up, the dependencies and install scripts are unchanged or explained, and the provenance is kept.
- **Wait** when part of the release could not be read, a dependency was added without explanation, or the release is too new to have been seen by anyone else.
- **Skip** when the diff does something the notes don't mention, an install script appeared, the provenance was lost, or the publisher changed.

## What you can't read

Say so in the report instead of guessing. Minified bundles, binary files and diffs of thousands of lines can't be audited by reading, so list them by name and size, and let that push the verdict toward waiting.
