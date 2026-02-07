# regexkit - Regex CLI

## Quick Reference

| Command | Usage | Description |
|---------|-------|-------------|
| test | `regexkit test PATTERN TEXT` | Test if pattern matches (exit 0/1) |
| match | `regexkit match PATTERN TEXT` | Find all matches with groups |
| extract | `regexkit extract PATTERN TEXT` | Extract matches, one per line |
| replace | `regexkit replace PATTERN REPL TEXT` | Replace matches |
| split | `regexkit split PATTERN TEXT` | Split text by pattern |
| escape | `regexkit escape TEXT` | Escape special regex chars |
| explain | `regexkit explain PATTERN` | Explain pattern tokens |

## Common Flags

- `-f FILE` / `--file FILE` — Read input from file (use `-` for stdin)
- `-i` — Case-insensitive
- `-m` — Multiline (^ and $ match line boundaries)
- `-s` — Dotall (. matches newline)
- `--json` — JSON output

## Patterns

| Example | Description |
|---------|-------------|
| `regexkit extract '\b\d+\b' -f log.txt` | Extract all numbers |
| `regexkit extract '(\w+)@[\w.]+' -f emails.txt -g 1 -u` | Extract unique usernames from emails |
| `regexkit replace '\s+' ' ' -f messy.txt` | Collapse whitespace |
| `regexkit test '^[A-Z]{2}\d{4}$' "AB1234"` | Validate format |
| `cat file | regexkit match 'error: (.+)' --json` | Parse errors from stdin |

## JSON Output

All commands support `--json`. Example (`match --json`):
```json
{"pattern": "\\d+", "count": 2, "matches": [{"match": "123", "span": [0, 3]}, ...]}
```

## Exit Codes

- `test`: 0 = match found, 1 = no match
- Others: 0 = success, non-zero = error

## Install

```bash
pip install regexkit-cli
```
