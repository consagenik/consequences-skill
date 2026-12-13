#!/usr/bin/env python3
"""Turn a finished check into the lines the «Наслідки рішень» page imports and shares.

Usage: python3 payload.py REPORT.json [--lang uk|en|ru|fr|de] [--key KEY] [--txt OUT.txt] [--share-txt SHARE.txt]

REPORT.json is the report Claude wrote: decision, contours {math, eco, soc}, critic, and the summary
fields title, topics, overall, headline, recommendation, theses [{n, s, why, fix}] (17 of them).
The rules and limits come from references/format.json, which build.mjs reads out of the page itself.

Prints, one per line:
  KEY <16 chars>          the share key of this decision; it is also written back into REPORT.json as "k",
                          so running again on the same file (or passing --key) keeps the same form entry
  NASLIDKYZ <base64url>   the compact line for «Вставити звіт»
  NASLIDKY1 {json}        the plain line, for the copy path when the link is too long
  LINK <url> | LINK none  the prefilled share form, or none when it would pass the length limit
  FORM <url>              the form with only the key filled, for the copy path: the reader pastes NASLIDKY1 into it
--txt writes the NASLIDKYZ line to OUT.txt. --share-txt writes the NASLIDKY1 line to SHARE.txt, only when the
report is too long for the link (LINK none), for the reader to copy into the form.
Exits with 2 and a list of problems when the report cannot be imported.
"""
import base64, json, re, secrets, string, sys, zlib
from pathlib import Path
from urllib.parse import quote

F = json.loads((Path(__file__).resolve().parent.parent / "references" / "format.json").read_text("utf-8"))
CAP = F["caps"]
KEY_RE = re.compile("^[a-z0-9]{%d}$" % F["key_length"])
LANGS = ("uk", "en", "ru", "fr", "de")


def text(v, n=None):
    """the page's str(): strings cut to n (600 by default), None to "", anything else as a string"""
    n = n or CAP["text"]
    return v[:n] if isinstance(v, str) else ("" if v is None else str(v)[:n])


def clean_title(v):
    return re.sub(r"\s+", " ", v).strip()[: CAP["title"]] if isinstance(v, str) else ""


def clean_topics(v):
    out = []
    for k in (v if isinstance(v, list) else [])[:12]:
        if k in F["topics"] and k not in out and len(out) < CAP["topics"]:
            out.append(k)
    return out


def clean_contour(c):
    lim = {"risks": 3, "conditions": 3, "missing": 2}
    o = {"verdict": c.get("verdict") if c.get("verdict") in F["verdicts"] else F["default_verdict"]}
    for k in ("summary", "y1", "y10", "y50"):
        o[k] = text(c.get(k))
    for k, n in lim.items():
        o[k] = [text(x) for x in (c.get(k) if isinstance(c.get(k), list) else [])[:n] if isinstance(x, str) and x.strip()]
    return o


def clean_critic(c):
    if not isinstance(c, dict):
        return None
    alts = [a for a in (c.get("alternatives") if isinstance(c.get("alternatives"), list) else []) if isinstance(a, dict)]
    qs = [q for q in (c.get("questions") if isinstance(c.get("questions"), list) else []) if isinstance(q, str)]
    return {"summary": text(c.get("summary")),
            "alternatives": [{k: text(a.get(k)) for k in ("title", "how", "tradeoff")} for a in alts[: CAP["alternatives"]]],
            "questions": [text(q) for q in qs[: CAP["questions"]]]}


def theses_of(src, problems):
    """[{n,s,why,fix}] as the summary step returns them, or 17 rows [s, why, fix]; every status must be known"""
    rows = {}
    for i, t in enumerate(src if isinstance(src, list) else []):
        if isinstance(t, dict) and isinstance(t.get("n"), int) and 1 <= t["n"] <= F["theses_count"]:
            rows[t["n"]] = [t.get("s"), text(t.get("why") or t.get("note"), CAP["thesis_text"]), text(t.get("fix"), CAP["thesis_text"])]
        elif isinstance(t, list) and len(t) >= 1:
            rows[i + 1] = [t[0], text(t[1] if len(t) > 1 else "", CAP["thesis_text"]), text(t[2] if len(t) > 2 else "", CAP["thesis_text"])]
    missing = [n for n in range(1, F["theses_count"] + 1) if n not in rows]
    if missing or len(src if isinstance(src, list) else []) != F["theses_count"]:
        problems.append("theses: need exactly %d, one per thesis; missing %s" % (F["theses_count"], missing or "none, but the count is off"))
    bad = [n for n, r in sorted(rows.items()) if r[0] not in F["statuses"]]
    if bad:
        problems.append("theses %s: status must be one of %s" % (bad, ", ".join(F["statuses"])))
    return [rows[n] for n in range(1, F["theses_count"] + 1)] if not missing else []


