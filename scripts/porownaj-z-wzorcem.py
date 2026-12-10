#!/usr/bin/env python3
"""Porównanie wygenerowanej części regulaminu z wzorcem OpenTerms.

Użycie:
    python3 scripts/porownaj-z-wzorcem.py czesc.md
    python3 scripts/porownaj-z-wzorcem.py - < czesc.md      (tekst ze standardowego wejścia)

Wejście: sam tekst regulaminu (paragrafy „§ N. Tytuł” z numerowanymi ustępami),
bez wiadomości do użytkownika. Wzorzec: references/framework-regulamin.md obok
katalogu scripts/ (inna ścieżka: --wzorzec PLIK).

Skrypt dopasowuje paragrafy po tytule i porównuje je ze wzorcem słowo po słowie.
Nie zgłasza: wypełnionych nawiasów (także z odmianą słowa tuż obok), wybranych
wariantów rozdzielonych ukośnikiem, zmiany numeracji ustępów i punktów,
znaczników [KOMENTARZ AI: ...].
Zgłasza: każdą inną zmianę tekstu (także interpunkcji i cudzysłowów), usunięte
i dodane ustępy, nawiasy wzorca i komentarze źródłowe pozostawione w tekście.
Przy każdym zgłoszeniu podaje status ustępu z noty (🔒, ⚙️, ✂️). Zgłoszenie
oceniasz sam: zmiana jest dozwolona tylko wtedy, gdy wynika z noty statusowej,
z danych produktu w ustępie ⚙️ albo jest wpisana do odstępstw.

Kod wyjścia: 0 - brak rozbieżności, 1 - są rozbieżności, 2 - błąd wejścia.
Wymaga tylko Pythona 3.8+ (bez dodatkowych pakietów).
"""
import argparse
import difflib
import os
import re
import sys

TOKEN_RE = re.compile(
    r"\[[^\]\n]*\]"                              # nawias wzorca albo znacznik
    r"|https?://[^\s\]\)”,;]*[^\s\]\)”,;.:]"      # adres strony (bez kropki na końcu zdania)
    r"|[\w.+-]+@[\w-]+(?:\.[\w-]+)+"              # adres e-mail
    r"|\d+(?:[/.,:-]\d+)*(?:/[A-Z]+)?"            # liczby, daty, numery aktów (2022/2065, 2000/31/WE)
    r"|[^\W\d_]+(?:-[^\W\d_]+)*"                 # słowa (także z łącznikiem: e-mail)
    r"|[^\w\s]"                                  # pojedynczy znak interpunkcji
)
PAR_RE = re.compile(r"^[#*\s]*§\s*(\d+)\.?\s*(.*?)[*\s]*$")
UST_RE = re.compile(r"^\s{0,1}(\d+)\.\s+")
PKT_RE = re.compile(r"^\s*(?:[-*]\s*)?(\d+)\)\s+")
KONIEC_RE = re.compile(
    r"^\s*(#|---|```|Dalej\?|KOMENTARZE I REKOMENDACJE|ZASTRZEŻENIE|⚠|>\s*⚠|"
    r"W (następnej|kolejnej) części|(Następna|Kolejna)\b|Wybory dokonane|DANE BIZNESOWE|Masz roboczy regulamin)"
)
EMOJI = ("🔒", "⚙️", "✂️", "⚠️")
SPOJNIKI = {"i", "lub", "albo", "oraz", "ani", ",", "."}


def oczysc(linia):
    linia = linia.replace("**", "").replace("__", "").replace("`", "")
    return linia.rstrip()


def tokeny(tekst):
    return TOKEN_RE.findall(tekst)


def czy_nawias(tok):
    return tok.startswith("[") and tok.endswith("]")


def czy_znacznik_ai(tok):
    return tok.startswith("[KOMENTARZ AI") or tok.startswith("[DO UZUPEŁNIENIA")


def tytul_norm(t):
    t = re.sub(r"\[[^\]]*\]", " ", t)
    return " ".join(re.findall(r"[^\W\d_]+", t.lower()))


