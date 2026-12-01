#!/usr/bin/env python3
"""Exploratory checks of the validation, added on 2026-12-01 after a pre-submission review. Not part of the frozen method.

usage: explore_validation.py <esp_items.jsonl> <results.json> <catalogue.json> <explore_rater_items.json> <out.json>

1. The diagnostic "projects where file and tree differ on an item" of stage 2, broken down by kind. A full file is
   read in two ways: its own values (the state that the prevalence uses) and the values after the framework's library
   loads it into the release tree. Where the two differ, stage 2 leaves the item's departure out. The kinds are: the
   file omits an item that the tree defines (the item does not apply by the file and is left out of every analysis),
   the file holds a value for an item that the tree does not apply (counted in the prevalence, left out of the
   departures), and both apply with different values.
2. How many pairs the prevalence counts but the departure analyses (H1, H2) leave out, for tier 1 items.
3. The round trip check (fragments alone against the committed full file) per headline item and direction, and split
   by whether the project holds its own Kconfig files.
4. A bound on what the two Bluetooth options that the catalogue left out (Threats) can change: the H1 median moves
   at most one rank, and a weighted share moves at most by the weight of the repositories that set them against the
   default.
Added in the second revision round of 2026-12-01, so that the published aggregates show each item and not only the
totals: the pairs left out of the departures per tier 1 item with the item's two denominators, the round trip of
every tier 1 item in both directions (the eight items above keep their entries), how many of the 45 items of H1 keep
the default in at least a given share of projects, and the bound as an upper limit rounded up.
Refuses to run as root.
"""
import collections
import json
import math
import os
import statistics
import sys

if os.geteuid() == 0:
    sys.exit("refusing to run as root. Use scripts/as_census.sh")

KEY_ITEMS = ("B1", "S1", "M1", "N1", "N4", "B6", "N8", "N7b")