def build_r(rep):
    """the shared report "r": the page's payloadR() over what its sharedDoc() accepts"""
    problems = []
    if not isinstance(rep.get("decision"), str) or not rep["decision"].strip():
        problems.append("decision: the decision text is missing")
    if not isinstance(rep.get("headline"), str) or not rep["headline"].strip():
        problems.append("headline: one sentence is required")
    theses = theses_of(rep.get("theses"), problems)
    if problems:
        return None, problems
    cs = rep.get("contours") if isinstance(rep.get("contours"), dict) else {}
    r = {"decision": text(rep["decision"], CAP["decision"]),
         "overall": rep.get("overall") if rep.get("overall") in F["verdicts"] else F["default_verdict"],
         "headline": text(rep["headline"]),
         "recommendation": text(rep.get("recommendation"), CAP["recommendation"]),
         "theses": theses,
         "contours": {k: clean_contour(cs[k]) for k in F["contours"] if isinstance(cs.get(k), dict)},
         "critic": clean_critic(rep.get("critic"))}
    title, topics = clean_title(rep.get("title")), clean_topics(rep.get("topics"))
    if title:
        r["title"] = title
    if topics:
        r["topics"] = topics
    return r, []


def js(o):
    """JSON.stringify: no spaces, non-ASCII kept as is"""
    return json.dumps(o, ensure_ascii=False, separators=(",", ":"))


def packed(k, lang, r):
    z = zlib.compressobj(9, zlib.DEFLATED, -15)
    raw = z.compress(js({"k": k, "lang": lang, "r": r}).encode("utf-8")) + z.flush()
    return F["line_packed"] + base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


def plain(k, lang, r):
    """the page's sharePayload(): a decision too long for the form is cut, marked with cut: true"""
    x = dict(r)
    line = lambda: F["line_plain"] + js({"k": k, "lang": lang, "r": x})
    s = line()
    while len(s) > F["copy_max"] and len(x["decision"]) > 1:
        x["decision"] = x["decision"][: max(0, len(x["decision"]) - (len(s) - F["copy_max"]) - 1)] + "…"
        x["cut"] = True
        s = line()
    return s


def link(k, z):
    """the prefilled form: the key and the packed report only; the consent question is never filled"""
    url = F["form"] + k + F["form_payload_field"] + quote(z, safe="-_.!~*'()")
    return url if len(url) <= F["link_max"] else None


def new_key():
    a = string.ascii_lowercase + string.digits
    return "".join(secrets.choice(a) for _ in range(F["key_length"]))


def main(argv):
    args, opt = [], {}
    it = iter(argv)
    for a in it:
        if a in ("--lang", "--key", "--txt", "--share-txt"):
            opt[a[2:]] = next(it, "")
        else:
            args.append(a)
    if len(args) != 1:
        print(__doc__.strip().splitlines()[2], file=sys.stderr)
        return 2
    path = Path(args[0])
    rep = json.loads(path.read_text("utf-8"))
    r, problems = build_r(rep)
    if problems:
        print("The report cannot be imported yet:\n- " + "\n- ".join(problems), file=sys.stderr)
        return 2
    k = opt.get("key") or rep.get("k") or ""
    if not KEY_RE.match(k):
        k = new_key()
    if rep.get("k") != k:
        rep["k"] = k
        path.write_text(json.dumps(rep, ensure_ascii=False, indent=1), "utf-8")
    lang = opt.get("lang") if opt.get("lang") in LANGS else (rep.get("lang") if rep.get("lang") in LANGS else "uk")
    z = packed(k, lang, r)
    if opt.get("txt"):
        Path(opt["txt"]).write_text(z + "\n", "utf-8")
    url, one = link(k, z), plain(k, lang, r)
    if opt.get("share-txt") and not url:
        Path(opt["share-txt"]).write_text(one + "\n", "utf-8")
    print("KEY " + k)
    print(z)
    print(one)
    print("LINK " + (url or "none"))
    print("FORM " + F["form"] + k)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
