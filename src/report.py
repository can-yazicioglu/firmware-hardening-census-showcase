"""Stage 4: tables, figures and the flat list of numbers for the paper.

usage: report.py <analysis_dir> <resolved_catalogue.json> <baselines_dir> <out_dir> [results_name]

Reads only the files written by the earlier stages. Writes Markdown tables,
figures (PDF and PNG) and numbers.json, the list of every number the paper may
quote. Nothing is computed here that is not already in the results files, except
simple formatting.

Figure colours follow a palette that was checked for colour vision deficiency
(blue #257de0 and orange #f47230 on a white surface). Each colour is paired
with a marker shape or a direct label, so no figure depends on colour alone.
"""
import collections
import itertools
import json
import os
import re
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

if os.geteuid() == 0:
    sys.exit("refusing to run as root. Use scripts/as_census.sh")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # our own src dir
import catalogue

MIN_OWNERS_LISTED = 30     # part B section 6: items with fewer applicable owners are listed with counts only

# a defaults file for one chip, for example sdkconfig.defaults.esp32s3 (also the ESP8266 kit and the host target)
CHIP_SUFFIX = re.compile(r"^(esp\d+[a-z0-9]*|linux)$")

BLUE, ORANGE = "#257de0", "#f47230"
INK, INK2, GRID, AXIS, NEUTRAL = "#191919", "#666666", "#e7e7e7", "#c2c2c2", "#efefef"
GROUPS = {"boot": "Boot and update", "storage": "Storage", "interfaces": "Download interface", "memory": "Memory safety",
          "network": "TLS, crypto, network", "bluetooth": "Bluetooth", "sidechannel": "Side channels", "isolation": "Isolation",
          "diagnostics": "Debug access (tier 2)"}

# shorter labels for figures only. The tables use the full catalogue names.
SHORT = {"B2": "Signed apps without secure boot", "B2a": "Bootloader verifies app signature", "B2b": "App signature verified on update",
         "B3": "Insecure secure boot options", "B3a": "JTAG left enabled", "B3d": "eFuse read protection left open", "B3g": "ECDSA secure boot forced",
         "B3h": "SCA eFuse write protection skipped", "B3i": "Unaligned app partition allowed", "B3j": "Secure boot must be enabled (test)",
         "B5": "No image validation after deep sleep", "B6": "Update over plain HTTP allowed", "B8b": "Emulated secure version (test)",
         "S3a": "UART encryption access left on", "S3b": "UART decryption access left on", "S3c": "UART flash cache access left on",
         "S3e": "Cache eFuse write protection skipped", "S3g": "Plaintext reflash disabled (old)", "S3h": "Flash enc. must be enabled (test)",
         "S5": "App checks flash encryption", "M2": "Memory protection (PMS or PMP)", "M3": "IRAM and DRAM split (PMP)",
         "M6": "LP core memory executable", "N2": "Server certificate check skipped", "N3a": "Weak certificate verification",
         "N3b": "Unsupported critical extensions", "N3c": "wolfSSL short chain check", "N3d": "Deprecated root certificates kept",
         "N8": "Provisioning without security", "N11": "TCP ISN randomisation", "L1": "BIAS protection event", "L2": "CONNECT_IND address check",
         "L3": "Spec sample keys (test)", "L4": "Weaker re-pairing rejected", "L4b": "Encryption before re-pairing", "L5": "Debug key pair for pairing",
         "H1": "DPA protection at startup", "H2b": "XTS-AES pseudo rounds", "H3b": "ECDSA constant time (software)",
         "H3c": "ECC constant time forced", "I1": "Trusted execution environment", "T6": "Stack end watchpoint"}


# the paper uses American spelling (IEEE's reference is Merriam-Webster), the catalogue British (2026-12-01)
AMERICAN = {"randomisation": "randomization", "behaviour": "behavior"}


def label(iid, name):
    text = SHORT.get(iid, name)
    for british, american in AMERICAN.items():
        text = text.replace(british, american)
    return f"{iid}  {text}"


plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "axes.edgecolor": AXIS, "axes.labelcolor": INK2, "xtick.color": INK2,
                     "ytick.color": INK2, "text.color": INK, "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.8,
                     "pdf.fonttype": 42, "savefig.bbox": "tight", "savefig.dpi": 300})


def pct(x, digits=1):
    return "n/a" if x is None else f"{100 * x:.{digits}f}"


