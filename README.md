# GG-RSA

Polecenia `encrypt` i `decrypt` przyjmują `--mode raw` (domyślny, zgodny ze starszymi plikami) lub `--mode oaep`. W obu poleceniach wybierz ten sam tryb. Oba używają tych samych kluczy GG-RSA w JSON.

Tryb GG-RSA-OAEP wymaga modułu od 529 bitów. Przed zamianą bloku ramki na współrzędną rzeczywistą stosuje OAEP z SHA-256, MGF1-SHA256 i losowym 32-bajtowym ziarnem. Etykieta zawiera prefiks `GG-RSA/OAEP/v1`, bajt zerowy i numer bloku od zera (8 bajtów big-endian). Blok mieści o 65 bajtów mniej niż w trybie raw. To wariant dydaktyczny bez gwarancji bezpieczeństwa standardowego RSA-OAEP.

GG-RSA to projekt dydaktyczny pokazujący, jak użyć sprzężenia liczb Gaussa w konstrukcji typu RSA. Z katalogu repozytorium uruchom `python3 -m gg_rsa --help`. Wymagany jest Python 3.10 lub nowszy. Wystarczy biblioteka standardowa.

## Demo

```sh
python3 -m gg_rsa demo
```

Dla `p=3`, `q=5` i modułu `n=15` klucz publiczny wynosi `(15, 2, 1)`, a prywatny `(15, 6, 5)`. Wiadomość `2 + 2i` daje szyfrogram `1 + i`. Po odszyfrowaniu otrzymujemy ponownie `2 + 2i`.

## Szyfrowanie i podpis krok po kroku

Uruchom przykład w katalogu repozytorium, używając nowych nazw plików.

```sh
python3 -m gg_rsa keygen --bits 2048 --public pub.json --private priv.json
python3 -m gg_rsa encrypt --public pub.json --text 'Cześć' --out c.json
python3 -m gg_rsa decrypt --private priv.json --in c.json --out wynik.txt
cat wynik.txt
python3 -m gg_rsa sign --private priv.json --text 'Cześć' --out sig.json
python3 -m gg_rsa verify --public pub.json --text 'Cześć' --signature sig.json
```

`keygen` akceptuje moduły od 64 bitów. Jeśli Python ogranicza liczbę cyfr przy konwersji liczb całkowitych, CLI ogranicza długość modułu, aby zmieścić w JSON także wykładniki, które mogą mieć do około 1,5 raza więcej bitów niż moduł. Plik prywatny otrzymuje uprawnienia `0600` w systemach POSIX. Polecenia zgłaszają błąd, gdy wskazany plik wyjściowy już istnieje.

`--text` koduje tekst jako UTF-8. W poleceniach `encrypt`, `sign` i `verify` można zamiast niego podać `--in plik`, aby wczytać dowolne bajty. Do ćwiczeń wybieraj małe pliki, ponieważ CLI przetwarza całe wejście w pamięci. `decrypt` bez `--out` wysyła odzyskane bajty na standardowe wyjście. Kody wyjścia to `0` dla powodzenia, `1` dla nieprawidłowego podpisu i `2` dla błędu argumentów, danych lub operacji na pliku.

Klucze to obiekty JSON z polami `n, u, v` albo `n, s, t`. Szyfrogram to lista par `[[a, b], …]`, a podpis to jedna para `[a, b]`.

## Model i ograniczenia

Konstrukcja działa na odwracalnych liczbach Gaussa modulo `n = p·q`, gdzie `p ≡ 3 (mod 4)` i `q ≡ 1 (mod 4)` są liczbami pierwszymi. Para `(a, b)` jest jednostką, gdy `gcd(a² + b², n) = 1`. Szyfrowanie mnoży potęgę wiadomości przez potęgę jej sprzężenia. Wykładnik grupy jednostek wynosi `L = lcm(p² − 1, q − 1)`. Warunek `gcd(u² − v², L) = 1` pozwala wyznaczyć wykładniki prywatne `s, t`, które odwracają operację szyfrowania.

Kodowanie bajtów i podpis to rozszerzenia podstawowego modelu.

- Przy kodowaniu część rzeczywista bloku to liczba całkowita z kolejnych bajtów ramki. Jako część urojoną wybieramy pierwszą z wartości `1` i `2`, dla której blok jest jednostką modulo `n`. Modulo `p` obie normy są niezerowe, ponieważ `−1` nie jest resztą kwadratową, a `1` i `2` są niezerowe. Modulo `q` normy różnią się o `3`, więc przy `q ≥ 5` co najmniej jedna jest niezerowa.
- Przy podpisywaniu obliczamy SHA-256 wiadomości. SHAKE256 przetwarza ten skrót wraz z separatorem domeny, modułem i licznikiem. Kolejne wartości licznika dają kandydatów, aż otrzymamy jednostkę. Zastosowanie prywatnej operacji `D` do tej jednostki daje podpis. Weryfikacja stosuje operację publiczną do podpisu i porównuje wynik z jednostką wyznaczoną z wiadomości.

Surowe szyfrowanie jest deterministyczne, a faktoryzacja modułu pozwala odzyskać klucz prywatny. Bezpieczeństwo konstrukcji i rozszerzeń nie zostało wykazane. Używaj ich wyłącznie do nauki i demonstracji.

## Prezentacja i testy

Źródło prezentacji Beamer znajdziesz w [presentation/main.tex](presentation/main.tex), gotowy PDF w [presentation/main.pdf](presentation/main.pdf), a notatki dla prowadzących w [presentation/notatki.md](presentation/notatki.md). Informacje o motywie są w [presentation/THEME-SOURCE.md](presentation/THEME-SOURCE.md).

Do zbudowania PDF użyj pdfLaTeX z zainstalowanymi pakietami Beamer, Latin Modern i polską obsługą Babel.

```sh
cd presentation
pdflatex -halt-on-error main.tex
pdflatex -halt-on-error main.tex
```

Testy uruchom z katalogu repozytorium.

```sh
python3 -m unittest discover -s tests
```
