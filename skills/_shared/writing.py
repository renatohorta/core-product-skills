"""cp-writing: signals of text that hides the point, the owner or the ask (EN and PT-BR). Standard library only.

`check(text)` returns a list of signals; a signal is a hint, never a rule: the writer reads the passage and decides.
Nothing here rewrites text or calls a model.
"""
import datetime
import re
import unicodedata

# (pattern on lowercase, accent-free text, kind, suggestion)
TERMS = [
    # crutch words
    (r"\brobust(o|a|os|as)?\b", "crutch", "say what changed and the effect (\"fails less\", \"handles 3x the load\")"),
    (r"\bleverag(e|es|ed|ing)\b|\balavanc(ar|a|amos)\b", "crutch", "name the concrete effect"),
    (r"\bseamless(ly)?\b|\bstreamlin(e|ed|ing)\b|\bholistic(ally)?\b|\bsynerg(y|ies)\b", "crutch", "say what the user or team now does differently"),
    (r"\bcutting-edge\b|\bbest-in-class\b|\bgame-?chang(er|ing)\b|\bworld-class\b", "crutch", "cut it, or give the number that proves it"),
    (r"\butili[sz](e|es|ed|ing)\b", "crutch", "use"),
    (r"\bpivotal\b|\bdelve\b|\btapestry\b|\blandscape\b|\bunlock(s|ed|ing)? the (power|potential)\b", "crutch", "plain word, or the fact"),
    (r"\botimiza(r|cao|coes|do|da)\b|\boptimi[sz](e|es|ed|ation|ing)\b", "crutch", "state the gain with a number"),
    (r"\bescalave(l|is)\b|\bscalable\b|\bsustentave(l|is)\b", "crutch", "cut it, or state the concrete gain"),
    (r"\bassertiv[oa]s?\b|\bcelere\b|\bagil\b", "crutch", "state what it does and how fast"),
    (r"\binsights?\b", "crutch", "say what you saw, with the number"),
    (r"\becossistema\b|\becosystem\b", "crutch", "name the parts"),
    (r"\bsolucoes\b|\bsolutions\b", "crutch", "name the product or feature"),
    (r"\bgarant(ir|imos|indo)\b", "crutch", "say the action: \"from today X does Y\""),
    # empty phrases
    (r"\bit(?:'s| is) (worth|important to) (noting|note|mention|highlight)\b|\bit bears mentioning\b", "empty phrase", "cut; state the fact"),
    (r"\bvale (ressaltar|destacar|registrar|lembrar|mencionar)\b|\be importante (destacar|ressaltar|mencionar|lembrar)\b", "empty phrase", "cut; state the fact"),
    (r"\bin conclusion\b|\bin summary\b|\bto sum up\b|\bem suma\b|\bem resumo\b", "empty phrase", "the summary goes in the first line"),
    (r"\bsendo assim\b|\bdessa forma\b|\bnesse sentido\b|\bdiante disso\b|\bposto isso\b|\bconsequently\b|\bmoreover\b|\bfurthermore\b", "empty phrase", "cut the connective"),
    (r"\bi hope this (message |email )?finds you well\b|\bespero que (estejam|esteja) (todos )?bem\b", "empty phrase", "cut"),
    (r"\bdon'?t hesitate to\b|\bfeel free to (reach out|ask|contact)\b|\bplease let me know if\b|\bfico a disposicao\b|\bestou a disposicao\b|\bnao hesite[m]?\b|\bqualquer duvida\b", "empty phrase", "cut, or say where to ask"),
    (r"\bi(?:'d| would) be happy to\b|\bgreat question\b|\bcertainly!\b|\bas an ai\b", "empty phrase", "start with the answer"),
    (r"\bin today'?s (fast-paced|digital|modern)\b|\bat the end of the day\b|\bgoing forward\b|\bmoving forward\b", "empty phrase", "cut"),
    (r"\bpassando (para|pra) (comunicar|avisar|informar)\b|\bgostaria de (compartilhar|trazer|alinhar)\b", "empty phrase", "say what changed"),
    (r"\bem virtude d[eoa]s?\b|\bno que tange\b|\bno que diz respeito\b|\bcontamos com (a colaboracao|o apoio)\b", "empty phrase", "plain words; make the ask concrete"),
    (r"^\s*como parte d[aoe]s?\b|^\s*as part of\b", "empty phrase", "open with the fact: \"Yesterday we moved X to Y.\""),
    (r"\btalvez seja interessante\b|\bseria interessante considerar\b|\bit might be worth considering\b", "tone", "propose: \"Proposal: ...\""),
    # calques and borrowed jargon
    (r"\benderec(ar|ou|ado|ada|ando|amos)\b", "calque", "\"handle\", \"pass to\", \"fix\""),
    (r"\bperform(ar|ou|ando)\b", "calque", "give the number: \"converted 1.2%\""),
    (r"\bimpact(ar|ou|ando) positivamente\b|\bpositively impact\b", "calque", "say the effect and how much"),
    (r"\bmitig(ar|ando|ou|acao)\b", "calque", "say what it prevents"),
    (r"\ba nivel de\b", "calque", "\"in\", \"at\""),
    # structures
    (r"\bwhy (this|it) matters\??|\bpor que isso importa\??|\bmas afinal\b|\bo que muda na pratica\??", "structure", "the answer is the first sentence"),
    (r"\bnot (just|only|merely) [^.\n]{1,80}?(,| -|;) ?(but|it'?s)\b|\bnao (e|foi|era) (so|apenas|simplesmente)\b.{0,80}?(\bmas\b|\be sim\b|:)", "structure", "say the thing directly, without the contrast"),
    (r"\bnao apenas\b.{0,80}?\bmas tambem\b", "structure", "say the thing directly"),
    (r"\bo ponto (critico|central|chave) e\b|\bthe (key|critical) (point|takeaway) is\b", "structure", "state the point directly"),
    (r"\bsolicita-se\b|\bpassara a ser\b", "tone", "active voice: \"do not do X anymore\""),
    (r"\bajuda para\b|\bpreciso de ajuda\b|\bneed help with\b", "ask", "\"help\" is not an ask: name the action and the date"),
]

