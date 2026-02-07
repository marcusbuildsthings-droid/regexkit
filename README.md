# regexkit

Regex testing, matching, extraction, and replacement CLI. Human-friendly output + `--json` for automation.

## Install

```bash
pip install regexkit-cli
```

## Commands

```bash
regexkit test '\d+' "abc 123"              # Test if pattern matches
regexkit match '(\w+)@(\w+\.\w+)' text     # Find all matches with groups
regexkit extract '\b\d{3}\b' -f data.txt    # Extract matches, one per line
regexkit replace 'foo' 'bar' "foo baz foo"  # Replace matches
regexkit split '[,;]' "a,b;c"              # Split by pattern
regexkit escape 'hello.world*'              # Escape special chars
regexkit explain '^\d{3}-\d{4}$'            # Explain pattern tokens
```

All commands support `-i` (ignorecase), `-m` (multiline), `-s` (dotall), `--json`, and file/stdin input.

## For AI Agents

See [SKILL.md](SKILL.md) for agent-optimized documentation.

## License

MIT
