#!/usr/bin/env python3
"""EW so'z darslarini docs/EW-TZ.md qoidalari bo'yicha tekshiradi. Hech narsani o'zgartirmaydi.

    python scripts/ew.py words ew2 1          unit so'zlari (rejadagi tartibda)
    python scripts/ew.py draft ew2 1 matn.txt qo'shishdan oldin: "@@ so'z" bilan boshlanadigan bloklar
    python scripts/ew.py check ew1 1-7        loyihaga qo'shilgan darslar va transkripsiya

Xato topilsa, chiqish kodi 1.
"""
import difflib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
POS = {"noun", "verb", "adjective", "adverb", "pronoun", "preposition", "conjunction", "phrase"}
UK_CHARS = set("ɑːɒɔæeɜəɪiʊuʌaɡbdfhjklmnprstvwzθðʃʒŋˈˌ() ")
US_CHARS = UK_CHARS - {"ɒ"} | {"o", "c"}
VOWEL = re.compile(r"(?:eɪ|aɪ|ɔɪ|əʊ|oʊ|aʊ|ɪə|eə|ʊə|[ɑɒɔæeɜəɪiʊuʌ]ː?)")
SYLLABIC = re.compile(r"[pbtdkɡfvθðszʃʒ][ln](?![ɑɒɔæeɜəɪiʊuʌaoː])")
FORMULAS = re.compile(r"\s{2,}/\s{2,}")
PARTS = re.compile(r"\s\+\s(?![^\[\]]*\])")


