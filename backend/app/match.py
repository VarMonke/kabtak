"""Match a question to a scheme. Plain code: no database, no AI.

A wrong scheme is worse than no scheme. Words that many schemes share ("national", "matric")
only count next to each other, and a tie goes back to the user as a choice.
"""
import re

CLASSES = {c: n for n, r in enumerate("i ii iii iv v vi vii viii ix x xi xii".split(), 1) for c in (r, str(n))}


def tokens(text: str) -> list[str]:
    text = re.sub(r"['’]", "", text.lower())
    text = re.sub(r"\b(pre|post)matric", r"\1 matric", text)
    text = re.sub(r"\bdisab\w+", "disability", text)  # disabled, disabilities
    text = re.sub(r"\bcine\b", "cinema", text)
    # drop plural endings, which also makes 'nmms' find NMMSS
    return [w.rstrip("s") if len(w.rstrip("s")) > 1 else w for w in re.findall(r"[a-z0-9]+", text)]


# in names and notice titles, but say nothing about which scheme it is
FILLER = set(tokens("""a an and are at by for from in is of on or the till to under who with
    scholarship scheme yojana student application apply submission submit portal ministry union
    last date deadline timeline extension extended extends open now fresh currently receiving renewal academic year ay
    january february march april may june july august september october november december"""))

# shared by many schemes: alone they point nowhere, together they can ("pre matric")
SHARED = set(tokens("""national central sector state government department board institute india indian
    college university school class pre post matric top higher graduate under professional
    technical degree diploma course study studies education welfare merit meritorious based means cum special specially
    financial assistance support free coaching fellowship junior senior research talent formally selected
    pm prime minister ward worker mine children person personnel police armed force care beneficiaries
    terror attack during energy assam kolkata schedule ut ug pg"""))

# a job at the railways is not a scholarship from the railways
JOBS = set(tokens("recruitment vacancy vacancies job bharti naukri"))

# what people call a scheme when other schemes' names contain the same words
NICKNAMES = {"csss": r"\bcentral sector (scheme of )?scholarship\b"}


def score(query: list[str], names: list[list[str]]) -> tuple[int, int]:
    """(distinctive words, all words) of the query that name this scheme; zeros unless they point at it."""
    known = {w for name in names for w in name}
    hits = {w for w in query if w in known and w not in FILLER and not w.isdigit()}
    pairs = {p for name in names for p in zip(name, name[1:])}
    phrase = any(a in hits and b in hits and (a, b) in pairs for a, b in zip(query, query[1:]))
    return (len(hits - SHARED), len(hits)) if phrase or hits - SHARED else (0, 0)


def match_schemes(q: str, names_by_key: dict[str, list[str]]) -> list[str]:
    """Keys of the best matching schemes: none, one, or several when the question fits them equally."""
    query = tokens(q)
    if JOBS & set(query):
        return []
    scores = {}
    for key, names in names_by_key.items():
        own, total = score(query, [tokens(n) for n in [key, *names]])
        if total and key in NICKNAMES and re.search(NICKNAMES[key], " ".join(query)):
            total += 1
        scores[key] = (own, total)
    return top(scores)


def top(scores: dict) -> list[str]:
    best = max(scores.values(), default=0)
    return sorted(k for k, s in scores.items() if s == best) if best not in (0, (0, 0)) else []


# --- persona matching: "i'm in grade 11 and my parents can't pay my jee fees" ---
# plain code again: cue classes mapped conservatively onto verbatim eligibility phrases.
INCOME_CUES = ("cant pay", "cannot pay", "afford", "poor", "economically", "low income",
               "no money", "financially")
OCCUPATIONS = {  # what the user says -> what the notice says
    r"beedi|bidi": "beedi",
    r"cinema|cine": "cine",
    r"(?<!of )mines?|miners?": "(?:mine|iomc|lsdm)",  # the portal's short forms for ore and stone mines
    r"farmers?|farming": "farm",
    r"labou?rers?|labou?r": "labour",
}


def class_numbers(text: str) -> set[int]:
    """'Class IX' -> {9}, 'Classes X to XII' -> {10, 11, 12}, 'grade 11' -> {11}"""
    out = set()
    for a, b in re.findall(r"\b(?:class|classes|grade|standard|std)\s+(\w+)(?:\s*(?:to|-|–)\s*(\w+))?", text.lower()):
        first = CLASSES.get(a)
        if first:
            out.update(range(first, max(first, CLASSES.get(b, 0)) + 1))
    return out


def persona_cues(q: str) -> dict:
    ql = re.sub(r"['’]", "", q.lower())
    about_me = re.search(r"\b(im|i am|my|me)\b", ql)
    return {
        "income": any(c in ql for c in INCOME_CUES) or bool(about_me and re.search(r"\bfees?\b", ql)),
        "grades": class_numbers(ql),
        "occupations": [says for asks, says in OCCUPATIONS.items() if re.search(rf"\b(?:{asks})\b", ql)],
    }


def score_persona(cues: dict, phrases: list[str]) -> tuple[int, list[str]]:
    """score one scheme's phrases against the persona; return score + matched phrases."""
    classes = set().union(*map(class_numbers, phrases))
    if cues["grades"] and classes and max(cues["grades"]) < min(classes):
        return 0, []  # too young for it, whatever else fits
    points, hits = 0, []
    patterns = [(2, r"economically|financially|weaker|income")] if cues["income"] else []
    patterns += [(3, rf"\b{occ}") for occ in cues["occupations"]]
    fits = [(worth, [p for p in phrases if re.search(pattern, p.lower())]) for worth, pattern in patterns]
    fits.append((2, [p for p in phrases if cues["grades"] & class_numbers(p)]))
    for worth, found in fits:
        if found:  # once per cue: a scheme does not fit better because it repeats itself
            points += worth
            hits += found
    return points, list(dict.fromkeys(hits))


def match_persona(cues: dict, phrases_by_key: dict[str, list[str]]) -> list[str]:
    """Keys of the schemes that fit the situation best: none, one, or several."""
    return top({k: score_persona(cues, phrases)[0] for k, phrases in phrases_by_key.items()})
