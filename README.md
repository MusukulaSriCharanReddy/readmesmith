# readmesmith 🔨

**Point it at a repo, get a README.**

readmesmith is a small command line tool that scans your project (languages,
dependencies, folder structure, entry points) and writes a `README.md` for it
using the LLM of your choice. It also works with no AI at all.

[![CI](https://github.com/MusukulaSriCharanReddy/readmesmith/actions/workflows/ci.yml/badge.svg)](https://github.com/MusukulaSriCharanReddy/readmesmith/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Contributions welcome](https://img.shields.io/badge/contributions-welcome-brightgreen.svg)](CONTRIBUTING.md)

## Demo

```console
$ readmesmith scan ./todo-api
Project:       todo-api
Description:   none
Main language: Python
Languages:     Python
Dependencies:  flask, pytest
Entry points:  app.py
Commands:      none
Has tests:     yes
Test command:  pytest
License:       LICENSE
Files:         4

$ readmesmith generate ./todo-api --provider openai
Scanning /home/me/todo-api with the 'openai' provider...
Wrote todo-api/README.md
```

## Features

- 🔍 **Scans your project**: detects languages, dependency files (`requirements.txt`,
  `package.json`, `Cargo.toml`, `go.mod`, ...), entry points, tests, and license.
- 🧭 **Reads what your project says about itself**: its description, declared commands
  (`[project.scripts]`, npm scripts), and how to run its tests.
- 🤖 **Pluggable LLM providers**: OpenAI (and any OpenAI-compatible API), Anthropic,
  and Ollama for free local models.
- 📴 **Offline mode**: builds a basic README straight from the scan, no API key needed.
- 📝 **Templates**: plain Markdown files. Use a built-in one or bring your own.
- 🛟 **Safe by default**: never overwrites an existing README unless you pass `--force`.

## Installation

You need Python 3.10 or newer.

```bash
pip install git+https://github.com/MusukulaSriCharanReddy/readmesmith.git
```

## Usage

```bash
# Generate a README with no AI (great for a first try)
readmesmith generate path/to/project

# Use an LLM
export OPENAI_API_KEY=sk-...
readmesmith generate path/to/project --provider openai

# Use a free local model with Ollama (https://ollama.com)
readmesmith generate path/to/project --provider ollama --model llama3.2

# Print instead of saving, pick a template, overwrite an existing README
readmesmith generate . --stdout --template minimal
readmesmith generate . --force

# See what readmesmith detects, without calling any AI
readmesmith scan path/to/project
readmesmith scan path/to/project --json

# List templates and providers
readmesmith templates
readmesmith providers
```

### Providers

| Provider    | Flag             | API key                | Notes                                             |
|-------------|------------------|------------------------|---------------------------------------------------|
| Offline     | `-p offline`     | none                   | Default. No AI, built from the scan.              |
| OpenAI      | `-p openai`      | `OPENAI_API_KEY`       | Set `OPENAI_BASE_URL` for Groq, OpenRouter, etc.  |
| Anthropic   | `-p anthropic`   | `ANTHROPIC_API_KEY`    | Claude models.                                    |
| Ollama      | `-p ollama`      | none                   | Runs on your machine. Set `OLLAMA_HOST` if needed.|

Pick any model with `--model`.

### Templates

| Template  | What it writes                                 |
|-----------|------------------------------------------------|
| `default` | A complete, friendly README for most projects  |
| `minimal` | A short README with just the essentials        |

Want your own? Write a Markdown file with placeholders like `$name`,
`$dependencies`, and `$tree`, then run `readmesmith generate . -t my-template.md`.
See [`templates.py`](src/readmesmith/templates.py) for the full list of placeholders.

## How it works

```
your project ──> scanner ──> template ──> LLM provider ──> README.md
                 (facts)     (prompt)     (writes text)
```

1. `scanner.py` walks your project and collects facts. No AI involved.
2. `templates.py` fills a template with those facts to build a prompt.
3. A provider sends the prompt to an LLM and returns the README.

## Contributing

Contributions are very welcome, and first-timers are especially welcome! Check the
[good first issues](https://github.com/MusukulaSriCharanReddy/readmesmith/labels/good%20first%20issue)
and read [CONTRIBUTING.md](CONTRIBUTING.md) to get set up in a few minutes.

Easy ways to help:

- Add a template (for example for a library, a CLI tool, or a data science project)
- Add an LLM provider
- Teach the scanner about a new language or package manager

## License

[MIT](LICENSE)
