# Contributing to readmesmith

Thanks for wanting to help! 🎉 This project is built to be friendly to first-time
contributors. If you've never made a pull request before, you're in the right place.

## Where to start

- Look at issues labelled
  [`good first issue`](https://github.com/MusukulaSriCharanReddy/readmesmith/labels/good%20first%20issue).
- Comment on the issue to say you're working on it, so nobody else picks it up.
- Stuck? Ask in the issue. There are no silly questions.

## Set up the project

You need Python 3.10 or newer and git.

```bash
# 1. Fork the repo on GitHub (button at the top right), then clone your fork:
git clone https://github.com/<your-username>/readmesmith.git
cd readmesmith

# 2. Create a virtual environment and install readmesmith in editable mode:
python -m venv .venv
source .venv/bin/activate        # on Windows: .venv\Scripts\activate
pip install -e ".[dev]"

# 3. (Optional) Lint and format automatically on every commit:
pre-commit install               # needs: pip install pre-commit

# 4. Check that everything works:
pytest
readmesmith generate . --stdout
```

## Make your change

```bash
git checkout -b my-change        # make a branch
# ...edit code...
pytest                           # run the tests
ruff check . && ruff format .    # lint and format
git commit -am "Add my change"   # add a line to CHANGELOG.md if behaviour changed
git push origin my-change
```

Then open a pull request on GitHub. CI will run the tests for you.

## How the code is organised

```
src/readmesmith/
├── cli.py          # the commands (generate, scan, templates, providers)
├── scanner.py      # looks at files on disk: languages, dependencies, entry points
├── templates.py    # loads templates and fills in their placeholders
├── templates/      # the templates themselves (plain Markdown files)
├── generator.py    # glue: scan -> template -> provider
└── providers/      # one file per LLM provider
```

## Common contributions

### Add a template

1. Create `src/readmesmith/templates/<name>.md`.
2. Start it with `<!-- description: what this template is for -->`.
3. Write instructions for the LLM. Use placeholders like `$name` and `$dependencies`
   (the full list is at the top of `templates.py`).
4. Try it: `readmesmith generate path/to/project -t <name> -p ollama --stdout`.

### Add an LLM provider

1. Create `src/readmesmith/providers/<name>.py` with a class that extends `Provider`
   (copy `ollama.py` as a starting point, it's the shortest).
2. Register it in `src/readmesmith/providers/__init__.py`.
3. Add a test in `tests/test_providers.py` that fakes the HTTP call (see the OpenAI test).
4. Mention it in the README's provider table.

### Teach the scanner a new language or package manager

Add entries to the dictionaries at the top of `scanner.py`, then add a test in
`tests/test_scanner.py`.

## Pull request tips

- Keep PRs small and focused on one thing.
- Add a test when you change behaviour.
- Be kind in reviews. Everyone here is learning.

By contributing you agree that your work is released under the [MIT License](LICENSE)
and that you'll follow our [Code of Conduct](CODE_OF_CONDUCT.md).
