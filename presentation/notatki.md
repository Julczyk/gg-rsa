# Galois–Gaussian RSA — notatki do wystąpienia

Juliusz Kociński, Jakub Izdebski, Szymon Kowalski

Kryptografia · Informatyka i Systemy Inteligentne

**Czas wystąpienia: 13:50.** Przedziały liczymy od rozpoczęcia prezentacji.

| Slajd | Temat | Przedział | Czas |
| --- | --- | --- | --- |
| 1 | Galois–Gaussian RSA | 00:00–00:25 | 0:25 |
| 2 | Od jednego wykładnika do dwóch | 00:25–01:30 | 1:05 |
| 3 | Moduł z dwóch różnych liczb pierwszych | 01:30–02:35 | 1:05 |
| 4 | Wiadomości należą do grupy jednostek | 02:35–03:50 | 1:15 |
| 5 | Generowanie kluczy | 03:50–04:45 | 0:55 |
| 6 | Dlaczego deszyfrowanie działa? | 04:45–06:20 | 1:35 |
| 7 | Przykład z modułem 15 | 06:20–07:45 | 1:25 |
| 8 | Co robią suma i różnica wykładników? | 07:45–08:50 | 1:05 |
| 9 | Jak sprzężenie działa w rozkładzie CRT? | 08:50–09:50 | 1:00 |
| 10 | Wykładnik jako element pierścienia grupowego | 09:50–10:55 | 1:05 |
| 11 | Podpis wiadomości | 10:55–12:15 | 1:20 |
| 12 | Porównanie z klasycznym RSA | 12:15–13:05 | 0:50 |
| 13 | Zakres wyniku i ograniczenia | 13:05–13:50 | 0:45 |

## 1. Galois–Gaussian RSA

Przedstaw autorów i cel projektu. W klasycznym RSA klucz publiczny podaje jeden wykładnik. Tu wiadomość jest parą współczynników liczby Gaussa, a klucz używa zarówno wiadomości, jak i jej sprzężenia. Sprawdzimy, kiedy takie działanie można odwrócić i jak użyć go do podpisu.

## 2. Od jednego wykładnika do dwóch

Wskaż dwa czynniki w szyfrogramie. Pierwszy zależy wprost od wiadomości, drugi od jej sprzężenia. W obu wzorach GG-RSA obliczamy dwa potęgowania modularne i wykonujemy mnożenie. Liczby Gaussa mają całkowite współczynniki, a część urojona po sprzężeniu zmienia znak. Sprzężenie zachowuje iloczyn i potęgi. Norma jest iloczynem liczby i sprzężenia, więc również zachowuje iloczyn. Modulo $n$ przechowujemy dwie reszty, a wzór na mnożenie pokazuje, jak współczynniki się mieszają. Sprzężenie działa na klasach reszt, bo przekształca wielokrotności rzeczywistego $n$ w wielokrotności $n$.

## 3. Moduł z dwóch różnych liczb pierwszych

W obu przypadkach interesuje nas równanie $X^2+1=0$. Modulo $p\equiv3\pmod4$ nie ma ono rozwiązania, więc dołączenie pierwiastka daje ciało z $p^2$ elementami. Modulo $q\equiv1\pmod4$ ma dwa różne pierwiastki. Odpowiada im rozkład $q=a^2+b^2=(a+bi)(a-bi)$ na dwie nieasocjowane liczby pierwsze Gaussa. Chińskie twierdzenie o resztach łączy rozkład modulo $q$ z rozkładem modulo $p$. Dostajemy trzy składowe ciał, łącznie $p^2q^2=n^2$ elementów.

## 4. Wiadomości należą do grupy jednostek

Jeśli norma jest odwracalna modulo $n$, wzór ze slajdu daje odwrotność wiadomości. W drugą stronę, jeśli $m$ ma odwrotność, to $N(m)N(m^{-1})=1$. Każde ciało wnosi cykliczną grupę elementów niezerowych. Stąd najmniejszy wspólny wykładnik dający jedynkę we wszystkich składowych to NWW ich rzędów, czyli $L$. To odpowiednik wykładnika Carmichaela w RSA.