class Paragraf:
    def __init__(self, nr, tytul):
        self.nr = nr
        self.tytul = tytul
        self.status = ""
        self.ustepy = []  # lista [nr, [linie]]

    def dodaj(self, s):
        m = UST_RE.match(s)
        if m:
            self.ustepy.append([int(m.group(1)), [s[m.end():]]])
        elif self.ustepy:
            self.ustepy[-1][1].append(s)
        else:
            self.ustepy.append([0, [s]])  # tekst przed pierwszym ustępem (np. § 2, § 15)

    def strumien(self):
        """Tokeny treści bez numerów ustępów i punktów + numer ustępu dla każdego tokenu."""
        toks, etyk = [], []
        for nr, linie in self.ustepy:
            for linia in linie:
                m = PKT_RE.match(linia)
                tresc = linia[m.end():] if m else linia
                for t in tokeny(tresc):
                    toks.append(t)
                    etyk.append(nr)
        return toks, etyk


def wczytaj_wzorzec(sciezka):
    linie = open(sciezka, encoding="utf-8").read().splitlines()
    pars, cur = [], None
    start = next((i for i, l in enumerate(linie) if l.startswith("## § ")), None)
    if start is None:
        raise ValueError("we wzorcu nie ma paragrafów „## § N.”")
    for linia in linie[start:]:
        if linia.startswith("## § "):
            m = PAR_RE.match(linia)
            cur = Paragraf(int(m.group(1)), m.group(2))
            pars.append(cur)
            continue
        s = linia.strip()
        if not s or s.startswith(">") or s == "---":
            continue
        if s.startswith("**Status edycji"):
            cur.status = s
            continue
        cur.dodaj(oczysc(linia))
    return pars


def wczytaj_tekst(tekst):
    pars, cur, uwagi = [], None, []
    for lnr, linia in enumerate(tekst.splitlines(), 1):
        s = oczysc(linia)
        if not s.strip():
            continue
        m = PAR_RE.match(s)
        if m and not UST_RE.match(s):
            cur = Paragraf(int(m.group(1)), m.group(2))
            pars.append(cur)
            continue
        if cur is None:
            continue
        if KONIEC_RE.match(s):
            cur = None
            continue
        if s.lstrip().startswith(">"):
            uwagi.append((lnr, "komentarz w tekście dokumentu: " + s.strip()[:80]))
            continue
        # znaczniki [KOMENTARZ AI: ...] nie biorą udziału w porównaniu
        s = re.sub(r"\[KOMENTARZ AI[^\]]*\]", " ", s)
        if not s.strip():
            continue
        for nawias in re.findall(r"\[[^\]\n]*\]", s):
            if not czy_znacznik_ai(nawias):
                uwagi.append((lnr, f"nawias wzorca w tekście: {nawias} (§ {cur.nr})"))
        cur.dodaj(s)
    return pars, uwagi


def dopasuj(par, wzorzec):
    """Paragraf wzorca o najbliższym tytule, a gdy tytuł nie pasuje - najbliższy treścią."""
    tn = tytul_norm(par.tytul)
    best, bwz = 0.0, None
    for wz in wzorzec:
        r = difflib.SequenceMatcher(None, tn, tytul_norm(wz.tytul), autojunk=False).ratio()
        if r > best:
            best, bwz = r, wz
    if best >= 0.75:
        return bwz
    toks = set(par.strumien()[0])
    best, bwz = 0.0, None
    for wz in wzorzec:
        wt = set(wz.strumien()[0])
        r = len(toks & wt) / max(1, len(toks | wt))
        if r > best:
            best, bwz = r, wz
    return bwz if best >= 0.4 else None


def status_ustepow(wz):
    """Mapa nr ustępu -> 🔒 / ⚙️ / ✂️ według noty statusowej paragrafu."""
    wynik, emoji, domyslny = {}, None, None
    for seg in re.split("(" + "|".join(EMOJI) + ")", wz.status):
        if seg in EMOJI:
            emoji = seg
            continue
        if emoji is None or emoji == "⚠️":
            continue
        zakresy = re.findall(r"[Uu]st\.\s*(\d+)(?:\s*[-–]\s*(\d+))?", seg)
        if not zakresy and domyslny is None:
            domyslny = emoji
        for a, b in zakresy:
            for n in range(int(a), int(b or a) + 1):
                wynik.setdefault(n, emoji)
    if domyslny:
        for nr, _ in wz.ustepy:
            wynik.setdefault(nr, domyslny)
    return wynik