def ci(entry, digits=1):
    if not entry:
        return "n/a"
    if entry.get("ci_method") == "clopper_pearson_on_owners":
        # the exact interval of the small count rule describes the share of owners with the event, not the weighted
        # share of projects, so it is given with its own point estimate and never as the interval of the share (2026-12-01)
        k, n = entry["owners_with_event"], entry["owners"]
        return (f"{pct(entry['share'], digits)} (no interval, owners with the event {k} of {n}: "
                f"{pct(k / n, digits)} [{pct(entry['ci'][0], digits)}, {pct(entry['ci'][1], digits)}])")
    return f"{pct(entry['share'], digits)} [{pct(entry['ci'][0], digits)}, {pct(entry['ci'][1], digits)}]"


def version_key(tag):
    return [int(x) for x in re.findall(r"\d+", tag)]


def save(fig, out_dir, name):
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(out_dir, "figures", f"{name}.{ext}"))
    plt.close(fig)


def defaults_matrix(cat, baselines, target):
    """State of every item under the framework defaults, per release line: {item: {line: (state, safe)}}."""
    tags = sorted((t for t in os.listdir(baselines) if t.startswith("v")), key=version_key)
    out, lines = {}, []
    for tag in tags:
        p = os.path.join(baselines, tag, target + ".json")
        if not os.path.exists(p):
            continue
        line = ".".join(tag.lstrip("v").split(".")[:2])
        lines.append(line)
        with open(p) as f:
            conf = {k: tuple(v) for k, v in json.load(f).items()}
        for iid, st in catalogue.evaluate_all(cat, conf).items():
            out.setdefault(iid, {})[line] = st
    return out, lines


def fig_defaults(cat, baselines, out_dir):
    matrix, lines = defaults_matrix(cat, baselines, "esp32")
    items = [it for it in cat["items"] if any(st[1] is not None for st in matrix[it["id"]].values())]
    # rows 0.19 inch high until 2026-12-01 and 0.17 inch until 2026-12-02, tighter to keep 19 pages. The item labels grew from
    # 6.3 to 6.8 points on 2026-12-02, so that they print larger (fourth revision round)
    fig, ax = plt.subplots(figsize=(7.0, 0.16 * len(items) + 0.9))
    colour = {True: BLUE, False: ORANGE}
    for y, it in enumerate(items):
        for x, line in enumerate(lines):
            st, safe = matrix[it["id"]].get(line, ("absent", None))
            if st == "absent":
                continue
            face = colour.get(safe, NEUTRAL)
            ax.add_patch(plt.Rectangle((x + 0.06, y + 0.1), 0.88, 0.8, facecolor=face, edgecolor="none"))
            if safe is False:
                ax.text(x + 0.5, y + 0.5, "x", ha="center", va="center", color="white", fontsize=6.5, fontweight="bold")
    ax.set_xlim(0, len(lines))
    ax.set_ylim(len(items), 0)
    ax.set_xticks([x + 0.5 for x in range(len(lines))], lines, fontsize=6.5)
    ax.set_yticks([y + 0.5 for y in range(len(items))], [label(it["id"], it["name"]) for it in items], fontsize=6.8)
    ax.tick_params(length=0)
    ax.xaxis.tick_top()
    for s in ax.spines.values():
        s.set_visible(False)
    handles = [plt.Rectangle((0, 0), 1, 1, facecolor=c) for c in (BLUE, ORANGE, NEUTRAL)]
    ax.legend(handles, ["safe state by default", "not the safe state by default (x)", "exists, does not apply under the defaults"], loc="upper center",
              bbox_to_anchor=(0.5, -0.01), ncol=3, frameon=False, fontsize=7)
    ax.set_xlabel("ESP-IDF release line (target ESP32). Empty cell: the option does not exist in that release.", fontsize=7, labelpad=4)
    ax.xaxis.set_label_position("top")
    save(fig, out_dir, "fig_defaults_esp32")
    return matrix, lines


def safe_is_off(it):
    """Whether an item's safe state is the named feature switched off: an option that weakens security, or a choice
    whose only secure level is the disabled one (N5b, RC4). The labels of Fig. 3 say so (second revision round)."""
    return it["polarity"] == "weakening" or it.get("secure_levels") == ["disabled"]