W aplikacji ramka zawiera nagłówek, długość, dane i ich skrót. Każdy blok kolejnych bajtów ramki zapisujemy jako liczbę $a<n$, a $b$ wybieramy kolejno spośród 1 i 2. Modulo $p$ obie normy są niezerowe, ponieważ $-1$ nie jest kwadratem i $b\ne0$. Modulo $q$ normy różnią się o 3 i $q\ge5$, więc co najmniej jedna jest niezerowa. Po odszyfrowaniu kolejnych bloków odzyskujemy bajty z części rzeczywistych.

## 5. Generowanie kluczy

Warto podkreślić kolejność. Z $p,q$ wyliczamy $n$ i $L$. Dobieramy wykładniki publiczne tak, by wyznacznik $\Delta=(u-v)(u+v)$ był względnie pierwszy z $L$. Rozszerzony algorytm Euklidesa daje $k$, czyli odwrotność $\Delta$ modulo $L$. Wartości $s,t$ zapisujemy w zakresie od 0 do $L-1$. Klucz publiczny wystarcza do szyfrowania, prywatny do deszyfrowania. Zachowujemy w tajemnicy także $p,q,L$. Następny slajd uzasadnia wzory na $s,t$.

## 6. Dlaczego deszyfrowanie działa?

Przejdź po pierwszym wzorze od lewej do prawej. Sprzężenie szyfrogramu zamienia role $m$ i $\overline m$. W przemiennym iloczynie zbieramy wykładniki obu czynników. Pierwszy ma dać 1, drugi 0 modulo $L$. Możemy je rozpatrywać modulo $L$, bo $m$ i $\overline m$ są jednostkami, więc potęga $L$ daje jedynkę w obu przypadkach.

W macierzy pierwszy wiersz odpowiada wykładnikowi $m$, a drugi wykładnikowi $\overline m$. Wyznacznik $u^2-v^2$ jest odwracalny modulo $L$, więc mnożymy macierz dołączoną przez $k$. Pierwsza kolumna odwrotności daje dokładnie $s,t$. Po odwróceniu kolejności składania pojawiają się te same wykładniki, bo $us+vt=su+tv$ i $vs+ut=tu+sv$. Równość $E(D(m))=m$ wykorzystamy przy podpisie.

## 7. Przykład z modułem 15

Wskaż $p=3$ i $q=5$, które spełniają obie kongruencje modulo 4. Tutaj $n=15$, a $L=8$. Liczba 3 jest swoją odwrotnością modulo 8, więc klucze to $(15,2,1)$ i $(15,6,5)$. Wiadomość $2+2i$ ma normę 8, względnie pierwszą z 15.

Podczas szyfrowania kwadrat $2+2i$ to $8i$. Po pomnożeniu przez sprzężenie dostajemy $16+16i$, czyli $1+i$ modulo 15. Podczas deszyfrowania potęgi to $(1+i)^6=-8i$ i $(1-i)^5=-4+4i$. Iloczyn $32+32i$ po redukcji daje $2+2i$. Zamiast ponownie mnożyć, można sprawdzić, że wykładniki 17 i 16 redukują się do 1 i 0 modulo 8.

## 8. Co robią suma i różnica wykładników?

Pokaż na rysunku oba punkty. Odbicie względem osi rzeczywistej zachowuje promień $r$ i zmienia kąt z $\theta$ na $-\theta$. Przy potęgowaniu pierwszy czynnik daje kąt $u\theta$, drugi $-v\theta$. Przy mnożeniu kąty dodają się, a długości mnożą. Suma $u+v$ steruje promieniem, różnica $u-v$ kątem. Obie mają tę samą parzystość.

