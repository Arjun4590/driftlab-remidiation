# Publishing the Python package

**Publication complete:** [DriftLab 0.2.1](https://pypi.org/project/driftlab/0.2.1/) was published on 1 December 2026 by [workflow run 46609877798](https://github.com/VIVEKBSUTAR/driftlab/actions/runs/46609877798). The public wheel and source hashes match the approved CI artifact. A clean public-index install passed dependency, SDK, CLI, API and bundled-dashboard checks.

The PyPI trusted publisher is configured for this project. The [short PyPI-only checklist](PYPI_QUICKSTART.md) records the initial owner setup; it does not need to be repeated for this release. This guide describes future reviewed releases. No account passwords or long-lived upload tokens belong in Git or CI secrets for this workflow.

## One-time owner setup

1. Confirm that you own or can register the distribution name `driftlab` on both PyPI and TestPyPI. A missing public project page does not reserve or guarantee a name. If another name is needed, update project metadata, release validation, artifact paths and documentation together before building.
2. Enable account two-factor authentication. Configure a pending/existing trusted publisher for owner `VIVEKBSUTAR`, repository `driftlab`, workflow filename **`publish.yml`**, and environment **`testpypi`** on TestPyPI. Create a separate publisher with environment **`pypi`** on PyPI. The services have separate accounts/configurations.
3. Create GitHub environments named `testpypi` and `pypi`. Restrict publishing to `main`, require a trusted reviewer, and prevent self-review where supported. GitHub applies this protection before giving the publish job its OIDC identity. Do not rely on an environment name alone to enforce approval.
4. Protect `main` and version tags against unauthorized updates. Require PR review and successful Python (3.11/3.13/3.14), frontend, package, security and container checks. Set repository Actions permissions to read by default. Review dependency/scanner findings before release.

**Publishing preparation, 1 December 2026:** after the owner explicitly approved the access policy, `testpypi` and `pypi` environments were created with main-only deployment, required review by `VIVEKBSUTAR`, self-review allowed, and administrator bypass disabled. Tag `v0.2.1` identifies the verified commit `94558b5a7425bbada56a9f6b21b672d4e1f7d78c`; CI artifact 15462929641 from run 46600685009 was downloaded and validated. The owner completed PyPI sign-in and publisher setup directly, without sharing credentials in chat. The subsequent workflow above completed publication. Main/tag protection remains a separate repository-hardening task; the verified tag/commit/artifact gates were enforced for this upload.

## Build and verify

Use the locked development environment with Python 3.11–3.14 and a supported Node version. The build backend is pinned in `pyproject.toml`.

```bash
uv sync --locked --extra dev
npm ci --prefix frontend
uv run --frozen --extra dev pytest tests/ -m 'not embeddings'
npm test --prefix frontend
uv run --frozen --extra dev python scripts/build_release.py
uv run --frozen --extra dev python scripts/verify_release.py
```

`dist/release/` contains exactly one wheel/source pair, `SHA256SUMS`, and `release-metadata.json`. The metadata records the version, source commit, dirty-checkout state and binary hashes. The builder refuses a nonempty release directory so stale versions cannot accidentally enter an upload. Move an old generated release to a private archive location before rebuilding. Generated artifacts remain ignored by Git.

The builder compiles the UI, includes it in both distributions, verifies source/wheel code and versions, checks referenced UI assets, excludes private/generated content, and runs **Twine check --strict**. README links in the distribution point to the release tag on GitHub. The wheel check installs outside the checkout and executes a stored synthetic evaluation. Python-only `pip wheel .` builds do not compile the dashboard; use the release builder for a UI-enabled distribution.

The CI package job builds once from a clean checkout and uploads `driftlab-release-COMMIT_SHA`. Other CI jobs check runtime compatibility, frontend behavior, core advisories, Bandit, redacted Git-history secret scanning, and the SHA-labeled container (including critical vulnerability scanning). Optional embedding dependencies/model caches require separate testing and auditing when deployed.

## Promote the reviewed artifact

1. Bump the version consistently, merge the reviewed source, and wait for **all seven** Verify DriftLab jobs to pass on a **push to main**. PR/merge-test artifacts cannot be published by this workflow.
2. Create the matching version tag (for example `v0.2.1`) on that exact successful commit. Never move a published version tag. Record the CI run ID.
3. Manually dispatch **Publish reviewed Python package** from `main`, supplying the run ID, version tag and **testpypi** target. Review the pending environment approval.
4. The gate checks the originating repository/workflow/event/branch, every required successful job and the exact tag commit. It downloads the existing CI artifact, verifies commit/version/checksums/clean-checkout status and promotes the same wheel/source bytes. It does not rebuild. OIDC permission is granted only to the final publish job; attestations are enabled.
5. Inspect the TestPyPI page and perform an install in an isolated environment. Download the exact TestPyPI wheel using `pip download --index-url https://test.pypi.org/simple/ --no-deps driftlab==0.2.1`, compare its hash with the approved checksum, install the separately locked core dependencies from PyPI, then install the wheel with `--no-deps`. Avoid mixing dependency indexes with `--extra-index-url`.
6. Once the test installation and environment prerequisites are reviewed, dispatch again with the **same CI run ID/tag** and **pypi** target. Approve the protected environment and verify the public artifacts/attestation after upload.

The production PyPI identity exchange and upload succeeded for 0.2.1. TestPyPI was not used for this first publication and remains a separate optional rehearsal. Future versions must still pass the full workflow and post-upload verification. Existing version files must not be replaced or relabeled.

## Failures and rollback

- A missing/expired CI artifact requires a new full verification run on the intended source, not bypassing the gate. Download and privately retain approved release files before retention expires.
- An existing version/upload conflict fails visibly. Do not use `skip-existing` to hide partial publication. Inspect the registry, compare hashes and follow its recovery process; use a new patch version when necessary.
- Corrupt/mismatched files, an absent tag, a dirty build, an untrusted CI event or any failed/missing gate stop promotion.
- OIDC identity failures require checking owner/repository/workflow filename/environment bindings. Never fix them by committing credentials or disabling approval.
- PyPI versions are not deployment rollbacks. Pin the prior known-good wheel/image, and restore the matching pre-upgrade workspace backup if storage changed. There is no guaranteed two-minute restore for arbitrary workspace sizes.

Primary references: [PyPA publishing guide](https://packaging.python.org/en/latest/guides/publishing-package-distribution-releases-using-github-actions-ci-cd-workflows/) and [PyPI trusted publisher configuration](https://docs.pypi.org/trusted-publishers/adding-a-publisher/).