def fragment(toks):
    tekst = " ".join(toks)
    tekst = re.sub(r"\s+([,.;:)\]”])", r"\1", tekst)
    tekst = re.sub(r"([(\[„])\s+", r"\1", tekst)
    if len(tekst) > 220:
        tekst = tekst[:200] + " […]"
    return tekst


def zakresy(nry):
    """[1, 2, 3, 6] -> „1-3, 6”."""
    out, nry = [], sorted(nry)
    i = 0
    while i < len(nry):
        j = i
        while j + 1 < len(nry) and nry[j + 1] == nry[j] + 1:
            j += 1
        out.append(str(nry[i]) if i == j else f"{nry[i]}-{nry[j]}")
        i = j + 1
    return ", ".join(out)


def podobne(a, b):
    """To samo słowo w innej formie (odmiana po wypełnieniu nawiasu)."""
    a, b = a.lower(), b.lower()
    return a == b or (len(a) >= 4 and len(b) >= 4 and a[:4] == b[:4])


def scal(opcodes, wt):
    """Łączy zmiany przedzielone 1-2 wspólnymi tokenami, gdy któraś dotyczy nawiasu albo wariantu."""
    def specjalna(op):
        return any(czy_nawias(t) or t == "/" for t in wt[op[1]:op[2]])

    zmiany = [list(op) for op in opcodes if op[0] != "equal"]
    wynik = []
    for op in zmiany:
        if wynik:
            pop = wynik[-1]
            przerwa = op[1] - pop[2]
            if przerwa <= 2 and op[3] - pop[4] == przerwa and (specjalna(pop) or specjalna(op)):
                pop[0], pop[2], pop[4] = "replace", op[2], op[4]
                continue
        wynik.append(op)
    return wynik


def pasuje_z_nawiasami(tw, tg):
    """Tekst = wzorzec, w którym każdy nawias zastąpiono dowolnym tekstem (także pustym),
    a stałe słowa zostały na miejscu (najwyżej w innej formie, np. „godzin” → „godziny”)."""
    pamiec = {}

    def m(i, j):
        if (i, j) in pamiec:
            return pamiec[(i, j)]
        if i == len(tw):
            wynik = j == len(tg)
        elif czy_nawias(tw[i]):
            wynik = any(m(i + 1, k) for k in range(j, len(tg) + 1))
        else:
            wynik = j < len(tg) and podobne(tw[i], tg[j]) and m(i + 1, j + 1)
        pamiec[(i, j)] = wynik
        return wynik

    return m(0, 0)


def dozwolona(tw, tg):
    """Zmiana wynikająca z wypełnienia nawiasu albo wyboru wariantu."""
    nawiasy = [t for t in tw if czy_nawias(t)]
    wariant = "/" in tw
    stale = [t for t in tw if not czy_nawias(t) and t != "/"]
    if not nawiasy and not wariant:
        return False
    if nawiasy and not wariant:
        return pasuje_z_nawiasami(tw, tg)
    if len(stale) > (60 if not tg else 25):
        return False
    if nawiasy:
        return True  # wariant z nawiasem: treść wypełnienia nie jest znana
    nowe = [t for t in tg if t not in tw and t.lower() not in SPOJNIKI and not czy_znacznik_ai(t)]
    return not nowe


