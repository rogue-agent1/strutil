#!/usr/bin/env python3
"""strutil - String manipulation Swiss army knife.

One file. Zero deps. Transform text.

Usage:
  strutil.py upper "hello world"        → HELLO WORLD
  strutil.py lower "HELLO"              → hello
  strutil.py title "hello world"        → Hello World
  strutil.py reverse "hello"            → olleh
  strutil.py count "hello world" l      → 3
  strutil.py repeat "ha" 3              → hahaha
  strutil.py pad "hello" 20             → "hello               "
  strutil.py truncate "long text here" 8 → "long tex…"
  strutil.py wrap "long text" 40        → word-wrapped
  strutil.py center "hello" 20          → "       hello        "
  strutil.py extract "a@b.com" email    → a@b.com
  strutil.py stats "hello world"        → char/word/line counts
  echo "text" | strutil.py upper        → pipe support
"""

import argparse
import re
import sys
import textwrap


def get_text(args_text: list) -> str:
    if args_text:
        return " ".join(args_text)
    if not sys.stdin.isatty():
        return sys.stdin.read().rstrip("\n")
    return ""


def cmd_upper(args): print(get_text(args.text).upper())
def cmd_lower(args): print(get_text(args.text).lower())
def cmd_title(args): print(get_text(args.text).title())
def cmd_reverse(args): print(get_text(args.text)[::-1])
def cmd_len(args): print(len(get_text(args.text)))

def cmd_count(args):
    text = get_text([args.text_arg])
    print(text.count(args.char))

def cmd_repeat(args):
    print(get_text([args.text_arg]) * args.n)

def cmd_pad(args):
    text = get_text([args.text_arg])
    side = args.side if hasattr(args, "side") else "right"
    if side == "right":
        print(text.ljust(args.width))
    elif side == "left":
        print(text.rjust(args.width))
    else:
        print(text.center(args.width))

def cmd_truncate(args):
    text = get_text([args.text_arg])
    if len(text) <= args.max:
        print(text)
    else:
        print(text[:args.max-1] + "…")

def cmd_wrap(args):
    text = get_text(args.text)
    print(textwrap.fill(text, width=args.width))

def cmd_center(args):
    print(get_text([args.text_arg]).center(args.width))

def cmd_extract(args):
    text = get_text([args.text_arg])
    patterns = {
        "email": r'[\w.+-]+@[\w-]+\.[\w.]+',
        "url": r'https?://[^\s<>"]+',
        "ip": r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}',
        "phone": r'[\+]?[\d\s\-\(\)]{7,15}',
        "number": r'-?\d+\.?\d*',
    }
    pat = patterns.get(args.pattern)
    if not pat:
        print(f"Unknown pattern. Available: {', '.join(patterns)}", file=sys.stderr)
        return 1
    for m in re.findall(pat, text):
        print(m)

def cmd_stats(args):
    text = get_text(args.text)
    lines = text.split("\n")
    words = text.split()
    print(f"  Characters: {len(text)}")
    print(f"  Words:      {len(words)}")
    print(f"  Lines:      {len(lines)}")
    print(f"  Sentences:  {len(re.findall(r'[.!?]+', text))}")
    if words:
        avg = sum(len(w) for w in words) / len(words)
        print(f"  Avg word:   {avg:.1f} chars")


def main():
    p = argparse.ArgumentParser(description="String manipulation toolkit")
    sub = p.add_subparsers(dest="cmd")

    for name, fn in [("upper", cmd_upper), ("lower", cmd_lower),
                      ("title", cmd_title), ("reverse", cmd_reverse),
                      ("len", cmd_len), ("stats", cmd_stats)]:
        s = sub.add_parser(name)
        s.add_argument("text", nargs="*")
        s.set_defaults(func=fn)

    s = sub.add_parser("count"); s.add_argument("text_arg"); s.add_argument("char"); s.set_defaults(func=cmd_count)
    s = sub.add_parser("repeat"); s.add_argument("text_arg"); s.add_argument("n", type=int); s.set_defaults(func=cmd_repeat)

    s = sub.add_parser("pad"); s.add_argument("text_arg"); s.add_argument("width", type=int)
    s.add_argument("--side", choices=["left", "right", "center"], default="right"); s.set_defaults(func=cmd_pad)

    s = sub.add_parser("truncate"); s.add_argument("text_arg"); s.add_argument("max", type=int); s.set_defaults(func=cmd_truncate)

    s = sub.add_parser("wrap"); s.add_argument("text", nargs="*"); s.add_argument("-w", "--width", type=int, default=72); s.set_defaults(func=cmd_wrap)

    s = sub.add_parser("center"); s.add_argument("text_arg"); s.add_argument("width", type=int); s.set_defaults(func=cmd_center)

    s = sub.add_parser("extract"); s.add_argument("text_arg"); s.add_argument("pattern", choices=["email", "url", "ip", "phone", "number"]); s.set_defaults(func=cmd_extract)

    args = p.parse_args()
    if not args.cmd:
        p.print_help()
        return 1
    return args.func(args) or 0


if __name__ == "__main__":
    sys.exit(main())
