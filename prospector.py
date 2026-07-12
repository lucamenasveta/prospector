"""
Prospector — a Python lead-generation tool.

Takes a messy CSV of prospect businesses and outputs an outreach-ready CSV:
cleaned, deduped, scored, and sorted with the hottest leads on top.

Usage:
    python prospector.py raw_leads.csv
    python prospector.py raw_leads.csv -o my_call_list.csv

Input CSV columns (extra columns are kept as-is):
    name, phone, website, instagram, ig_followers, has_video, independent
"""

import argparse
import csv
import re
import sys

# ---------------------------------------------------------------------------
# 1. CLEAN — normalize each row so messy data doesn't break scoring or deduping
# ---------------------------------------------------------------------------

def clean(row):
    """Return a normalized copy of one lead row."""
    r = {k.strip().lower(): (v or "").strip() for k, v in row.items()}

    # Title-case the business name, collapse repeated spaces
    r["name"] = re.sub(r"\s+", " ", r.get("name", "")).title()

    # Keep digits and leading + only: "081-234 5678" -> "0812345678"
    r["phone"] = re.sub(r"(?!^\+)\D", "", r.get("phone", ""))

    # Make sure the website has a scheme so links are clickable
    site = r.get("website", "")
    if site and not site.startswith("http"):
        site = "https://" + site
    r["website"] = site.lower()

    # Normalize IG handle: strip URL parts and @, lowercase
    ig = r.get("instagram", "").lower()
    ig = ig.replace("https://", "").replace("http://", "")
    ig = ig.replace("www.instagram.com/", "").replace("instagram.com/", "")
    r["instagram"] = ig.strip("@/ ")

    # Normalize yes/no style fields
    for field in ("has_video", "independent"):
        val = r.get(field, "").lower()
        r[field] = "yes" if val in ("yes", "y", "true", "1") else "no" if val else ""

    # Follower count -> int (empty/junk becomes 0)
    followers = re.sub(r"\D", "", r.get("ig_followers", ""))
    r["ig_followers"] = int(followers) if followers else 0

    return r


# ---------------------------------------------------------------------------
# 2. DEDUPE — same business often appears twice with slightly different names
# ---------------------------------------------------------------------------

def dedupe_key(row):
    """Fingerprint a business: lowercase name with punctuation/spaces removed."""
    return re.sub(r"[^a-z0-9]", "", row["name"].lower())


def dedupe(rows):
    seen, unique = set(), []
    for r in rows:
        key = dedupe_key(r)
        if key and key not in seen:
            seen.add(key)
            unique.append(r)
    return unique


# ---------------------------------------------------------------------------
# 3. SCORE — my Ideal Customer Profile as explicit, tweakable rules (max 10)
# ---------------------------------------------------------------------------

def score(row):
    s = 0
    if row["instagram"]:
        s += 2                                  # active on IG = marketing budget exists
    if row["has_video"] == "no":
        s += 3                                  # no video content = clear gap I can pitch
    if row["independent"] == "yes":
        s += 3                                  # independents decide fast; chains stall
    if 1_000 <= row["ig_followers"] <= 50_000:
        s += 2                                  # big enough to pay, small enough to need help
    return s


# ---------------------------------------------------------------------------
# 4. OUTPUT — ranked CSV, hottest leads first, ready for personalization notes
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Turn a messy lead list into a ranked call list.")
    parser.add_argument("input", help="raw leads CSV")
    parser.add_argument("-o", "--output", default="outreach_ready.csv")
    args = parser.parse_args()

    try:
        with open(args.input, newline="", encoding="utf-8-sig") as f:
            raw = list(csv.DictReader(f))
    except FileNotFoundError:
        sys.exit(f"error: {args.input} not found")
    if not raw:
        sys.exit("error: input file has no rows")

    rows = dedupe([clean(r) for r in raw])
    for r in rows:
        r["fit_score"] = score(r)
    rows.sort(key=lambda r: r["fit_score"], reverse=True)

    fieldnames = list(rows[0].keys()) + ["personalization_note"]
    with open(args.output, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"{len(raw)} raw rows -> {len(rows)} unique leads -> {args.output}")
    print("Top 5:")
    for r in rows[:5]:
        print(f"  [{r['fit_score']}/10] {r['name']}  @{r['instagram'] or '-'}")


if __name__ == "__main__":
    main()
