# Releasing readmesmith

Releases go to [PyPI](https://pypi.org/project/readmesmith/) automatically when you
publish a GitHub release.

## One-time setup (maintainer only)

1. Create an account on [pypi.org](https://pypi.org/account/register/) and turn on
   two-factor authentication.
2. Go to [Publishing](https://pypi.org/manage/account/publishing/) and add a
   **pending publisher** with:
   - PyPI project name: `readmesmith`
   - Owner: `MusukulaSriCharanReddy`
   - Repository name: `readmesmith`
   - Workflow name: `release.yml`
   - Environment name: `pypi`
3. On GitHub, open **Settings > Environments**, click **New environment**, and
   name it `pypi`.

## Making a release

1. Update the version in `pyproject.toml` and `src/readmesmith/__init__.py`.
2. In `CHANGELOG.md`, rename **Unreleased** to the new version and date.
3. Merge those changes to `main`.
4. On GitHub, go to **Releases > Draft a new release**, create a tag like `v0.2.0`,
   paste the changelog entry, and click **Publish release**.

The `Release` workflow builds the package and uploads it. A few minutes later,
anyone can run `pip install readmesmith`.