WEEKDAYS = {
    "monday": 0, "tuesday": 1, "wednesday": 2, "thursday": 3, "friday": 4, "saturday": 5, "sunday": 6,
    "segunda": 0, "terca": 1, "quarta": 2, "quinta": 3, "sexta": 4, "sabado": 5, "domingo": 6,
}
GREETING = re.compile(r"^\s*(hi|hello|hey|oi|ola|bom dia|boa tarde|boa noite|good (morning|afternoon|evening))\b.{0,40}[,!.]?\s*$")
ASK = re.compile(r"\b(can you|could you|would you|can someone|could someone|consegue|conseguem|pode|podem|poderia|poderiam|da pra|alguem)\b.*\?\s*$")
ADDRESSEE = re.compile(r"@\w|\b(team|squad|time) \w+,")
DATE = re.compile(r"\b(\d{4})-(\d{2})-(\d{2})\b|\b(\d{1,2})/(\d{1,2})(?:/(\d{2,4}))?\b")


def normalize(text: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", text.lower()) if unicodedata.category(c) != "Mn")


def _mask(line: str) -> str:
    return re.sub(r"`[^`]*`|\"[^\"]*\"|“[^”]*”", lambda m: " " * len(m.group(0)), line)


def check(text: str, *, strict: bool = False, today=None) -> list:
    """Signals found in `text`: [{"line", "excerpt", "kind", "hint"}]. Code fences are skipped."""
    today = today or datetime.date.today()
    out = []
    lines = text.splitlines()
    in_fence = False
    for n, line in enumerate(lines, 1):
        if line.strip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence or "cp-writing: off" in line:
            continue
        shown = line if strict else _mask(line)
        norm = normalize(shown)
        for pattern, kind, hint in TERMS:
            for m in re.finditer(pattern, norm):
                out.append({"line": n, "excerpt": line[m.start():m.end()] or m.group(0), "kind": kind, "hint": hint})
        if re.search(r"\s—\s|\s–\s", line):
            out.append({"line": n, "excerpt": "—", "kind": "structure", "hint": "dash as an aside: use a comma, a short parenthesis or another sentence"})
        if len(re.findall(r"\*\*[^*]+\*\*", line)) >= 4:
            out.append({"line": n, "excerpt": "**", "kind": "format", "hint": "too much bold: keep it for the ask or the date"})
        if re.match(r"^\s*(#+\s*)?(\*\*)?(:[a-z0-9_+-]+:|[\U0001F300-\U0001FAFF☀-➿])\s*\S", line) and len(line) < 80 \
                and not re.match(r"^\s*([\U0001F7E0-\U0001F7EB⚪⚫✅➡])", line):
            out.append({"line": n, "excerpt": line.strip()[:40], "kind": "format", "hint": "emoji at the head of a block: remove it, or keep one in the title"})
        if len(line.split()) > 70:
            out.append({"line": n, "excerpt": line[:40] + "…", "kind": "format", "hint": "long paragraph: split into short sentences or bullets"})
        for m in DATE.finditer(line):
            try:
                if m.group(1):
                    d = datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
                else:
                    year = m.group(6)
                    year = (int(year) + (2000 if len(year) == 2 else 0)) if year else today.year
                    d = datetime.date(year, int(m.group(5)), int(m.group(4)))
            except ValueError:
                out.append({"line": n, "excerpt": m.group(0), "kind": "date", "hint": "invalid date"})
                continue
            near = normalize(line[max(0, m.start() - 25): m.end() + 25])
            named = next((i for w, i in WEEKDAYS.items() if re.search(r"\b" + w, near)), None)
            if named is not None and named != d.weekday():
                real = next(w for w, i in WEEKDAYS.items() if i == d.weekday())
                out.append({"line": n, "excerpt": m.group(0), "kind": "date", "hint": f"{d.isoformat()} is a {real}, not the weekday written"})
    paragraphs = [p for p in re.split(r"\n\s*\n", text) if p.strip()]
    for p in paragraphs[:1]:
        first = next((l for l in p.splitlines() if l.strip() and not l.strip().startswith(("#", "<!--"))), "")
        if GREETING.match(normalize(first)) or re.search(r"how are you( today)?\??|tudo bem( por ai)?\??", normalize(first)):
            out.append({"line": lines.index(first) + 1 if first in lines else 1, "excerpt": first.strip()[:40], "kind": "structure",
                        "hint": "the first line is a greeting: open with the point, the ask or the goal"})
    body = normalize("\n".join(l for l in lines if not l.startswith("```")))
    if any(ASK.search(l) for l in body.splitlines()) and not ADDRESSEE.search(body):
        out.append({"line": 1, "excerpt": "(text)", "kind": "ask", "hint": "an ask with no addressee: name one person (@name) and a date"})
    return out


def format_signals(signals, name="") -> str:
    prefix = f"{name}:" if name else ""
    lines = [f"{prefix}{s['line']}: [{s['kind']}] '{s['excerpt']}' → {s['hint']}" for s in signals]
    lines.append(f"\n{len(signals)} signal(s). A signal is a hint, not a rule: read the passage and decide."
                 if signals else "No signals found.")
    return "\n".join(lines)


def hint(text: str) -> str:
    """One quiet line for other skills to print after they accept a text; empty when there is nothing."""
    n = len(check(text))
    return f"✍ {n} writing signal(s): run `cp-writing --check` on it" if n else ""
