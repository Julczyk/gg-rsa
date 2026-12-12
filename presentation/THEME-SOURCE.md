# Motyw Beamer AGH

## Źródło

- Szablon wskazany w `prompt.md`: <https://www.overleaf.com/latex/templates/beamer-theme-agh/kdgyvspcfhhz>
- Bieżące źródło wskazane przez autora: <https://github.com/polaksta/LaTeX/tree/master/beamerthemeAGH>
- Autor i opiekun motywu według źródeł: Stanisław Polak.
- Overleaf wymienia **LaTeX Project Public License 1.3c**. Dołączony upstreamowy `LICENSE.md` oraz nagłówek `.dtx` dopuszczają LPPL 1.3 lub późniejszą; `.dtx` podaje też wersję 1.3c lub późniejszą.
- Pobrany upstream: commit `ebc55cf4c4d783d996378737a031b5b80ed83be8` (`2026-06-25`).

## Dołączone pliki

- `beamerthemeAGH.sty` i `beamercolorthemeAGH.sty` — pliki wygenerowane poleceniem `pdflatex beamerthemeAGH.dtx`.
- `beamerthemeAGH.dtx` — oryginalne źródło pakietu, które zawiera też kod motywu i logo; osobne pliki graficzne nie są potrzebne.
- `LICENSE.md` i upstreamowy `README.md` — oryginalna licencja oraz instrukcje autora.
- `THEME-SOURCE.md` — pochodzenie, przypięty commit i informacje o kompilacji.

## Kompilator

Zalecanym i sprawdzonym silnikiem jest **pdfLaTeX**. Upstreamowy przykład wymaga `pdflatex -shell-escape` (trzykrotnie), ponieważ używa `minted`; bez `minted` do prezentacji wystarcza zwykłe `pdflatex`. Wygenerowanie `.sty` z `.dtx` także sprawdzono przez `pdflatex beamerthemeAGH.dtx`. Lokalnie dostępne są `pdflatex`, `xelatex` i `lualatex`; nie trzeba instalować dodatkowych narzędzi.

Źródła informacji: dołączony README upstreamu <https://raw.githubusercontent.com/polaksta/LaTeX/master/beamerthemeAGH/README.md>, licencja w `LICENSE.md`, źródło `.dtx` oraz strona Overleaf powyżej.