def fig_safe_share(res, out_dir, off_ids=frozenset()):
    rows = [(iid, v) for iid, v in res["items"].items() if v["tier"] == 1 and "default_safe" in v and v["safe"]["owners"] >= 100]
    rows.sort(key=lambda kv: (list(GROUPS).index(kv[1]["group"]), kv[0]))
    # rows 0.2 inch high until 2026-12-01 and 0.17 inch until 2026-12-02, tighter to keep 19 pages. The item labels grew from
    # 6.3 to 6.8 points on 2026-12-02
    fig, ax = plt.subplots(figsize=(7.0, 0.16 * len(rows) + 0.9))
    for y, (_iid, v) in enumerate(rows):
        s = v["safe"]
        mostly_safe_default = (v["default_safe"]["share"] or 0) >= 0.5
        # the exact interval of the small count rule describes owners, not the weighted share, so no bar is drawn (2026-12-01)
        owner_level = s.get("ci_method") == "clopper_pearson_on_owners"
        if not owner_level:
            ax.plot([100 * s["ci"][0], 100 * s["ci"][1]], [y, y], color=AXIS, linewidth=1.2, solid_capstyle="round", zorder=1)
        ax.plot([100 * s["share"]], [y], marker="o" if mostly_safe_default else "s", markersize=5.2, color=BLUE if mostly_safe_default else ORANGE,
                markeredgecolor="white", markeredgewidth=0.8, linestyle="none", zorder=2)
        ax.text(103, y, f"{pct(s['share'])}{' †' if owner_level else ''}", va="center", ha="left", fontsize=6.3, color=INK2)
    # an option that weakens security is in its safe state when it is off, so its label says so (second revision round,
    # 2026-12-01): the share shown for such an item is the share that does not switch it on
    ax.set_yticks(range(len(rows)), [label(iid, v["name"]) + ("  (safe: off)" if iid in off_ids else "") for iid, v in rows], fontsize=6.8)
    ax.set_ylim(len(rows) - 0.5, -0.5)
    ax.set_xlim(-2, 112)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_xlabel("Share of applicable projects in the safe state, percent (projects weighted by repository, 95% interval)")
    ax.grid(axis="x", color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    handles = [plt.Line2D([], [], marker="o", color=BLUE, linestyle="none", markersize=5),
               plt.Line2D([], [], marker="s", color=ORANGE, linestyle="none", markersize=5)]
    ax.legend(handles, ["framework default is the safe state", "framework default is not the safe state"], loc="upper center",
              bbox_to_anchor=(0.4, -0.07 - 0.9 / (0.2 * len(rows) + 0.9) * 0.1), ncol=2, frameon=False, fontsize=7)
    save(fig, out_dir, "fig_safe_share")


def fig_trend(res, out_dir):
    """H4 as tested: one project per owner, share with the event in each release cohort, exact 95% intervals.
    The two series are the two tested outcomes (part B section 7)."""
    from scipy import stats  # noqa: PLC0415  only this figure needs it
    h4 = res.get("h4_trend") or {}
    series = {"stack_protector_on": ("Compiler stack protector on", BLUE, "o"),
              "any_tier1_hardening": ("At least one tier 1 hardening", ORANGE, "s")}
    labels = None
    fig, ax = plt.subplots(figsize=(3.4, 2.05))   # 2.3 inch high until 2026-12-02, lower to keep 19 pages
    for key, (label, colour, marker) in series.items():
        e = h4.get(key)
        if not e or not e.get("cohorts"):
            continue
        labels = labels or e["cohorts"]
        xs, ys, lo, hi = [], [], [], []
        for x, (k, m) in enumerate(zip(e["with_event"], e["without_event"], strict=True)):
            n = k + m
            if n < 30:          # too few owners in a cohort for a share
                continue
            xs.append(x)
            ys.append(100 * k / n)
            lo.append(100 * (0.0 if k == 0 else stats.beta.ppf(0.025, k, n - k + 1)))
            hi.append(100 * (1.0 if k == n else stats.beta.ppf(0.975, k + 1, n - k)))
        if not xs:
            continue
        ax.fill_between(xs, lo, hi, color=colour, alpha=0.12, linewidth=0)
        ax.plot(xs, ys, color=colour, linewidth=1.6, marker=marker, markersize=4.5, markeredgecolor="white", markeredgewidth=0.8, label=label)
        ax.text(xs[-1] + 0.12, ys[-1], f"{ys[-1]:.1f}", va="center", fontsize=6.5, color=INK2)
    if labels is None:
        plt.close(fig)
        return
    ax.set_xticks(range(len(labels)), [lab.replace("up to ", "<=").replace(" to ", "-").replace(" and later", "+") for lab in labels], fontsize=6.5)
    ax.set_xlim(-0.3, len(labels) - 0.3)
    ax.set_ylim(bottom=0)
    ax.set_ylabel("Share of owners' projects, percent")
    ax.set_xlabel("Release cohort")
    ax.grid(axis="y", color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, fontsize=6.5, loc="upper left")
    save(fig, out_dir, "fig_trend")


def fig_natural_experiments(res, out_dir):
    """H3 context: safe share on every release line for the two items whose default changed (stated evidence only).
    The two panels share the y axis. A vertical line marks the change of the default."""
    h3 = res.get("h3_default_changes") or {}
    panels = [(iid, title) for iid, title in (("N8", "Provisioning without security"), ("N7b", "HTTP digest authentication"))
              if (h3.get(iid) or {}).get("by_line")]
    if not panels:
        return
    fig, axes = plt.subplots(1, len(panels), figsize=(3.4, 1.9), sharey=True)   # 2.1 inch high until 2026-12-02, lower to keep 19 pages
    axes = axes if len(panels) > 1 else [axes]
    for ax, (iid, title) in zip(axes, panels, strict=True):
        by = h3[iid]["by_line"]
        lines = [line for line, e in by.items() if e and e["owners"] >= 5]
        xs = list(range(len(lines)))
        ys = [100 * by[line]["share"] for line in lines]
        # no error bar where the small count rule gave an interval for the share of owners (2026-12-01)
        bars = [i for i, line in enumerate(lines) if by[line].get("ci_method") != "clopper_pearson_on_owners"]
        lo = [100 * by[lines[i]]["ci"][0] for i in bars]
        hi = [100 * by[lines[i]]["ci"][1] for i in bars]
        colours = [BLUE if cohort_number(line) >= cohort_number(h3[iid]["after_line"]) else ORANGE for line in lines]
        ax.vlines(bars, lo, hi, color=INK2, linewidth=0.8)
        ax.scatter(xs, ys, c=colours, s=18, zorder=3, edgecolors="white", linewidths=0.6)
        if h3[iid]["after_line"] in lines:
            ax.axvline(lines.index(h3[iid]["after_line"]) - 0.5, color=INK2, linewidth=0.8, linestyle=(0, (2, 2)))
        ax.set_xticks(xs, lines, fontsize=6, rotation=90)
        ax.set_title(title, fontsize=7)
        ax.set_ylim(-3, 103)
        ax.grid(axis="y", color=GRID, linewidth=0.6)
        ax.set_axisbelow(True)
        ax.set_xlabel("Release line", fontsize=7)
    axes[0].set_ylabel("Safe state, percent")
    save(fig, out_dir, "fig_natural_experiments")


def cohort_number(line):
    a, b = line.split(".")
    return int(a) * 100 + int(b)


def fig_zephyr(zres, out_dir):
    rules = [(s, v) for s, v in zres.get("rules", {}).items()
             if v["profile"] == "base" and ((v["in_line"] or {}).get("share", 0) > 0 or (v["against"] or {}).get("share", 0) > 0)]
    rules.sort(key=lambda kv: -((kv[1]["against"] or {}).get("share", 0) + (kv[1]["in_line"] or {}).get("share", 0)))
    rules = rules[:14]
    if not rules:
        return
    # Third revision round (2026-12-01): the long symbol names made the figure about 4.9 inches wide, so the paper
    # scaled it to about 68 % of its size in one column and its labels printed at about 5 pt. A narrower bar area
    # (3.4 to 2.4 inches), lower rows (0.27 to 0.2 inches) and a two-line axis title let it print at about 81 %, with
    # the symbol names at about 6 pt and the same printed height.
    fig, ax = plt.subplots(figsize=(2.4, 0.2 * len(rules) + 0.9))
    for y, (_s, v) in enumerate(rules):
        a, b = 100 * (v["in_line"] or {}).get("share", 0), 100 * (v["against"] or {}).get("share", 0)
        ax.barh(y - 0.19, a, height=0.34, color=BLUE)
        ax.barh(y + 0.19, b, height=0.34, color=ORANGE)
        # labels one step larger in the second revision round (2026-12-01), 6.5 pt on the lower rows of the third
        ax.text(a + 0.3, y - 0.19, f"{a:.1f}", va="center", fontsize=6.5, color=INK2)
        ax.text(b + 0.3, y + 0.19, f"{b:.1f}", va="center", fontsize=6.5, color=INK2)
    ax.set_yticks(range(len(rules)), [s for s, _v in rules], fontsize=7.5)
    ax.set_ylim(len(rules) - 0.5, -0.5)
    # the denominator is every analysed application, not only those that write the symbol (second revision round, 2026-12-01)
    ax.set_xlabel("Weighted share of all analyzed\napplications, percent", fontsize=7.5)
    ax.tick_params(axis="x", labelsize=6.5)
    ax.grid(axis="x", color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0)
    handles = [plt.Rectangle((0, 0), 1, 1, facecolor=BLUE), plt.Rectangle((0, 0), 1, 1, facecolor=ORANGE)]
    ax.legend(handles, ["set in line with the rule", "set against the rule"], frameon=False, fontsize=6.5, loc="lower right")
    save(fig, out_dir, "fig_zephyr_rules")


def table_strata(res):
    """Safe share of the headline items in every reporting stratum (part B sections 6 and 12)."""
    head_items = ["B1", "S1", "M1", "N4", "B6", "N2", "N8"]
    out = "| Stratum | " + " | ".join(head_items) + " |\n| --- |" + " ---: |" * len(head_items) + "\n"
    for stratum, items in res.get("items_by_stratum", {}).items():
        cells = []
        for iid in head_items:
            e = (items.get(iid) or {}).get("safe")
            cells.append(f"{ci(e)} (n={e['projects']})" if e and e["owners"] >= MIN_OWNERS_LISTED else "n/a")
        out += f"| {stratum} | " + " | ".join(cells) + " |\n"
    return out


def table_items(res, tier):
    head = ("| Item | Option | Applicable projects | Owners | Safe state, % [95% interval] | Unweighted, % | Repositories with a safe project "
            "| Default is safe, % | Hardened, % | Weakened, % |\n| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |\n")
    lines = []
    for iid, v in res["items"].items():
        if v["tier"] != tier:
            continue
        s = v["safe"]
        if "default_safe" in v:
            k_repo, n_repo = v.get("repositories_with_any_safe_project") or (0, 0)
            lines.append(f"| {iid} | {v['name']} | {s['projects']} | {s['owners']} | {ci(s)} | {pct(s['projects_with_event'] / s['projects'], 2)} | "
                         f"{k_repo} of {n_repo} | {pct(v['default_safe']['share'])} | "
                         f"{pct((v['departure_hardening'] or {}).get('share'), 2)} | {pct((v['departure_weakening'] or {}).get('share'), 2)} |")
        else:
            lines.append(f"| {iid} | {v['name']} | {s['projects']} | {s['owners']} | {s['projects_with_event']} of {s['projects']} projects "
                         "| n/a | n/a | n/a | n/a | n/a |")
    return head + "\n".join(lines) + "\n"


def main():
    adir, cat_path, baselines, out_dir = sys.argv[1:5]
    results_name = sys.argv[5] if len(sys.argv) > 5 else "results.json"
    os.makedirs(os.path.join(out_dir, "figures"), exist_ok=True)
    for old_file in os.listdir(os.path.join(out_dir, "figures")):
        # a figure that this run cannot draw (for example without data) must not survive from an earlier run
        os.remove(os.path.join(out_dir, "figures", old_file))
    os.makedirs(os.path.join(out_dir, "tables"), exist_ok=True)
    cat = catalogue.load(cat_path)
    with open(os.path.join(adir, results_name)) as f:
        res = json.load(f)
    zres = {}
    if os.path.exists(os.path.join(adir, "zephyr_results.json")):
        with open(os.path.join(adir, "zephyr_results.json")) as f:
            zres = json.load(f)
    stage = {}
    for name in ("stage1.json", "stage2.json"):
        with open(os.path.join(adir, name)) as f:
            stage[name[:-5]] = json.load(f)

    matrix, lines = fig_defaults(cat, baselines, out_dir)
    fig_safe_share(res, out_dir, frozenset(it["id"] for it in cat["items"] if safe_is_off(it)))
    fig_trend(res, out_dir)
    fig_natural_experiments(res, out_dir)
    fig_zephyr(zres, out_dir)

    with open(os.path.join(out_dir, "tables", "items_tier1.md"), "w") as f:
        f.write(table_items(res, 1))
    with open(os.path.join(out_dir, "tables", "items_by_stratum.md"), "w") as f:
        f.write(table_strata(res))
    with open(os.path.join(out_dir, "tables", "items_tier2.md"), "w") as f:
        f.write(table_items(res, 2))
    with open(os.path.join(out_dir, "tables", "defaults_esp32.md"), "w") as f:
        f.write("| Item | Option | " + " | ".join(lines) + " |\n| --- | --- |" + " --- |" * len(lines) + "\n")
        for it in cat["items"]:
            cells = []
            for line in lines:
                st, safe = matrix[it["id"]].get(line, ("absent", None))
                cells.append("" if st == "absent" else "n/a" if safe is None else (st + ("" if safe else " (!)")))
            f.write(f"| {it['id']} | {it['name']} | " + " | ".join(cells) + " |\n")
    if zres.get("rules"):
        with open(os.path.join(out_dir, "tables", "zephyr_rules.md"), "w") as f:
            f.write("| Symbol | Profile | Recommended | Set in line, % [95% interval] | Set against, % [95% interval] "
                    "| Board files in line | Board files against |\n| --- | --- | --- | ---: | ---: | ---: | ---: |\n")
            for s, v in zres["rules"].items():
                rec = v["recommended"] if not isinstance(v["recommended"], dict) else f"at least {v['recommended']['min']}"
                f.write(f"| {s} | {v['profile']} | {rec} | {ci(v['in_line'], 2)} | {ci(v['against'], 2)} "
                        f"| {v['board_file_in_line']} | {v['board_file_against']} |\n")

    # framework defaults of the newest scanned line, counted by tier and polarity (Section V.A of the paper)
    defaults = {}
    for target in ("esp32", "esp32c6"):
        m, ls = defaults_matrix(cat, baselines, target)
        last = ls[-1]
        c = {}
        for it in cat["items"]:
            st, safe = m[it["id"]].get(last, ("absent", None))
            if safe is None:
                continue
            key = f"tier{it['tier']}_{it['polarity']}_{'safe' if safe else 'unsafe'}"
            c[key] = c.get(key, 0) + 1
            c.setdefault("items", {}).setdefault(key, []).append(it["id"])
        c["line"] = last
        defaults[target] = c
    # tier 1 protections that exist for the ESP32 in each release line (the framework offers more of them over time)
    m32, ls32 = defaults_matrix(cat, baselines, "esp32")
    protections_by_line = {line: sum(1 for it in cat["items"] if it["tier"] == 1 and it["polarity"] == "protection"
                                     and m32[it["id"]].get(line, ("absent", None))[0] != "absent") for line in ls32}
    # names of the configuration files that the default build does not read, grouped (threats to validity).
    # Stage 2 records them per project, after it has worked out which files the build reads.
    unused = collections.Counter()
    with open(os.path.join(adir, "esp_items.jsonl")) as f:
        for line in f:
            r = json.loads(line)
            if "items" not in r or "sdkconfig_files_not_used" not in r:
                continue
            groups = set()
            for name in r["sdkconfig_files_not_used"]:
                if name.startswith("sdkconfig.defaults."):
                    groups.add("defaults_for_another_chip" if CHIP_SUFFIX.match(name.split(".", 2)[2]) else "other_defaults")
                elif name.endswith(".old"):
                    groups.add("backup")
                elif name.startswith("sdkconfig.ci"):
                    groups.add("continuous_integration")
                elif name.endswith(".h"):
                    groups.add("header")
                else:
                    groups.add("named_after_a_board_or_variant")
            unused.update(groups)
    changes = []
    for it in cat["items"]:
        seq = [(line, matrix[it["id"]].get(line, ("absent", None))) for line in lines]
        for (l1, s1), (l2, s2) in itertools.pairwise(seq):
            if s1[1] is not None and s2[1] is not None and s1[1] != s2[1]:
                changes.append({"item": it["id"], "from_line": l1, "to_line": l2, "from_state": s1[0], "to_state": s2[0], "target": "esp32"})
    # part B section 8: defaults and default changes for every target, not only the ESP32 (review 2, C18)
    changes_all = []
    with open(os.path.join(baselines, "summary.json")) as f:
        all_targets = sorted({t for tag in json.load(f).values() for t in tag["targets"]})
    # defaults compared across chips within one release line: does an item's default ever differ in its safe state
    # between two chips, or only in whether the item applies at all? (the chip is inferred for part of the projects)
    safe_by_item_line = collections.defaultdict(lambda: collections.defaultdict(set))
    applies_by_item_line = collections.defaultdict(lambda: collections.defaultdict(set))
    for target in all_targets:
        mt, lt = defaults_matrix(cat, baselines, target)
        for it in cat["items"]:
            for line in lt:
                st, safe = mt[it["id"]].get(line, ("absent", None))
                if st != "absent":
                    applies_by_item_line[it["id"]][line].add(safe is not None)
                    if safe is not None:
                        safe_by_item_line[it["id"]][line].add(bool(safe))
    def differs(by_line):
        return sorted(i for i, v in by_line.items() if any(len(x) > 1 for x in v.values()))
    chip_defaults = {"items_with_safe_state_differing_between_chips": differs(safe_by_item_line),
                     "items_whose_applicability_differs_between_chips": differs(applies_by_item_line), "chips": len(all_targets)}
    for target in all_targets:
        mt, lt = defaults_matrix(cat, baselines, target)
        with open(os.path.join(out_dir, "tables", f"defaults_{target}.md"), "w") as f:
            f.write("| Item | Option | " + " | ".join(lt) + " |\n| --- | --- |" + " --- |" * len(lt) + "\n")
            for it in cat["items"]:
                cells = []
                for line in lt:
                    st, safe = mt[it["id"]].get(line, ("absent", None))
                    cells.append("" if st == "absent" else "n/a" if safe is None else (st + ("" if safe else " (!)")))
                f.write(f"| {it['id']} | {it['name']} | " + " | ".join(cells) + " |\n")
        for it in cat["items"]:
            seq = [(line, mt[it["id"]].get(line, ("absent", None))) for line in lt]
            for (l1, s1), (l2, s2) in itertools.pairwise(seq):
                if s1[1] is not None and s2[1] is not None and s1[1] != s2[1]:
                    changes_all.append({"item": it["id"], "from_line": l1, "to_line": l2, "from_state": s1[0], "to_state": s2[0], "target": target})
    with open(os.path.join(out_dir, "tables", "default_changes_all_targets.md"), "w") as f:
        f.write("| Target | Item | From line | To line | From | To |\n| --- | --- | --- | --- | --- | --- |\n")
        f.writelines(f"| {c['target']} | {c['item']} | {c['from_line']} | {c['to_line']} | {c['from_state']} | {c['to_state']} |\n" for c in changes_all)
    # the flat list of numbers the paper may quote, each with the place it comes from
    numbers = {"flow": {**stage["stage1"], **{"stage2_" + k: v for k, v in stage["stage2"].items()}},
               "population": res["population"], "h1": res["h1_default_following"], "h2": res["h2_asymmetry"], "h3": res["h3_default_changes"],
               "h4": res["h4_trend"], "h5": res["h5_correlates"], "holm": res.get("holm", {}), "validation": res["validation"],
               "co_occurrence": res["co_occurrence_projects"], "sensitivity": res["sensitivity"],
               "explicit_choices_esp": res.get("explicit_choices_esp"),
               "exploratory": res.get("exploratory"), "sensitivity_hypotheses": res.get("sensitivity_hypotheses"),
               "holm_family_size": res.get("holm_family_size"),
               "items": {iid: {"safe": v["safe"], "default_safe": v.get("default_safe"), "hardening": v.get("departure_hardening"),
                               "weakening": v.get("departure_weakening"), "states": v.get("states"),
                               "repositories_with_any_safe_project": v.get("repositories_with_any_safe_project")} for iid, v in res["items"].items()},
               "zephyr": {k: zres.get(k) for k in ("population", "summary", "summary_application_class", "context", "markers", "rules",
                                                    "selection", "frozen_rule", "without_unresolved_selection",
                                                    "without_any_unresolved_selection")},
               "defaults": defaults, "default_changes_esp32": changes, "default_changes_all_targets": changes_all,
               "protections_by_line_esp32": protections_by_line, "chip_defaults": chip_defaults,
               "unused_configuration_files_by_group": dict(unused)}
    with open(os.path.join(out_dir, "numbers.json"), "w") as f:
        json.dump(numbers, f, indent=1)
    n_fig, n_tab = len(os.listdir(os.path.join(out_dir, "figures"))), len(os.listdir(os.path.join(out_dir, "tables")))
    print(f"report written to {out_dir}: figures {n_fig}, tables {n_tab}")


if __name__ == "__main__":
    main()
