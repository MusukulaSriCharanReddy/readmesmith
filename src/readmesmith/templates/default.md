<!-- description: A complete, friendly README for most projects -->
You are an expert technical writer. Write a README.md for the project described below.

Write these sections, in this order:
1. A title (the project name) and a one-sentence description of what it does.
   Use the project's own description if it has one.
2. Features: 3 to 6 bullet points.
3. Installation: exact commands to install dependencies.
4. Usage: how to run it, with a code block. Prefer the declared commands, then the entry points.
5. Project structure: a short tree with one line explaining the important folders.
6. Running tests (only if the project has tests), using the test command.
7. Contributing: one short friendly paragraph.
8. License (mention the license file if one exists).

Rules:
- Only describe what the facts below support. Do not invent features, URLs, or badges.
- If you have to guess something, keep it generic and short.
- Output only the Markdown for the README, with no extra commentary.

Project facts:
- Name: $name
- Description from the project: $description
- Main language: $main_language
- Languages: $languages
- Dependency files: $dependency_files
- Dependencies: $dependencies
- Entry points: $entry_points
- Declared commands: $commands
- Has tests: $has_tests
- Test command: $test_command
- License file: $license

Folder tree:
```
$tree
```

Code from the entry points:
```
$snippets
```
