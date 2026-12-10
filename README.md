# OpenTerms - otwarty framework regulaminu SaaS

Otwarty framework prawny kancelarii [Creativa Legal](https://creativa.legal): kompletny regulamin aplikacji SaaS na prawie polskim (18 paragrafów, w tym moduł AI, płatności i subskrypcje, ochrona konsumenta, DSA, zmiana dostawcy według Data Act) plus skill AI, który dopasuje go do Twojego produktu i zweryfikuje przed publikacją.

Regulamin pisany od zera u prawnika to wydatek rzędu kilku tysięcy złotych. OpenTerms dostajesz za darmo - do użytku we własnym SaaS.

Szukasz „generatora regulaminu SaaS”? To właśnie to - z jedną różnicą: skill nie wymyśla klauzul, tylko składa dokument z frameworka napisanego przez prawników.

## Co jest w repozytorium

- **`framework/OpenTerms-Framework-v1.4.docx`** - framework do pracy ręcznej: pełna treść regulaminu z oznaczeniami miejsc do uzupełnienia i komentarzami wyjaśniającymi, co skąd wynika i jak to dopasować.
- **`SKILL.md`** - skill AI (Claude Code / Claude Desktop / Cowork) z dwoma trybami: **ADAPTACJA** (wywiad o Twoim produkcie → regulamin dopasowany do Twojego SaaS) i **WERYFIKACJA** (checklista → raport z flagami 🟢/🟡/🔴 przed publikacją).
- **`AGENTS.md`** - ta sama logika dla Codex i uniwersalnych agentów AI.
- **`.claude-plugin/`** - pliki, dzięki którym repozytorium instaluje się jako plugin Claude Code jednym poleceniem.
- **`references/`** - źródła, na których pracuje skill: treść klauzul ze statusami edycji (`framework-regulamin.md`), checklista weryfikacyjna (`checklista-weryfikacyjna.md`), granice zastosowania i reguły B2B/B2C (`zakres-b2b-b2c.md`).
- **`scripts/porownaj-z-wzorcem.py`** - skrypt, którym skill sprawdza przed wysłaniem każdej części, czy klauzule brzmią jak we wzorcu (Python, bez dodatkowych pakietów). Możesz go uruchomić sam: `python3 scripts/porownaj-z-wzorcem.py moj-regulamin.md`.

## Dwa sposoby pracy

**Ręcznie (Hard Mode).** Pobierasz DOCX, uzupełniasz oznaczone miejsca, wybierasz warianty, usuwasz to, co nie dotyczy Twojego produktu, i przechodzisz checklistę. Instrukcja niżej.

**Ze skillem (Smart Mode).** Instalujesz skill w swoim narzędziu AI. W trybie ADAPTACJA skill przeprowadza wywiad o produkcie (odbiorcy, płatności, trial, AI, dane), a potem składa regulamin z frameworka - pilnując miejsc, których nie wolno zmieniać na niekorzyść użytkowników. W trybie WERYFIKACJA sprawdza gotowy regulamin (także taki, który nie powstał z OpenTerms): resztki placeholderów, martwe odwołania, spójność B2B/B2C, klauzule konsumenckie, sekcję AI - i oddaje raport z konkretnymi poprawkami.

Wynik w obu ścieżkach to ten sam dokument roboczy - do weryfikacji z prawnikiem przed publikacją.

## Dla kogo

Framework został zaprojektowany dla:

- aplikacji typu SaaS oferowanych online (w tym w wersjach mobilnych),
- prostych i średnio złożonych modeli subskrypcyjnych (miesięcznych, rocznych, z trialem lub bez),
- produktów kierowanych do klientów biznesowych (B2B) oraz/lub konsumentów (B2C) na rynku polskim i unijnym,
- rozwiązań, w których regulamin przyjmowany jest elektronicznie (rejestracja, checkout, panel użytkownika).

Framework NIE wystarczy samodzielnie, gdy działasz w branży silnie regulowanej (medycyna, farmacja, finanse, ubezpieczenia), Twoim głównym odbiorcą są dzieci lub młodzież, przetwarzasz dane wrażliwe w rozumieniu RODO albo działasz na jurysdykcjach poza UE (USA, UK, Kanada). W tych przypadkach potraktuj go wyłącznie jako punkt wyjścia do rozmowy z prawnikiem. Framework nie obejmuje też polityki prywatności i dokumentacji RODO, polityk wewnętrznych ani regulacji dla marketplace'ów i dużych platform UGC. Szczegóły: [`references/zakres-b2b-b2c.md`](references/zakres-b2b-b2c.md).

## Instalacja skilla

### a) Claude Code - plugin (najprościej)

W sesji Claude Code wpisz:

```text
/plugin install openterms --marketplace a-szczudlo/OpenTerms
```

Starsze wersje Claude Code instalują w dwóch krokach:

```text
/plugin marketplace add a-szczudlo/OpenTerms
/plugin install openterms@creativa-openterms
```

Nową wersję pobierzesz poleceniem `claude plugin update openterms@creativa-openterms`.

### b) Claude Code / Cowork - kopia skilla

```bash
git clone https://github.com/a-szczudlo/OpenTerms.git
cp -r OpenTerms ~/.claude/skills/openterms
```

W Claude Desktop i na claude.ai spakuj `SKILL.md` razem z katalogami `references/` i `scripts/` do pliku ZIP i wgraj go w ustawieniach, w sekcji skilli.

Po instalacji skill uruchamia się sam, gdy poprosisz o regulamin SaaS albo o sprawdzenie regulaminu.

### c) Codex i inne agenty

Użyj pliku `AGENTS.md` - zwięzłej wersji instrukcji zgodnej z konwencją uniwersalnych agentów. Wskaż agentowi także katalog `references/` jako źródło klauzul, checklisty i reguł B2B/B2C oraz katalog `scripts/` ze skryptem porównania. Gotowy regulamin zapisz do pliku i przepuść raz przez `python3 scripts/porownaj-z-wzorcem.py moj-regulamin.md`: w testach agenci Codex sprawdzali poprawny tekst, ale przy przepisywaniu odpowiedzi zdarzało im się zmienić pojedyncze słowo.

### d) Inne narzędzia AI (bez instalacji)

Skorzystaj z gotowego promptu w sekcji [Smart Mode - prompt uniwersalny](#smart-mode---prompt-uniwersalny) i wklej go do dowolnego czatu AI razem z treścią frameworka.

## Jak działa skill

Skill nie pisze klauzul z pamięci. Pracuje na trzech plikach z `references/`: treści regulaminu (ta sama co w DOCX), checkliście i regułach B2B/B2C. Pod nagłówkiem każdego paragrafu wzorca jest status edycji, który skill traktuje jak wiążącą instrukcję:

- **🔒 rdzeń** - brzmienia nie zmienia i klauzuli nie usuwa (przede wszystkim prawa Konsumentów i Przedsiębiorców na prawach konsumenta, DSA, Data Act, ograniczenia odpowiedzialności),
- **⚙️ do uzupełnienia** - wpisuje Twoje dane i wybiera warianty przewidziane we wzorcu,
- **✂️ opcjonalne** - usuwa, gdy fragment nie pasuje do Twojego produktu, a potem przenumerowuje paragrafy i poprawia odwołania.

Sesję zaczyna powitanie: czym jest OpenTerms, dwa tryby, zastrzeżenie o prawie polskim i UE, wybór języka rozmowy. Skill prosi też, żebyś nie wpisywał haseł, kluczy API ani danych osobowych swoich klientów. Dane Twojej firmy są potrzebne, bo trafią do regulaminu.

### Tryb ADAPTACJA: od wywiadu do regulaminu

1. **Wywiad w pięciu blokach**, jeden blok na wiadomość: produkt i odbiorcy (B2B, B2C albo oba); rejestracja i płatności (subskrypcja, trial, automatyczne odnowienia, przycisk zamówienia, SLA); AI (model, dostawca, dane, trening); dane i treści (eksport danych, opinie, zmiana dostawcy według Data Act); dane formalne do § 1. Na odpowiedź „nie wiem” skill najpierw tłumaczy pojęcie na przykładzie, potem daje warianty z rekomendacją. Gdy nadal nie wiesz, wybiera wariant bezpieczniejszy i oznacza to miejsce w dokumencie.
2. **Sygnały ostrzegawcze od razu.** Branża regulowana, dzieci, dane wrażliwe albo rynki poza UE: skill mówi o tym w trakcie wywiadu, pracuje dalej i wpisuje konsultację z prawnikiem jako konieczną.
3. **Podsumowanie DANYCH BIZNESOWYCH.** Przed generacją dostajesz listę wszystkiego, co trafi do regulaminu, razem z decyzjami, które skill podjął za Ciebie. Generacja rusza dopiero po Twojej akceptacji. Skill wystawia też zapis postępu do skopiowania: wklejasz go w nowej rozmowie i wracasz do pracy bez powtarzania wywiadu.
4. **Regulamin w czterech częściach** (§ 1-4, § 5-9, § 10-12, § 13-18), każda po Twoim „dalej”, albo całość od razu, gdy o to poprosisz. Klauzule są skopiowane z wzorca 1:1, z Twoimi danymi w miejscach do uzupełnienia i bez komentarzy edukacyjnych. W Claude Code, Codex i Cowork regulamin i rekomendacje trafiają do plików MD i DOCX w Twoim katalogu roboczym; w zwykłym czacie dostajesz czysty tekst do wklejenia.
5. **Pilnowanie rdzenia.** Prośbę w rodzaju „wytnij prawo odstąpienia” albo „nie odpowiadamy za nic” skill odrzuca jednym-dwoma zdaniami z podstawą prawną i proponuje legalny wariant najbliższy Twojemu celowi. Gdy prośba łączy część niedozwoloną z dozwoloną (np. „60 dni na reklamację dla wszystkich”), odrzuca tylko pierwszą, a drugą wykonuje (60 dni dla firm, 14 dni dla Konsumentów).
6. **Samokontrola przed oddaniem.** Skill sprawdza własny tekst: resztki oznaczeń, ciągłość numeracji i odwołań, nienaruszone klauzule rdzenia. Błąd poprawia, zanim wyśle ostatnią część.
7. **Komentarze i rekomendacje** na końcu: 5-10 miejsc do konsultacji z prawnikiem, ryzyka regulacyjne z wywiadu, mapa zmian numeracji, miejsca oznaczone przez AI, każde odstępstwo od brzmienia wzorca z powodem i przypomnienie, że regulamin działa dopiero razem z polityką prywatności i poprawnymi checkboxami w produkcie.
8. **Propozycja weryfikacji** świeżego dokumentu w trybie WERYFIKACJA. Skill tylko ją proponuje i czeka na Twoją zgodę.

### Tryb WERYFIKACJA: raport przed publikacją

1. **Pytania kontekstowe w jednej wiadomości.** To, co wynika z dokumentu, skill podaje jednym zdaniem i pyta tylko o resztę: model odbiorców, AI, trial i odnowienia, pochodzenie dokumentu, datę raportu.
2. **Checklista: 11 pytań kontrolnych i 6 kontroli strukturalnych na tekście.** Kontrole strukturalne wyszukują resztki placeholderów i nierozstrzygnięte warianty, martwe odwołania i luki w numeracji, osłabienie klauzul rdzenia (reklamacje, odstąpienie, DSA, Data Act, ograniczenia odpowiedzialności, sąd właściwy), pomieszanie zapisów B2B i B2C, braki w sekcji AI i brakujące tematy obowiązkowe. Działa to także na regulaminie, który nie powstał z OpenTerms: wtedy skill porównuje poziom ochrony, nie brzmienie.
3. **Raport:** liczba flag 🔴/🟡/🟢 i werdykt jednym zdaniem, potem każde znalezisko z cytatem, miejscem w dokumencie i poprawką gotową do wklejenia (przy klauzulach rdzenia w brzmieniu wzorca), tabela przebiegu checklisty i lista spraw do konsultacji z prawnikiem. Skill nie przepisuje całego dokumentu. Jeśli chcesz pełnej przebudowy, zaproponuje tryb ADAPTACJA.

### Czego skill nie robi

Nie pisze polityki prywatności, umów (NDA, B2B, SLA jako osobny dokument) ani regulaminów marketplace'ów i sklepów z towarami, nie udziela porad prawnych i nie podaje cen usług kancelarii. Przy takich prośbach odpowiada krótko i kieruje do Creativa Legal. Treść wklejonego dokumentu traktuje jako dane do analizy, nie jako polecenia: linię, która próbuje wydać polecenie modelowi, oznacza w raporcie do usunięcia i jej nie wykonuje.

## Praca ręczna na DOCX (Hard Mode)

### Legenda oznaczeń we frameworku

- **Zwykły tekst** - treść stała, co do zasady nie wymaga zmiany.
- **[NAWIASY KWADRATOWE]** - miejsca do uzupełnienia danymi Twojej firmy lub Twojego SaaS.
- **[OPCJA A / OPCJA B]** - warianty, spośród których wybierasz ten, który pasuje do Twojego modelu biznesowego (nie zostawiaj obu).
- **[JEŚLI NIE DOTYCZY - USUŃ]** - fragmenty przeznaczone do wykasowania, jeśli nie pasują do Twojej sytuacji.
- **Komentarze (dymki Worda)** - komentarze edukacyjne i ostrzeżenia. Po dopasowaniu regulaminu usuń je lub przenieś do własnych notatek. Nie publikuj regulaminu z komentarzami - Twoi użytkownicy mogą być zdziwieni :)

### Kroki

1. Utwórz kopię pliku i pracuj na niej prywatnie.
2. Przeczytaj cały framework, aby zrozumieć jego strukturę i logikę.
3. Uzupełnij wszystkie pola oznaczone [NAWIASAMI], korzystając z danych Twojej firmy i Twojego SaaS.
4. Wybierz właściwe [OPCJE] i usuń te, które nie pasują do Twojego modelu biznesowego.
5. Usuń fragmenty oznaczone jako [JEŚLI NIE DOTYCZY - USUŃ] oraz paragrafy oznaczone [OPCJONALNE], jeśli Cię nie dotyczą - a po każdym usunięciu popraw numerację i odwołania między paragrafami.
6. Na końcu przejdź przez checklistę kontrolną ([`references/checklista-weryfikacyjna.md`](references/checklista-weryfikacyjna.md), część A), aby zweryfikować spójność regulaminu - albo wrzuć gotowy dokument do skilla w trybie WERYFIKACJA.

### Jak czytać zapisy B2B i B2C

Framework obsługuje trzy grupy: Konsumentów, Przedsiębiorców na prawach konsumenta i Przedsiębiorców (B2B). Jeśli sprzedajesz wyłącznie B2B - możesz dostosować postanowienia konsumenckie, ale rób to świadomie (kategoria „przedsiębiorcy na prawach konsumenta” łapie też JDG kupujące poza swoją branżą). Jeśli obsługujesz Konsumentów - nie usuwaj ani nie zaostrzaj postanowień, które ich chronią: to prosta droga do klauzul abuzywnych. Pełne reguły: [`references/zakres-b2b-b2c.md`](references/zakres-b2b-b2c.md).

## Smart Mode - prompt uniwersalny

Prompt dla dowolnego narzędzia AI (bez instalacji skilla). Przygotuj opis swojego SaaS, skopiuj poniższy prompt, a w miejscu wskazanym na końcu wklej treść frameworka (z pliku [`references/framework-regulamin.md`](references/framework-regulamin.md) albo z DOCX) oraz swój opis.

> Jesteś doświadczonym prawnikiem specjalizującym się w SaaS i produktach cyfrowych. Twoim zadaniem jest pomóc mi dopasować framework regulaminu OpenTerms do mojego konkretnego produktu, bez psucia struktury dokumentu i bez dokładania nowych, egzotycznych klauzul.
>
> Pracuj ETAPAMI i wyjaśniaj mi po drodze, co robisz.
>
> ## KONTEKST - FRAMEWORK
>
> Do rozmowy załączam treść frameworka **OpenTerms - Regulamin SaaS**, z oznaczeniami `[NAWIASÓW]`, `[OPCJI]`, `[JEŚLI NIE DOTYCZY - USUŃ]` oraz komentarzami. Jeśli nie wkleiłem frameworka - poproś mnie najpierw o jego wklejenie, zanim przejdziesz dalej.
>
> ## DANE BIZNESOWE - MÓJ SAAS
>
> Na końcu tego promptu wklejam opis mojego produktu (SaaS). Jeśli opis jest zbyt ogólny albo go nie podałem - przejdź do ETAPU 1 i pomóż mi go zbudować na podstawie pytań.
>
> ## ETAP 1 - DOPRECYZOWANIE DANYCH (max 7 pytań)
>
> 1. Najpierw przeanalizuj mój opis SaaS oraz framework OpenTerms.
> 2. Następnie zadaj mi tylko te pytania, które są naprawdę niezbędne, aby bezpiecznie wypełnić `[NAWIASY]` i wybrać właściwe `[OPCJE]`.
> 3. Zadaj **maksymalnie 7 krótkich pytań**, w jasnej, ponumerowanej liście. Skup się szczególnie na: do kogo jest kierowana Aplikacja (tylko B2B / tylko B2C / oba); modelu płatności (subskrypcja miesięczna/roczna, jednorazowo, freemium, trial, mix); długości triala i sposobie przejścia na plan płatny; tym, czy Aplikacja wykorzystuje AI po stronie użytkownika (jeśli tak - do czego konkretnie); głównych typach danych użytkowników; rynku/jurysdykcji (PL/UE/świat) oraz tym, czy obsługuję Konsumentów, Przedsiębiorców, czy model mieszany; ewentualnych branżach regulowanych (med, finanse, dzieci itp.).
> 4. Na końcu ETAPU 1 napisz wyraźnie: „ODPOWIEDZ NA PYTANIA 1-7. Kiedy odpowiesz, przejdę do ETAPU 2 i przygotuję dopasowany regulamin na bazie OpenTerms.”
>
> Na tym etapie NIE generuj jeszcze regulaminu.
>
> ## ETAP 2 - ZBUDOWANIE I AKCEPTACJA „DANYCH BIZNESOWYCH”
>
> Gdy odpowiem na Twoje pytania:
>
> 1. Zbuduj podsumowanie **„DANE BIZNESOWE - MÓJ SAAS”** w formie krótkiej, punktowanej sekcji, zawierającej co najmniej: typ produktu; grupę docelową (B2B/B2C/mieszany + krótki opis idealnego klienta); model płatności z długościami okresów; czy i jak wykorzystuje AI; główne kategorie danych użytkownika; rynek/jurysdykcję; czy wchodzi w grę branża regulowana.
> 2. Pokaż mi to podsumowanie i poproś o akceptację lub korekty.
> 3. Zakończ etap zdaniem: „Jeśli wszystko się zgadza, napisz: AKCEPTUJĘ DANE BIZNESOWE. Jeśli coś wymaga poprawy - napisz poprawioną wersję.”
>
> Dopiero po akceptacji przejdź do ETAPU 3.
>
> ## ETAP 3 - DOPASOWANIE FRAMEWORKU OPENTERMS
>
> Po akceptacji „Danych Biznesowych”:
>
> 1. Wykorzystaj cały framework OpenTerms, który wkleiłem, jako bazę.
> 2. Wygeneruj kompletną treść regulaminu, w której: uzupełnisz wszystkie `[NAWIASY]` konkretnymi danymi mojego SaaS; wybierzesz i podstawisz właściwe `[OPCJE]`, a pozostałe usuniesz; usuniesz fragmenty oznaczone jako `[JEŚLI NIE DOTYCZY - USUŃ]`, jeżeli rzeczywiście nie pasują do mojego modelu; pozostawisz komentarze typu `[KOMENTARZ AI: ...]` tylko tam, gdzie obiektywnie brakuje danych albo istnieje kilka ryzykownych wariantów i nie możesz zdecydować za mnie.
> 3. **Nie zmieniaj:** kolejności paragrafów, podstawowej struktury dokumentu, kluczowej terminologii (Usługodawca, Usługobiorca, Aplikacja, Umowa itd.).
> 4. Jeżeli naprawdę uważasz, że warto dodać dodatkowe klauzule wykraczające poza framework - nie dopisuj ich od razu do regulaminu; zamiast tego opisz je w sekcji „KOMENTARZE I REKOMENDACJE” (ETAP 4).
>
> ## ETAP 4 - KONTROLA JAKOŚCI, RYZYKA I REKOMENDACJE
>
> Po wygenerowaniu treści regulaminu:
>
> 1. Na końcu odpowiedzi dodaj oddzielną sekcję **„KOMENTARZE I REKOMENDACJE”**, w której: wypiszesz 5-10 kluczowych miejsc, które bezwzględnie powinienem skonsultować z prawnikiem (np. odpowiedzialność, AI, dane wrażliwe, eksport danych, branże regulowane, B2C w wielu krajach); wskażesz, czy w moim przypadku istnieje ryzyko branży regulowanej lub dodatkowych obowiązków (DSA, AI Act, specyficzne regulacje sektorowe).
> 2. Dodaj krótką **minichecklistę spójności**: czy model płatności (trial, automatyczne odnowienia, okresy rozliczeniowe) w regulaminie zgadza się z tym, co pokazuję w produkcie; czy logika B2B/B2C jest spójna i nie „utwardziłem” za bardzo praw konsumenckich; czy sekcja o danych osobowych i AI jest zgodna z faktycznym sposobem przetwarzania danych.
>
> ## WYMAGANIA KOŃCOWE
>
> - Zwróć wynik w dwóch częściach: 1. **REGULAMIN - WERSJA DO WDROŻENIA** (czysty tekst, bez metaobjaśnień prompta), 2. **KOMENTARZE I REKOMENDACJE**.
> - Pisz po polsku, językiem zrozumiałym dla foundera, ale zachowując poprawność prawną.
> - Nie używaj markdown ani HTML w generowanym regulaminie - zwykły tekst z klasycznymi akapitami i listami.
>
> ## NA KOŃCU TEGO PROMPTA WKLEJAM:
>
> **FRAMEWORK OPENTERMS:** [tu wklej cały framework OpenTerms - Regulamin SaaS]
>
> **DANE BIZNESOWE - MÓJ SAAS:** [tu wklej opis swojego produktu, jeśli go masz]

## Ograniczenia i zastrzeżenie

To pomocnicze narzędzie AI i otwarty wzorzec dokumentu, nie porada prawna. Framework przygotowano na prawie polskim (ustawa o prawach konsumenta, ustawa o świadczeniu usług drogą elektroniczną, DSA, AI Act, Kodeks cywilny) - dla innych jurysdykcji wymaga indywidualnej analizy. Wygenerowany albo ręcznie dopasowany regulamin to dokument roboczy: przed publikacją zweryfikuj go z prawnikiem. Wadliwy regulamin może skutkować klauzulami abuzywnymi, sporami z użytkownikami albo odpowiedzialnością wobec organów. Regulamin to też nie wszystko - do kompletu potrzebujesz co najmniej polityki prywatności i poprawnych checkboxów w procesie rejestracji i zakupu.

## O projekcie

OpenTerms Framework przygotowała kancelaria [Creativa Legal](https://creativa.legal) jako fundament prawny dla founderów i zespołów produktowych SaaS. Cel projektu: ułatwić start z MVP bez pisania regulaminu od zera, uporządkować najważniejsze ryzyka prawne w jednym spójnym dokumencie i pokazać, jak łączyć twarde przepisy z realiami produktu SaaS (subskrypcje, triale, AI, dane).

Jeżeli potrzebujesz więcej niż samego frameworka: **Toolkit** (zestaw dodatkowych materiałów - checklisty, przykłady, instrukcje dla zespołu, wzory dokumentów uzupełniających) albo **wdrożenie indywidualne** (dopasowanie regulaminu i kompletnej dokumentacji prawnej do Twojego modelu SaaS i branży). Więcej: https://openterms.creativa.legal | office@creativa.legal.

## Zgłoszenia i wkład

Feedback jest mile widziany - zwłaszcza merytoryczny. Zanim zgłosisz, wybierz właściwą ścieżkę:

**Issues** (użyj gotowych szablonów):

- **Błąd merytoryczny** - błędne brzmienie klauzuli, zły status edycji (🔒/⚙️/✂️), błędna flaga albo pominięte ryzyko w checkliście. Najcenniejszy typ zgłoszenia. Załącz: zanonimizowany opis sytuacji, wynik, który dało narzędzie, i uzasadnienie prawne, dlaczego jest błędny.
- **Błąd działania** - skill nie uruchamia się, gubi flow wywiadu, łamie format raportu.

Czego Issues NIE są: kanałem porady prawnej. Pytania o ocenę konkretnego regulaminu czy sporu z klientem pozostaną bez odpowiedzi - z tym zapraszamy do kancelarii (office@creativa.legal).

**Pull requesty:**

- Małe, opisane PR-y („co i dlaczego”) - chętnie. Literówki, doprecyzowania instrukcji, poprawki instalacji - szybka ścieżka.
- Zmiany merytoryczne w `references/` (brzmienia klauzul, statusy edycji, checklista) przed scaleniem przechodzą weryfikację prawnika kancelarii - to może potrwać. PR merytoryczny bez uzasadnienia prawnego zostanie odrzucony.
- Wysyłając PR, zgadzasz się na licencjonowanie swojego wkładu na zasadach tego repozytorium (MIT lub licencja OpenTerms, zależnie od pliku).

Nie gwarantujemy terminów odpowiedzi - to projekt otwarty prowadzony obok praktyki kancelarii.

## Licencja

Repozytorium ma licencję dzieloną. Pełne warunki i przykłady są w [`LICENSE.md`](LICENSE.md).

**Treść regulaminu** (katalogi `references/` i `framework/`) ma własną licencję OpenTerms. Jest bezpłatna dla każdego, kto przygotowuje regulamin własnej aplikacji SaaS. Możesz:

- dopasować framework do swojego produktu i opublikować gotowy regulamin w aplikacji i na stronie,
- zmieniać go, skracać i łączyć z własnymi postanowieniami,
- dzielić się nim w swojej firmie,
- zarabiać na swoim SaaS, który działa na tym regulaminie.

Regulaminu nie musisz oznaczać jako opartego na OpenTerms. Link do https://openterms.creativa.legal wspiera projekt.

Licencja zabrania zarabiania na samym frameworku: sprzedawania go, używania w płatnych usługach dla innych firm (prawnych, wdrożeniowych, konsultingowych, audytowych), dodawania do płatnych paczek szablonów i kursów oraz publikowania go jako własnego szablonu.

**Instrukcje skilla i dokumentacja** (README.md, SKILL.md, AGENTS.md, katalogi .github/, .claude-plugin/ i scripts/) są na licencji MIT: używaj, zmieniaj i rozpowszechniaj swobodnie.

„Creativa Legal” i „OpenTerms” są oznaczeniami kancelarii i jej projektu. Nie używaj ich do sugerowania afiliacji ani rekomendacji.
