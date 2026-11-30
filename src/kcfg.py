"""Parser for Kconfig style configuration files (sdkconfig, sdkconfig.defaults, prj.conf).

A file is a list of assignments. Two line forms carry information:
    CONFIG_NAME=value            the symbol is set (y, n, a number or a quoted string)
    # CONFIG_NAME is not set     the symbol is visible and explicitly off
When a symbol appears more than once the last line wins, as in Kconfig itself.
"""
import re

SET_RE = re.compile(r"^\s*(CONFIG_[A-Za-z0-9_]+)\s*=\s*(.*?)\s*$")
UNSET_RE = re.compile(r"^\s*#\s*(CONFIG_[A-Za-z0-9_]+) is not set\s*$")
HEADER_LINES = 6


def parse_text(text):
    """Return ({symbol_without_prefix: value}, header_text). 'n' marks 'is not set'."""
    vals, head = {}, []
    for i, line in enumerate(text.splitlines()):
        if i < HEADER_LINES:
            head.append(line)
        m = SET_RE.match(line)
        if m:
            v = m.group(2)
            if len(v) >= 2 and v[0] == '"' and v[-1] == '"':
                v = v[1:-1]
            vals[m.group(1)[7:]] = v
            continue
        m = UNSET_RE.match(line)
        if m:
            vals[m.group(1)[7:]] = "n"
    return vals, "\n".join(head)


def parse(path):
    with open(path, "rb") as f:
        return parse_text(f.read().decode("utf-8", "replace"))
