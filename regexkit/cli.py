"""regexkit CLI - Regex testing, matching, extraction, and replacement."""

import json
import re
import sys

import click


def _read_input(text, file):
    """Read input from text arg, file, or stdin."""
    if text:
        return text
    if file:
        if file == "-":
            return sys.stdin.read()
        with open(file) as f:
            return f.read()
    # Check if stdin has data
    if not sys.stdin.isatty():
        return sys.stdin.read()
    raise click.UsageError("Provide TEXT argument, --file, or pipe via stdin.")


def _compile(pattern, ignorecase=False, multiline=False, dotall=False):
    """Compile regex with flags."""
    flags = 0
    if ignorecase:
        flags |= re.IGNORECASE
    if multiline:
        flags |= re.MULTILINE
    if dotall:
        flags |= re.DOTALL
    try:
        return re.compile(pattern, flags)
    except re.error as e:
        raise click.ClickException(f"Invalid regex: {e}")


@click.group()
@click.version_option()
def cli():
    """Regex testing, matching, extraction, and replacement CLI."""
    pass


@cli.command()
@click.argument("pattern")
@click.argument("text", required=False)
@click.option("-f", "--file", help="Read input from file (- for stdin)")
@click.option("-i", "--ignorecase", is_flag=True, help="Case-insensitive matching")
@click.option("-m", "--multiline", is_flag=True, help="Multiline mode (^ and $ match line boundaries)")
@click.option("-s", "--dotall", is_flag=True, help="Dot matches newline")
@click.option("--json-output", "--json", "as_json", is_flag=True, help="JSON output")
def test(pattern, text, file, ignorecase, multiline, dotall, as_json):
    """Test if a pattern matches text. Exit 0 if match, 1 if not."""
    data = _read_input(text, file)
    rx = _compile(pattern, ignorecase, multiline, dotall)
    m = rx.search(data)
    if as_json:
        click.echo(json.dumps({
            "pattern": pattern,
            "match": m is not None,
            "span": list(m.span()) if m else None,
            "matched": m.group(0) if m else None,
        }))
    else:
        if m:
            click.echo(f"✓ Match found: {m.group(0)!r} at position {m.start()}-{m.end()}")
        else:
            click.echo("✗ No match")
    sys.exit(0 if m else 1)


@cli.command()
@click.argument("pattern")
@click.argument("text", required=False)
@click.option("-f", "--file", help="Read input from file (- for stdin)")
@click.option("-i", "--ignorecase", is_flag=True)
@click.option("-m", "--multiline", is_flag=True)
@click.option("-s", "--dotall", is_flag=True)
@click.option("-g", "--groups", is_flag=True, help="Show capture groups only")
@click.option("--json-output", "--json", "as_json", is_flag=True, help="JSON output")
def match(pattern, text, file, ignorecase, multiline, dotall, groups, as_json):
    """Find all matches of a pattern in text."""
    data = _read_input(text, file)
    rx = _compile(pattern, ignorecase, multiline, dotall)
    matches = list(rx.finditer(data))

    if as_json:
        results = []
        for m in matches:
            entry = {"match": m.group(0), "span": list(m.span())}
            if m.groups():
                entry["groups"] = list(m.groups())
            if m.groupdict():
                named = {k: v for k, v in m.groupdict().items() if v is not None}
                if named:
                    entry["named_groups"] = named
            results.append(entry)
        click.echo(json.dumps({"pattern": pattern, "count": len(results), "matches": results}, indent=2))
    else:
        if not matches:
            click.echo("No matches found.")
            sys.exit(1)
        for idx, m in enumerate(matches, 1):
            if groups and m.groups():
                grp_str = ", ".join(repr(g) for g in m.groups())
                click.echo(f"{idx}. groups: ({grp_str})")
            else:
                click.echo(f"{idx}. {m.group(0)!r}")
                if m.groups():
                    for gi, g in enumerate(m.groups(), 1):
                        click.echo(f"   group {gi}: {g!r}")
        click.echo(f"\n{len(matches)} match(es) found.")


@cli.command()
@click.argument("pattern")
@click.argument("text", required=False)
@click.option("-f", "--file", help="Read input from file (- for stdin)")
@click.option("-i", "--ignorecase", is_flag=True)
@click.option("-m", "--multiline", is_flag=True)
@click.option("-s", "--dotall", is_flag=True)
@click.option("-g", "--group", type=int, default=0, help="Extract specific group number (0=full match)")
@click.option("-u", "--unique", is_flag=True, help="Deduplicate results")
@click.option("--json-output", "--json", "as_json", is_flag=True, help="JSON output")
def extract(pattern, text, file, ignorecase, multiline, dotall, group, unique, as_json):
    """Extract matched text, one per line. Useful for piping."""
    data = _read_input(text, file)
    rx = _compile(pattern, ignorecase, multiline, dotall)
    results = []
    for m in rx.finditer(data):
        try:
            val = m.group(group)
        except IndexError:
            raise click.ClickException(f"Group {group} does not exist in pattern.")
        if val is not None:
            results.append(val)
    if unique:
        seen = set()
        deduped = []
        for r in results:
            if r not in seen:
                seen.add(r)
                deduped.append(r)
        results = deduped

    if as_json:
        click.echo(json.dumps({"pattern": pattern, "group": group, "count": len(results), "results": results}))
    else:
        for r in results:
            click.echo(r)


