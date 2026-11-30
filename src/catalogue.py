"""Evaluate the items of the option catalogue against one configuration.

A configuration is a mapping {symbol: (value, visible)}. For a resolved
configuration the visibility comes from the Kconfig tree. For a full sdkconfig
file found in a project every symbol in the file counts as visible, because the
framework writes a switch that is off only when its prompt is visible.

States of an item
  absent          no symbol of the item exists in this configuration
  not_applicable  the symbols exist but the item cannot be set (dependencies not met)
  on / off        for a switch
  <level name>    for a choice
The field safe is True or False for an applicable item and None otherwise.
"""
import json


def load(path):
    """Read the resolved catalogue written by tools/check_catalogue.py."""
    with open(path) as f:
        cat = json.load(f)
    # old name -> the names it was renamed to, from the official rename tables
    cat["_renamed_to"] = {old: news for old, (_item, news) in cat.get("derived_aliases", {}).items()}
    return cat


def with_aliases(cat, conf):
    """Add the new name of every old symbol that the configuration still uses."""
    extra = {}
    for old, news in cat["_renamed_to"].items():
        if old in conf:
            for new in news:
                if new not in conf:
                    extra[new] = conf[old]
    if not extra:
        return conf
    merged = dict(conf)
    merged.update(extra)
    return merged


def evaluate(item, conf):
    """Return (state, safe) for one catalogue item."""
    if item["kind"] == "bool":
        found = [conf[n] for n in item["symbols"] if n in conf]
        if not found:
            return "absent", None
        on = any(v == "y" for v, _vis in found)
        if not on and not item.get("derived_switch") and not any(vis for _v, vis in found):
            return "not_applicable", None
        return ("on" if on else "off"), (on if item["polarity"] == "protection" else not on)
    level, found = None, False
    for name, members in item["levels"].items():
        for m in members:
            if m in conf:
                found = True
                if conf[m][0] == "y" and level is None:
                    level = name
    if level is None:
        for old, mapping in item.get("bool_alias", {}).items():
            if old in conf:
                found = True
                v, vis = conf[old]
                if vis or v == "y":
                    level = mapping["y" if v == "y" else "n"]
    if not found:
        return "absent", None
    if level is None:
        return "not_applicable", None
    return level, level in item["secure_levels"]


def evaluate_all(cat, conf):
    conf = with_aliases(cat, conf)
    return {it["id"]: evaluate(it, conf) for it in cat["items"]}


def from_full_file(values):
    """Turn the parsed content of a full sdkconfig file into a configuration mapping."""
    return {k: (v.strip('"'), True) for k, v in values.items()}
