# Prospector

A Python lead-generation tool, built with Claude AI from my own spec and ICP scoring rules. Takes a messy CSV of prospect businesses and outputs an outreach-ready call list: cleaned, deduped, scored against an Ideal Customer Profile, and sorted with the hottest leads on top.

## Usage

```
python prospector.py raw_leads.csv
python prospector.py raw_leads.csv -o my_call_list.csv
```

## What it does

1. **Clean** — normalizes names, phone numbers, websites, and Instagram handles so messy data doesn't break anything downstream
2. **Dedupe** — fingerprints each business by name so "BASE Bangkok" and "base bangkok" collapse into one lead
3. **Score** — rates every lead 1–10 against explicit ICP rules (active on IG, no video content, independently owned, follower count in the sweet spot). Edit `score()` to change the ICP.
4. **Rank** — outputs a CSV sorted hottest-first, with a blank `personalization_note` column ready for outreach prep

## Example

Included `raw_leads.csv` has 12 messy rows (duplicates, inconsistent phone/URL/handle formats). Running the tool produces 10 unique, ranked leads in under a second.

## Roadmap

- v2: pull leads live from the Google Places API
- v3: AI-drafted personalization notes per lead
- v4: push the ranked list into HubSpot via its API

No dependencies — Python 3 standard library only.
