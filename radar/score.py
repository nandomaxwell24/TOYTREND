"""Turn news counts and sourced facts into a stage and a next step."""
import re
CAP, MIN = 100, 10
RIGHTS = ("open", "licence", "partners", "unknown", "taken", "closed")
REGIONS = ("EU", "UK", "US", "IL", "WW")  # WW = rest of world
ORDER = ["Contact now", "Contact, test small", "Ask for rights", "Pitch a licence", "Rights taken", "Watch", "Skip"]


HOME = {"US": r"\bUS\b", "UK": r"\bUK\b", "EU": r"Germany|Netherlands|Dutch|France|Italy|Spain"}


def change(counts):
    """Latest 60 days / same season a year earlier. None when it cannot be measured."""
    a, b = counts[0], counts[-1]
    if a is None or b is None or b < MIN or a >= CAP - 5:
        return None
    return round(b / max(a, 1), 1)


def stage(counts, demand=None):
    """Reported business facts (demand: up/down/hot) outrank news volume."""
    if demand in ("down", "hot", "up"):
        return {"down": "Cooling", "hot": "Peaking", "up": "Rising"}[demand]
    if counts[-1] is None:
        return "No data"
    if counts[-1] < MIN:
        return "Early"
    if change(counts) is None:
        return "Steady"
    c = counts[-1] / max(counts[0], 1)  # unrounded, so 1.47 is not 1.5
    return "Rising" if c >= 1.5 else "Cooling" if c <= 0.67 else "Steady"


def action(rights, st):
    if rights not in RIGHTS:
        raise ValueError(f"bad rights {rights}")
    if rights == "closed":
        return "Skip"
    if rights == "open":
        return "Contact, test small" if st in ("Cooling", "Peaking") else "Contact now"
    if st == "Cooling":
        return "Ask for rights" if rights == "partners" else "Skip"
    if st == "Peaking":
        return "Watch"
    return {"licence": "Pitch a licence", "taken": "Rights taken"}.get(rights, "Ask for rights")


def score(b, counts):
    for k in ("id", "name", "type", "owner", "why", "risk", "rights", "sources"):
        if not b.get(k):
            raise ValueError(f"{b.get('id')}: missing {k}")
    if not all(u.startswith("https://") or u.startswith("http://") for _, u in b["sources"]):
        raise ValueError(f"{b['id']}: bad source")
    st = stage(counts, b.get("demand"))
    acts = {r: action(b["rights"][r], st) for r in REGIONS}
    if "open" in b["rights"].values():  # an owner seeking partners is worth asking everywhere
        acts = {r: "Ask for rights" if a == "Skip" else a for r, a in acts.items()}
    acts["ALL"] = min(acts.values(), key=ORDER.index)
    # Be first: not at its peak, and no distributor known there, and not the owner's home market
    first = {r: st in ("Rising", "Early") and (
        b["rights"][r] == "open" or b["rights"][r] == "unknown" and not re.search(HOME.get(r, r"$^"), b["owner"])) for r in REGIONS}
    first["ALL"] = any(first.values())
    uses = any(v in ("open", "partners", "taken") for v in b["rights"].values())
    return {**b, "first": first, "uses_partners": uses, "news": counts, "change": change(counts), "stage": st, "actions": acts}


def rank(rows, region="EU"):
    s = ["Rising", "Early", "Steady", "Peaking", "Cooling", "No data"]
    return sorted(rows, key=lambda r: (ORDER.index(r["actions"][region]), s.index(r["stage"]), -(r["change"] or 0), r["name"]))
