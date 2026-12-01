# Publish DriftLab: only the PyPI steps you need to do

**Completed:** the owner configured the publisher and DriftLab **0.2.1 is now published** at https://pypi.org/project/driftlab/0.2.1/. The steps below are an account-setup reference; no further setup or manual upload is needed for 0.2.1. Its public installation and bundled dashboard have been tested in an isolated environment.

The GitHub workflow, protected publishing environments, verified CI artifact and release tag are prepared. You do not need to build distributions, run Twine, make an API token, or upload files manually. The publishing workflow will use the exact reviewed CI artifact for `v0.2.1`.

## Your steps on PyPI

1. Open https://pypi.org/manage/account/publishing/ and sign in. Finish email confirmation and two-factor authentication if prompted. Use your own browser if that is easier; do not share your password, recovery codes or tokens in chat.
2. Find **Add a new pending publisher** and choose **GitHub**.
3. Enter these values exactly:

   | PyPI field | Value |
   | --- | --- |
   | PyPI project name | `driftlab` |
   | GitHub owner | `VIVEKBSUTAR` |
   | Repository name | `driftlab` |
   | Workflow filename | `publish.yml` |
   | Environment name | `pypi` |

4. Review and submit **Add**. This authorizes this repository's specified, environment-gated workflow to publish the package. If PyPI rejects the name or another field, report the exact error rather than choosing another package name.
5. Confirm that the pending publisher appears, then tell the assistant **“PyPI publisher added.”** The assistant can complete GitHub workflow dispatch/approval, inspect upload results, and test a clean installation. The job must not be approved for upload until the publisher exists.

A pending publisher is expected before the first upload. It does not itself create the public project or reserve its name. The actual upload must succeed before `pip install driftlab` works. See [PyPI's official guide](https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/).

## Already prepared on GitHub

- Repository: https://github.com/VIVEKBSUTAR/driftlab
- Workflow: `.github/workflows/publish.yml`, displayed as **Publish reviewed Python package**.
- Release: `v0.2.1`, pointing to `94558b5a7425bbada56a9f6b21b672d4e1f7d78c`.
- Verified CI run: `46600685009`; all seven jobs passed.
- Artifact: `driftlab-release-94558b5a7425bbada56a9f6b21b672d4e1f7d78c`.
- Environment: `pypi`, restricted to `main`, requires review by `VIVEKBSUTAR`, permits the owner's self-review, and disallows administrator bypass. These settings were explicitly approved by the owner.

Only a successful verified push-to-main artifact with a matching tag can pass release preparation. The workflow validates hashes/source/UI/version without rebuilding, then pauses at the protected environment before upload. Until the registry upload succeeds, publication remains pending.

TestPyPI remains available as a separate optional rehearsal. It requires its own account/pending publisher with environment `testpypi`. Use the full [publishing runbook](PUBLISHING.md) for that path and future version releases.

## After publication

On Python 3.11–3.14, users will be able to run:

```bash
python -m pip install driftlab
driftlab version
driftlab serve
```

Open http://127.0.0.1:8000/app/. The package includes the dashboard. Real-model evaluations additionally need Ollama and model weights. Publishing the package does not host a shared online dashboard.
