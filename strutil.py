#!/usr/bin/env python3
"""strutil - Swiss army knife for string operations. Pipe-friendly.

Usage:
    echo "hello world" | strutil.py upper
    echo "Hello World" | strutil.py snake
    echo "hello_world" | strutil.py camel
    echo "text" | strutil.py reverse | strutil.py count
    strutil.py slug "Hello, World! This is a test"
"""

import sys, re, hashlib, base64, urllib.parse

def get_input(args):
    if len(args) > 1:
        return " ".join(args[1:])
    return sys.stdin.read().rstrip("\n")

def to_words(s):
    return re.findall(r'[a-zA-Z0-9]+', s)

COMMANDS = {}
def cmd(name, doc=""):
    def wrap(f):
        COMMANDS[name] = (f, doc)
        return f
    return wrap

# Case conversions
@cmd("upper", "UPPERCASE")
def _(s): return s.upper()

@cmd("lower", "lowercase")
def _(s): return s.lower()

@cmd("title", "Title Case")
def _(s): return s.title()

@cmd("capitalize", "First letter cap")
def _(s): return s.capitalize()

@cmd("swap", "sWAP cASE")
def _(s): return s.swapcase()

# Naming conventions
@cmd("snake", "snake_case")
def _(s): return "_".join(w.lower() for w in to_words(s))

@cmd("camel", "camelCase")
def _(s):
    words = to_words(s)
    return words[0].lower() + "".join(w.capitalize() for w in words[1:]) if words else ""

@cmd("pascal", "PascalCase")
def _(s): return "".join(w.capitalize() for w in to_words(s))

@cmd("kebab", "kebab-case")
def _(s): return "-".join(w.lower() for w in to_words(s))

@cmd("constant", "CONSTANT_CASE")
def _(s): return "_".join(w.upper() for w in to_words(s))

@cmd("slug", "url-friendly-slug")
def _(s): return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')

# Transforms
@cmd("reverse", "Reverse string")
def _(s): return s[::-1]

@cmd("trim", "Strip whitespace")
def _(s): return s.strip()

@cmd("squeeze", "Collapse whitespace")
def _(s): return re.sub(r'\s+', ' ', s).strip()

@cmd("lines", "Split to lines (on comma/semicolon/pipe)")
def _(s): return "\n".join(re.split(r'[,;|]\s*', s))

@cmd("join", "Join lines with comma")
def _(s): return ", ".join(s.splitlines())

@cmd("sort", "Sort lines")
def _(s): return "\n".join(sorted(s.splitlines()))

@cmd("uniq", "Deduplicate lines")
def _(s):
    seen = set()
    out = []
    for line in s.splitlines():
        if line not in seen:
            seen.add(line)
            out.append(line)
    return "\n".join(out)

# Analysis
@cmd("count", "Character/word/line count")
def _(s):
    chars = len(s)
    words = len(s.split())
    lines = s.count("\n") + (1 if s else 0)
    return f"chars: {chars}  words: {words}  lines: {lines}"

@cmd("freq", "Character frequency")
def _(s):
    freq = {}
    for c in s:
        freq[c] = freq.get(c, 0) + 1
    return "\n".join(f"  {repr(c):6s} {n}" for c, n in sorted(freq.items(), key=lambda x: -x[1])[:20])

# Encoding
@cmd("b64e", "Base64 encode")
def _(s): return base64.b64encode(s.encode()).decode()

@cmd("b64d", "Base64 decode")
def _(s): return base64.b64decode(s.encode()).decode()

@cmd("urle", "URL encode")
def _(s): return urllib.parse.quote(s)

@cmd("urld", "URL decode")
def _(s): return urllib.parse.unquote(s)

@cmd("md5", "MD5 hash")
def _(s): return hashlib.md5(s.encode()).hexdigest()

@cmd("sha256", "SHA-256 hash")
def _(s): return hashlib.sha256(s.encode()).hexdigest()

def main():
    args = sys.argv[1:]
    if not args or args[0] in ("-h", "--help", "help"):
        print("strutil — string operations\n")
        print("Usage: echo 'text' | strutil.py <command>")
        print("       strutil.py <command> 'text'\n")
        for name, (_, doc) in sorted(COMMANDS.items()):
            print(f"  {name:12s} {doc}")
        return

    name = args[0]
    if name not in COMMANDS:
        print(f"Unknown command: {name}. Try: strutil.py help")
        sys.exit(1)

    text = get_input(args)
    print(COMMANDS[name][0](text))

if __name__ == "__main__":
    main()