def porownaj(par, wz):
    wt, we = wz.strumien()
    gt, ge = par.strumien()
    statusy = status_ustepow(wz)
    ust_wz = {}
    for i, e in enumerate(we):
        ust_wz.setdefault(e, []).append(i)

    def etykieta(i1, i2):
        nry = sorted(set(we[i1:i2])) if i2 > i1 else [we[min(i1, len(we) - 1)]]
        znaki = sorted({statusy[n] for n in nry if n in statusy}, key=EMOJI.index)
        txt = "ust. " + zakresy(nry) if nry != [0] else "wstęp"
        return txt + (" " + "".join(znaki) if znaki else "")

    zgloszenia, usuniete = [], []
    ops = scal(difflib.SequenceMatcher(None, wt, gt, autojunk=False).get_opcodes(), wt)
    for op, i1, i2, j1, j2 in ops:
        tw, tg = wt[i1:i2], gt[j1:j2]
        calkowite = [n for n, idx in ust_wz.items() if idx[0] >= i1 and idx[-1] < i2]
        if calkowite:
            usuniete.extend(calkowite)
            tw = [wt[i] for i in range(i1, i2) if we[i] not in calkowite]
            if not tw and not tg:
                continue
        if tw and dozwolona(tw, tg):
            continue
        if not tw:
            if all(czy_znacznik_ai(t) for t in tg):
                continue
            if (i1 > 0 and czy_nawias(wt[i1 - 1])) or (i1 < len(wt) and czy_nawias(wt[i1])):
                continue  # dłuższe wypełnienie nawiasu
            nowe_ust = sorted(n for n in set(ge[j1:j2]) if all(j1 <= j < j2 for j, e in enumerate(ge) if e == n))
            if nowe_ust:
                zgloszenia.append(f"ustęp spoza wzorca (w tekście ust. {zakresy(nowe_ust)}): „{fragment(tg)}”")
            else:
                zgloszenia.append(f"{etykieta(i1, i1)}: dodano „{fragment(tg)}” po „{fragment(wt[max(0, i1 - 6):i1])}”")
            continue
        if not tg:
            zgloszenia.append(f"{etykieta(i1, i2)}: usunięto „{fragment(tw)}”")
            continue
        zgloszenia.append(f"{etykieta(i1, i2)}: wzorzec „{fragment(tw)}” → tekst „{fragment(tg)}”")

    if usuniete:
        po_statusie = {}
        for n in usuniete:
            po_statusie.setdefault(statusy.get(n, ""), []).append(n)
        opis = "; ".join(f"{zakresy(v)} {k}".rstrip() for k, v in sorted(po_statusie.items(), key=lambda kv: min(kv[1])))
        zgloszenia.insert(0, f"usunięte ustępy wzorca: {opis}")
    return zgloszenia


def main():
    ap = argparse.ArgumentParser(description="Porównanie części regulaminu z wzorcem OpenTerms.")
    ap.add_argument("plik", help="plik z tekstem części albo „-” dla standardowego wejścia")
    domyslny = os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir, "references", "framework-regulamin.md")
    ap.add_argument("--wzorzec", default=os.path.normpath(domyslny))
    arg = ap.parse_args()

    try:
        wzorzec = wczytaj_wzorzec(arg.wzorzec)
        if arg.plik == "-":
            tekst = sys.stdin.buffer.read().decode("utf-8")
        else:
            tekst = open(arg.plik, encoding="utf-8").read()
    except (OSError, ValueError, UnicodeDecodeError) as e:
        print(f"Błąd: {e}", file=sys.stderr)
        return 2

    pars, uwagi = wczytaj_tekst(tekst)
    if not pars:
        print("Błąd: w tekście nie ma paragrafów „§ N. Tytuł”.", file=sys.stderr)
        return 2

    razem, dopasowane = 0, []
    for par in pars:
        wz = dopasuj(par, wzorzec)
        if wz is None:
            print(f"\n§ {par.nr}. {par.tytul}: brak odpowiednika we wzorcu - paragraf spoza frameworka")
            razem += 1
            continue
        dopasowane.append(wz.nr)
        zgl = porownaj(par, wz)
        naglowek = f"§ {par.nr}. {par.tytul}"
        if wz.nr != par.nr:
            naglowek += f" (we wzorcu § {wz.nr})"
        if zgl:
            print(f"\n{naglowek}")
            for z in zgl:
                print(f"  - {z}")
            razem += len(zgl)
        else:
            print(f"\n{naglowek}: zgodny ze wzorcem")

    if dopasowane:
        for wz in wzorzec:
            if min(dopasowane) < wz.nr < max(dopasowane) and wz.nr not in dopasowane:
                print(f"\nBrak § {wz.nr}. {wz.tytul} wzorca między porównanymi paragrafami.")
                razem += 1

    if uwagi:
        print("\nPozostałości do usunięcia:")
        for lnr, u in uwagi:
            print(f"  - linia {lnr}: {u}")
        razem += len(uwagi)

    print(f"\nRozbieżności do sprawdzenia: {razem}." if razem else "\nBrak rozbieżności z wzorcem.")
    return 1 if razem else 0


if __name__ == "__main__":
    sys.exit(main())