@cli.command()
@click.argument("pattern")
@click.argument("replacement")
@click.argument("text", required=False)
@click.option("-f", "--file", help="Read input from file (- for stdin)")
@click.option("-i", "--ignorecase", is_flag=True)
@click.option("-m", "--multiline", is_flag=True)
@click.option("-s", "--dotall", is_flag=True)
@click.option("-n", "--count", type=int, default=0, help="Max replacements (0=all)")
@click.option("--in-place", is_flag=True, help="Edit file in place (requires --file)")
@click.option("--json-output", "--json", "as_json", is_flag=True, help="JSON output")
def replace(pattern, replacement, text, file, ignorecase, multiline, dotall, count, in_place, as_json):
    """Replace pattern matches with replacement text. Supports backreferences (\\1, \\g<name>)."""
    data = _read_input(text, file)
    rx = _compile(pattern, ignorecase, multiline, dotall)
    result, num = rx.subn(replacement, data, count=count)

    if as_json:
        click.echo(json.dumps({"pattern": pattern, "replacement": replacement, "replacements": num, "result": result}))
    elif in_place and file and file != "-":
        with open(file, "w") as f:
            f.write(result)
        click.echo(f"{num} replacement(s) written to {file}")
    else:
        click.echo(result, nl=False)


@cli.command()
@click.argument("pattern")
@click.argument("text", required=False)
@click.option("-f", "--file", help="Read input from file (- for stdin)")
@click.option("-i", "--ignorecase", is_flag=True)
@click.option("-m", "--multiline", is_flag=True)
@click.option("-s", "--dotall", is_flag=True)
@click.option("--json-output", "--json", "as_json", is_flag=True, help="JSON output")
def split(pattern, text, file, ignorecase, multiline, dotall, as_json):
    """Split text by pattern."""
    data = _read_input(text, file)
    rx = _compile(pattern, ignorecase, multiline, dotall)
    parts = rx.split(data)
    if as_json:
        click.echo(json.dumps({"pattern": pattern, "count": len(parts), "parts": parts}))
    else:
        for p in parts:
            click.echo(p)


@cli.command()
@click.argument("text")
def escape(text):
    """Escape special regex characters in text."""
    click.echo(re.escape(text))


@cli.command()
@click.argument("pattern")
@click.option("--json-output", "--json", "as_json", is_flag=True, help="JSON output")
def explain(pattern, as_json):
    """Explain a regex pattern in plain English."""
    explanations = []

    token_map = [
        (r'\\.', lambda m: f"  {m.group()} — literal '{m.group()[1:]}'" if m.group()[1:] in r'\.^$*+?{}[]|()' else f"  {m.group()} — special: {_special(m.group())}"),
        (r'\[(?:\^)?[^\]]*\]', lambda m: f"  {m.group()} — character class" + (" (negated)" if m.group().startswith("[^") else "")),
        (r'\((?:\?[P<:!=](?:[^)]*))?\)?', lambda m: f"  {m.group()} — group"),
        (r'[.^$*+?|]', lambda m: f"  {m.group()} — {_meta(m.group())}"),
        (r'\{(\d+)(?:,(\d*))?\}', lambda m: f"  {m.group()} — quantifier"),
    ]

    # Simple approach: list each component
    parts = []
    i = 0
    while i < len(pattern):
        c = pattern[i]
        if c == '\\' and i + 1 < len(pattern):
            parts.append(pattern[i:i+2])
            i += 2
        elif c == '[':
            end = pattern.find(']', i + 1)
            if end == -1:
                end = len(pattern) - 1
            parts.append(pattern[i:end+1])
            i = end + 1
        elif c == '(':
            parts.append(c)
            i += 1
        elif c == '{':
            end = pattern.find('}', i + 1)
            if end == -1:
                parts.append(c)
                i += 1
            else:
                parts.append(pattern[i:end+1])
                i = end + 1
        else:
            parts.append(c)
            i += 1

    lines = [f"Pattern: {pattern}", ""]
    for p in parts:
        lines.append(f"  {p:12s} → {_describe(p)}")

    # Validate
    try:
        re.compile(pattern)
        lines.append("")
        lines.append("✓ Pattern is valid.")
    except re.error as e:
        lines.append("")
        lines.append(f"✗ Invalid pattern: {e}")

    if as_json:
        descriptions = [{"token": p, "meaning": _describe(p)} for p in parts]
        valid = True
        try:
            re.compile(pattern)
        except re.error:
            valid = False
        click.echo(json.dumps({"pattern": pattern, "valid": valid, "tokens": descriptions}, indent=2))
    else:
        click.echo("\n".join(lines))


def _describe(token):
    """Describe a regex token."""
    specials = {
        '.': 'any character (except newline)',
        '^': 'start of string/line',
        '$': 'end of string/line',
        '*': 'zero or more of previous',
        '+': 'one or more of previous',
        '?': 'zero or one of previous (optional)',
        '|': 'OR (alternation)',
        '(': 'start group',
        ')': 'end group',
        '\\d': 'digit [0-9]',
        '\\D': 'non-digit',
        '\\w': 'word character [a-zA-Z0-9_]',
        '\\W': 'non-word character',
        '\\s': 'whitespace',
        '\\S': 'non-whitespace',
        '\\b': 'word boundary',
        '\\B': 'non-word boundary',
        '\\n': 'newline',
        '\\t': 'tab',
        '\\r': 'carriage return',
    }
    if token in specials:
        return specials[token]
    if token.startswith('\\') and len(token) == 2:
        c = token[1]
        if c in r'\.^$*+?{}[]|()':
            return f"literal '{c}'"
        return f"escape sequence: {token}"
    if token.startswith('['):
        neg = " (negated)" if token.startswith("[^") else ""
        return f"character class{neg}: match one of these"
    if token.startswith('{'):
        return f"quantifier: repeat previous {token}"
    if len(token) == 1 and token.isalnum():
        return f"literal '{token}'"
    if len(token) == 1:
        return f"literal '{token}'"
    return token


def _special(token):
    return _describe(token)


def _meta(char):
    return _describe(char)


if __name__ == "__main__":
    cli()