def read(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        return f.read()


def plan_words(book, unit):
    """Unit so'zlari rejadan, birinchi uchragan tartibda."""
    title = f"4000 Essential English Words {book[2:]}"
    out = []
    for day in json.loads(read("public/plan.json"))["days"]:
        for task in day["tasks"]:
            if task.get("b") == title and re.match(rf"Unit {unit}(?!\d)", task.get("t", "")):
                out += [w for w in task.get("w") or [] if w not in out]
    return out


def constant(html, name):
    found = re.search(r"const " + name + r"=(\{.*?\});", html)
    if not found:
        sys.exit(f"index.html ichida const {name} topilmadi")
    return json.loads(found.group(1))


def workbook():
    return json.loads(read("data/seed.json"))["workbook"]


def formula_slots(line):
    """Formula qatoridan: (qavs ichidagi variantlar, qavsdan tashqaridagi bo'laklar)."""
    inside, outside = [], []
    for formula in FORMULAS.split(line[2:]):
        for part in PARTS.split(formula):
            for inner in re.findall(r"\[(.+?)\]", part):
                inside += re.split(r" / | \+ ", inner)
            outside.append(re.sub(r"\[.+?\]", "", part))
    return inside, outside


def check_body(body, uzbek, english):
    """Dars matni: (xatolar, lug'atda ham, oldingi darslarda ham yo'q formula so'zlari). uzbek: lug'atdagi atamalar, english: avval ishlatilgan inglizcha variantlar."""
    errors, warnings = [], []
    lines = body.split("\n")
    if not body.startswith("## Ma'nosi"):
        errors.append("matn \"## Ma'nosi\" bilan boshlanmaydi")
    for start, name, least in (("## ", "bo'lim", 4), ("= ", "formula", 2), ("? ", "savol", 2)):
        count = sum(line.startswith(start) for line in lines)
        if count < least:
            errors.append(f"{name} kam: {count} (kamida {least})")
    if "## Ko'p uchraydigan xatolar" not in body or "| ❌ Xato |" not in body:
        errors.append("xatolar bo'limi yoki ❌ jadvali yo'q")
    if re.search("[Ѐ-ӿ]", body):
        errors.append("kirill harf bor: " + next(line for line in lines if re.search("[Ѐ-ӿ]", line)))
    table = []
    for line in lines + [""]:
        if line.startswith("|"):
            table.append(line)
            continue
        if table:
            widths = {len(row.strip().strip("|").split("|")) for row in table}
            if len(widths) != 1 or len(table) < 3 or not re.match(r"^\|[-| ]+\|$", table[1]):
                errors.append("jadval buzilgan: " + table[0])
            table = []
    for line in lines:
        if line.count("**") % 2:
            errors.append("** juft emas: " + line)
        if re.match(r"^[AB]: ", line) and " | " not in line:
            errors.append("suhbatda tarjima yo'q: " + line)
        if line.startswith("? ") and " = " not in line:
            errors.append("savolda javob yo'q: " + line)
        if line.startswith("= "):
            if line.count("[") != line.count("]") or line.count("(") != line.count(")"):
                errors.append("formulada qavs juft emas: " + line)
            inside, outside = formula_slots(line)
            for word in inside:
                if word not in uzbek and word not in english:
                    warnings.append(word)
            for piece in outside:
                optional = re.fullmatch(r"\(([^()]+)\)", piece)
                if optional and all(w in uzbek for w in optional.group(1).split(" / ")):
                    continue
                for term in uzbek - {"film", "test", "material", "joy"}:
                    if re.search(r"(?<![\w'])" + re.escape(term) + r"(?![\w'])", piece):
                        errors.append(f"atama [ ] ichida emas: \"{term}\" — {line}")
    return errors, warnings


def check_ipa(word, ipa):
    entry = ipa.get(word.lower())
    if not entry:
        return ["transkripsiya yo'q"]
    errors = []
    for variant in entry:
        uk, us = variant[1], variant[2]
        for name, text, allowed in (("Britaniya", uk, UK_CHARS), ("Amerika", us, US_CHARS)):
            if not text or set(text) - allowed:
                errors.append(f"{name} transkripsiyasida begona belgi yoki bo'sh: {text!r} {set(text) - allowed or ''}")
            elif len(VOWEL.findall(text)) + len(SYLLABIC.findall(text)) >= 2 and "ˈ" not in text:
                errors.append(f"{name} transkripsiyasida urg'u yo'q: {text}")
        if "(r)" in uk and "r" not in us:
            errors.append(f"Amerika variantida r yo'q: {us}")
    return errors


def dictionaries():
    html = read("static/index.html")
    terms, words = constant(html, "TERMS"), constant(html, "WORDS")
    uzbek = {key.replace("@s", "") for key in terms} | set(words)
    return html, uzbek


def known_english(rows, uzbek, skip=()):
    """Tayyor darslarda ishlatilgan inglizcha variantlar (tekshirilayotganlaridan tashqari)."""
    found = {"ing"}  # "[fe'l + ing]" dagi qo'shimcha
    for row in rows:
        if row["id"] not in skip and row["body"].startswith("## "):
            for line in row["body"].split("\n"):
                if line.startswith("= "):
                    found.update(w for w in formula_slots(line)[0] if w not in uzbek)
    return found


def report(results):
    errors = sum(len(e) for e, _ in results.values())
    new_words = sorted({word for _, soft in results.values() for word in soft})
    for name, (bad, _) in results.items():
        for text in bad:
            print(f"  XATO  {name}: {text}")
    if new_words:
        print("  Diqqat, formulada yangi so'zlar. O'zbekchasi bo'lsa index.html dagi TERMS yoki WORDS ga qo'shing: " + ", ".join(new_words))
    print(f"Natija: {errors} ta xato.")
    return 1 if errors else 0


def draft(book, unit, path):
    _, uzbek = dictionaries()
    with open(path, encoding="utf-8") as f:
        blocks = re.split(r"^@@ ", f.read(), flags=re.M)[1:]
    texts = {}
    results = {}
    for block in blocks:
        word, _, body = block.partition("\n")
        word = word.strip()
        if word in texts:
            results[f"{word} (takror)"] = (["so'z ikki marta yozilgan"], [])
        texts[word] = body.strip()
    want = plan_words(book, unit)
    if not want:
        sys.exit(f"Rejada {book} Unit {unit} topilmadi")
    if list(texts) != want:
        results["ro'yxat"] = ([f"so'zlar yoki tartib rejaga mos emas. Yetishmaydi: {[w for w in want if w not in texts]}, "
                               f"ortiqcha: {[w for w in texts if w not in want]}, rejadagi tartib: {want}"], [])
    ids = {f"{book}-{unit}-{i}" for i in range(1, len(want) + 1)}
    english = known_english(workbook(), uzbek, ids)
    for word, body in texts.items():
        results[word] = check_body(body, uzbek, english)
    print(f"{book} Unit {unit}: matnda {len(texts)} so'z, rejada {len(want)}")
    return report(results)


def check(book, units):
    html, uzbek = dictionaries()
    ipa = constant(html, "IPA")
    rows = workbook()
    results = {}
    public = read("public/index.html")
    for name in ("TERMS", "WORDS", "IPA"):
        if constant(public, name) != constant(html, name):
            results[name] = ([f"public va static index.html da {name} har xil"], [])
    changed = sum(1 for line in difflib.unified_diff(public.splitlines(), html.splitlines(), lineterm="")
                  if line.startswith("+") and not line.startswith("+++"))
    if changed > 4:
        results["index.html"] = ([f"public va static orasida {changed} qator farq (4 bo'lishi kerak)"], [])
    ids = {r["id"] for r in rows if r["book"] == book and int(r["unit"]) in units}
    english = known_english(rows, uzbek, ids)
    full = short = 0
    for unit in units:
        want = plan_words(book, unit)
        have = {r["id"]: r for r in rows if r["book"] == book and int(r["unit"]) == unit and r["kind"] == "word"}
        if not want:
            results[f"Unit {unit}"] = (["rejada bunday unit yo'q"], [])
            continue
        if len(have) != len(want):
            results[f"Unit {unit}"] = ([f"seed.json da {len(have)} so'z, rejada {len(want)}"], [])
        for i, word in enumerate(want, 1):
            row = have.get(f"{book}-{unit}-{i}")
            errors, warnings = check_ipa(word, ipa), []
            if not row:
                errors.append(f"seed.json da {book}-{unit}-{i} yozuvi yo'q")
            else:
                if row["title"] != word:
                    errors.append(f"id {row['id']} da \"{row['title']}\" turibdi, rejada \"{word}\"")
                bad_pos = [p for p in row["pos"].split(", ") if p not in POS]
                if bad_pos:
                    errors.append(f"noto'g'ri so'z turkumi: {row['pos']!r}")
                if not row["uz"].strip():
                    errors.append("tarjima bo'sh")
                if row["body"].startswith("## "):
                    full += 1
                    if not str(row["updated"]).startswith("seed:"):
                        errors.append(f"updated \"seed:N\" ko'rinishida emas: {row['updated']}")
                    more, warnings = check_body(row["body"], uzbek, english)
                    errors += more
                else:
                    short += 1
            results[f"{unit}/{word}"] = (errors, warnings)
    print(f"{book} Unit {', '.join(map(str, units))}: batafsil {full} so'z, qisqa {short} so'z")
    return report(results)


def unit_list(text):
    out = []
    for part in text.split(","):
        a, _, b = part.partition("-")
        out += range(int(a), int(b or a) + 1)
    return out


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    usage = __doc__.strip()
    if len(argv) < 3 or argv[0] not in ("words", "draft", "check") or not re.fullmatch(r"ew[1-6]", argv[1]) \
            or not re.fullmatch(r"\d+(-\d+)?(,\d+(-\d+)?)*", argv[2]) or (argv[0] == "draft" and len(argv) != 4):
        print(usage)
        return 2
    command, book, units = argv[0], argv[1], unit_list(argv[2])
    if command == "words":
        for unit in units:
            words = plan_words(book, unit)
            print(f"{book} Unit {unit} ({len(words)}): {', '.join(words) or 'topilmadi'}")
        return 0
    if command == "draft":
        if len(units) != 1:
            print("draft bitta unit uchun ishlaydi")
            return 2
        return draft(book, units[0], argv[3])
    return check(book, units)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
