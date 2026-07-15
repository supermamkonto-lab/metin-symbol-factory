# Metin Symbol Factory V2

Generator symboli graficznych dla gry Metin2 — SVG → PNG/TGA pipeline.

## Co to jest

Zestaw skryptów Python do automatycznego generowania pakietu ikon/symboli dla serwera Metin2.  
56 symboli × 2 warianty (A minimalistyczny / B ozdobny) × 3 rozdzielczości.

## Statystyki

| Format | Rozmiar | Zastosowanie |
|--------|---------|-------------|
| SVG | wektorowy | źródło, edycja |
| PNG HD | 1024×1024 | projektowanie |
| PNG Metin | 26×16 px | gra (główna) |
| PNG alt | 16×16 px | gra (alternatywna) |
| TGA | 26×16 i 16×16 | gra (format natywny) |

## Symbole (28 bazowych)

Oko, Oko-trójkąt, Płomień, Słońce, Księżyc, Gwiazda, Piorun, Serce, Kryształ, Miecz, Tarcza, Korona, Klucz, Kompas, Różdżka, Czaszka, Kwiat, Liść, Góra, Woda, Wiatr, Ogień, Ziemia, Yin-Yang, Pentagram, Runa, Smok, Feniks

## Struktura

```
METIN_SYMBOL_FACTORY_V2_generate_metin_symbols.py  — główny generator SVG
METIN_SYMBOL_FACTORY_V2_convert_svg.py             — konwersja SVG → PNG/TGA
extract_grid_symbols4_v3_final.py                   — ekstrakcja z siatki
process_symbols_batch.py                            — batch processing
rescale_symbols_v4.py                               — skalowanie do rozmiarów Metin2
SVG_SOURCE/                                         — 56 plików SVG (źródła)
PREVIEW/                                            — podgląd HD i Metin 26×16
```

## Wymagania

```
pip install Pillow cairosvg
```

## Użycie

```bash
# 1. Generuj SVG
python METIN_SYMBOL_FACTORY_V2_generate_metin_symbols.py

# 2. Konwertuj do PNG/TGA
python METIN_SYMBOL_FACTORY_V2_convert_svg.py

# 3. Skaluj do rozdzielczości Metin2
python rescale_symbols_v4.py
```

## Podgląd

![PREVIEW HD](PREVIEW/PREVIEW_HD.png)
![PREVIEW Metin 26x16](PREVIEW/PREVIEW_METIN_26x16.png)