Po redukcji analogiczną informację dają norma i iloraz fazowy. Uzasadnij drugi wzór, dzieląc szyfrogram przez jego sprzężenie. Iloraz fazowy ma normę 1. Para norma–iloraz przyjmuje te same wartości dla $m$ i $-m$, więc te dane nie wyznaczają elementu grupy jednoznacznie.

## 9. Jak sprzężenie działa w rozkładzie CRT?

W pierwszym ciele Frobenius podnosi element do potęgi $p$, zachowuje współczynniki z $\mathbb F_p$ i wysyła $i$ na $-i$. W pozostałych dwóch składowych obliczamy wartości w dwóch przeciwnych pierwiastkach wielomianu. Zmiana znaku części urojonej zamienia te wartości miejscami. We wzorze na $E$ pierwsza składowa jest pojedynczym potęgowaniem. Dwie następne zależą jednocześnie od $y$ i $z$. Rozkład służy analizie i wyznaczeniu $L$. Aplikacja liczy na dwóch współczynnikach modulo $n$.

## 10. Wykładnik jako element pierścienia grupowego

Grupa Galois $\mathbb Q(i)/\mathbb Q$ ma dwa elementy: identyczność i sprzężenie $\sigma$. W pierścieniu grupowym zapisujemy ich kombinacje, a współczynniki liczymy modulo $L$. Wyrażenie $m^{u+v\sigma}$ oznacza iloczyn potęg $m$ i $\sigma(m)$. Mnożenie wykładników odpowiada składaniu ich działań, ponieważ sprzężenie zachowuje iloczyn i $\sigma^2=1$. Współczynniki iloczynu $\alpha\beta$ to właśnie dwie kongruencje z dowodu. Klucz prywatny odpowiada odwrotnemu elementowi $\beta=\alpha^{-1}$.

## 11. Podpis wiadomości

Obliczamy skrót SHA-256 bajtów wiadomości. Do SHAKE256 przekazujemy identyfikator domeny podpisu, zakodowany moduł $n$, skrót i licznik od zera. Wyjście daje dwie współrzędne. Powtarzamy z kolejnym licznikiem, aż obie będą w zakresie od 0 do $n-1$, a ich norma będzie względnie pierwsza z $n$. Obie strony odtwarzają w ten sposób to samo $h\in G$.

Polecenie `sign` stosuje $D$ z kluczem prywatnym i zapisuje parę współrzędnych podpisu. Polecenie `verify` sprawdza, czy podpis jest poprawnie zapisaną jednostką, a potem stosuje $E$ z kluczem publicznym i porównuje wynik z odtworzonym $h$. Dla podpisu wyliczonego z tej wiadomości działa równość $E(D(h))=h$. Dowodzi ona zgodności obu operacji, a odporność na fałszowanie pozostaje osobną kwestią.

## 12. Porównanie z klasycznym RSA

W klasycznym RSA moduł $pq$ daje pierścień $n$-elementowy, skalar $e$ odwracamy modulo $\operatorname{lcm}(p-1,q-1)$, a poprawność obejmuje cały pierścień dla różnych liczb pierwszych. W GG-RSA mamy $n^2$ par, macierz wykładników i dowód na grupie jednostek. Addytywnie każda współrzędna daje własną kopię $C_n$. Wszystkie elementy tej grupy mają rząd co najwyżej $n$, więc dla $n>1$ nie jest ona cykliczna. To uzasadnia różnicę między pierścieniami.

## 13. Zakres wyniku i ograniczenia

Odwracalność wyznacznika wystarcza, aby odwrócić działanie na $G$. Jego konieczność oraz istnienie redukcji kryptograficznej do klasycznego RSA pozostają poza tym dowodem. To samo wejście daje ten sam surowy szyfrogram, a faktoryzacja ujawnia $p,q$, od których zaczyna się wyznaczanie klucza prywatnego. GG-RSA jest roboczą nazwą konstrukcji edukacyjnej. Na zakończenie przypomnij, że w miejsce skalaru wstawiamy element pierścienia grupowego automorfizmów działających na skończonej grupie abelowej.