def main():
    items_path, results_path, cat_path, rater_path, out_path = sys.argv[1:6]
    with open(cat_path) as f:
        tier = {it["id"]: it["tier"] for it in json.load(f)["items"]}
    with open(results_path) as f:
        res = json.load(f)
    with open(rater_path) as f:
        rater = json.load(f)
    h1_ids = set(res["h1_default_following"]["item_ids"])

    kinds = collections.Counter()
    kind_projects = collections.defaultdict(set)
    kind_items = collections.defaultdict(collections.Counter)
    excluded = collections.Counter()      # tier 1 pairs with a state but without a departure
    excluded_h1 = collections.Counter()
    excluded_by_item = collections.Counter()
    full_evaluated = 0
    tier1_items = sorted(i for i, t in tier.items() if t == 1)
    rt = {i: collections.Counter() for i in [*KEY_ITEMS, *(i for i in tier1_items if i not in KEY_ITEMS)]}
    rt_own = {True: collections.Counter(), False: collections.Counter()}
    with open(items_path) as f:
        for line in f:
            r = json.loads(line)
            if r.get("foreign") or r.get("error") or "items" not in r:
                continue
            key = f"{r['repo']}:{r['dir']}"
            full_evaluated += r["stratum"] == "full"
            for i, (_st, safe, _dst, _dsafe, dep) in r["items"].items():
                if safe is not None and dep is None and tier.get(i) == 1:
                    excluded["pairs"] += 1
                    excluded_by_item[i] += 1
                    if i in h1_ids:
                        excluded_h1[i] += 1
            for i, tree_state in (r.get("file_and_tree_differ") or {}).items():
                safe = r["items"][i][1]
                if safe is None:
                    kind = "file_omits_item_tree_applies"
                elif tree_state in ("not_applicable", "absent"):
                    kind = "file_value_tree_does_not_apply"
                else:
                    kind = "both_apply_values_differ"
                kinds[kind] += 1
                kind_projects[kind].add(key)
                kind_items[kind][i] += 1
                if kind == "both_apply_values_differ":
                    kinds[kind + "_tier1"] += tier.get(i) == 1
            if r.get("has_both"):
                own = (r.get("n_kconfig_files") or 0) > 0
                rt_own[own]["projects"] += 1
                rt_own[own]["compared"] += r.get("round_trip_compared", 0)
                rt_own[own]["differ"] += len(r.get("round_trip_differ") or {})
                differ = r.get("round_trip_differ") or {}
                for i, counts in rt.items():
                    if i not in r["items"]:
                        continue
                    safe = r["items"][i][1]
                    if safe is None:
                        continue
                    counts["full_file_applies"] += 1
                    counts["full_file_safe"] += bool(safe)
                    if i in differ:
                        counts["full_safe_fragments_unsafe" if safe else "full_unsafe_fragments_safe"] += 1

    file_tree = {"projects": len(set().union(*kind_projects.values())) if kind_projects else 0, "full_file_projects_evaluated": full_evaluated}
    for kind in ("file_omits_item_tree_applies", "file_value_tree_does_not_apply", "both_apply_values_differ"):
        top = kind_items[kind].most_common(1)
        file_tree[kind] = {"pairs": kinds[kind], "projects": len(kind_projects[kind]),
                           "top_item": top[0][0] if top else None, "top_item_pairs": top[0][1] if top else 0}
    file_tree["both_apply_values_differ"]["tier1_pairs"] = kinds["both_apply_values_differ_tier1"]

    h2 = res["h2_asymmetry"]
    departure_pairs = h2["pairs_with_unsafe_default"] + h2["pairs_with_safe_default"]
    largest = max(((i, c / res["items"][i]["safe"]["projects"]) for i, c in excluded_h1.items()), key=lambda t: t[1], default=(None, 0.0))
    exclusions = {"tier1_pairs_with_state_without_departure": excluded["pairs"], "tier1_departure_pairs": departure_pairs,
                  "share_of_departure_pairs": excluded["pairs"] / (departure_pairs + excluded["pairs"]),
                  "h1_items_with_exclusions": len(excluded_h1), "h1_item_largest_exclusion": largest[0], "h1_largest_exclusion_share": largest[1]}

    round_trip = {i: dict(c, full_file_safe_missed_by_fragments=c["full_safe_fragments_unsafe"]) for i, c in rt.items()}
    by_own = {("with_own_kconfig" if k else "without_own_kconfig"): dict(v, agreement=1 - v["differ"] / v["compared"] if v["compared"] else None)
              for k, v in rt_own.items()}

    # bound for the two Bluetooth options (Threats, catalogue): H1 is a median over the item shares of keeping the
    # default, so two more items move it at most one rank up or down. A weighted share counts each repository once,
    # so the repositories that set either option against the default can move it by at most their number over all
    # repositories.
    keep = sorted(res["items"][i]["departure_none"]["share"] for i in res["h1_default_following"]["item_ids"])
    mid = len(keep) // 2
    bound = {"h1_items": len(keep), "h1_median_recomputed": statistics.median(keep), "h1_median_one_rank_down": keep[mid - 1],
             "h1_median_one_rank_up": keep[mid + 1], "repositories_departing": rater["repositories_departing_either"],
             "repositories_writing": rater["repositories_writing_either"],
             "weighted_share_max_change": rater["repositories_departing_either"] / res["population"]["repositories"]}
    # second revision round: the bound as an upper limit in percentage points, rounded up so that it is never understated
    bound["weighted_share_max_change_points_rounded_up"] = math.ceil(100 * bound["weighted_share_max_change"] * 1000) / 1000
    bound["population_repositories"] = res["population"]["repositories"]
    # pairs left out of the departures per tier 1 item, next to the item's prevalence and departure denominators
    by_item = {i: {"excluded_pairs": c, "prevalence_projects": res["items"][i]["safe"]["projects"],
                   "departure_projects": (res["items"][i].get("departure_none") or {}).get("projects"), "in_h1": i in h1_ids}
               for i, c in sorted(excluded_by_item.items())}
    # how the 45 item shares of H1 spread: the number of items in which at least a given share of projects keeps the
    # default, and the items below the lowest threshold with their shares
    shares = {i: res["items"][i]["departure_none"]["share"] for i in res["h1_default_following"]["item_ids"]}
    spread = {"items": len(shares), "at_least": {f"{t:.2f}": sum(1 for s in shares.values() if s >= t) for t in (0.90, 0.95, 0.98, 0.99)},
              "below_0.98": {i: s for i, s in sorted(shares.items(), key=lambda kv: kv[1]) if s < 0.98}}
    out = {"note": "Exploratory, added 2026-12-01 after a pre-submission review. Not part of the frozen method.",
           "file_and_tree": file_tree, "departure_exclusions": exclusions, "round_trip_by_item": round_trip,
           "round_trip_by_own_kconfig": by_own, "catalogue_bound": bound,
           "departure_exclusions_by_item": by_item, "h1_item_spread": spread}
    with open(out_path, "w") as f:
        json.dump(out, f, indent=1)
    print(json.dumps({"file_and_tree_projects": file_tree["projects"], "excluded_pairs": excluded["pairs"],
                      "h1_median": bound["h1_median_recomputed"]}))


if __name__ == "__main__":
    main()
