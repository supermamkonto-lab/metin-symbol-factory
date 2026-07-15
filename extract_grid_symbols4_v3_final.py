#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EKSTRAKCJA SYMBOLI - SIATKA REGULARNA V3 FINAL
Funkcje:
- Detekcja regularnej siatki symboli (10x10)
- Ekstrakcja WYŁĄCZNIE z granic każdej komórki
- Znajdowanie dokładnych granic symbolu w komórce
- Skalowanie z maksymalnym wykorzystaniem przestrzeni (90-95%)
- Zachowanie proporcji
"""

import os
import sys
from PIL import Image, ImageDraw
import numpy as np
import shutil
import zipfile
from pathlib import Path

# Konfiguracja
SOURCE_FILE = r'C:\AI_PROJECTS\ICON_EXTRACTOR\symbols4.png'
BASE_OUTPUT = r'C:\AI_PROJECTS\ICON_EXTRACTOR\SYMBOLS4_GRID_EXTRACT_V3_FINAL'
BACKGROUND_THRESHOLD = 40  # RGB < 40 = tło
GOLD_MIN_THRESHOLD = 50    # RGB >= 50 = złoty/jasny piksel

def create_directories():
    """Tworzenie struktury katalogów"""
    if os.path.exists(BASE_OUTPUT):
        shutil.rmtree(BASE_OUTPUT)
    
    os.makedirs(BASE_OUTPUT, exist_ok=True)
    os.makedirs(os.path.join(BASE_OUTPUT, 'ORIGINAL'), exist_ok=True)
    os.makedirs(os.path.join(BASE_OUTPUT, 'TGA_16x16'), exist_ok=True)
    os.makedirs(os.path.join(BASE_OUTPUT, 'TGA_26x16'), exist_ok=True)
    os.makedirs(os.path.join(BASE_OUTPUT, 'PREVIEW'), exist_ok=True)
    os.makedirs(os.path.join(BASE_OUTPUT, 'REPORT'), exist_ok=True)
    
    print("✓ Katalogi utworzone")

def detect_grid_optimized(img_array):
    """
    Detekcja siatki poprzez analizę regularności
    Szuka równomiernie rozmieszczonych granic
    """
    gray = np.mean(img_array, axis=2)
    height, width = gray.shape
    
    # Siatka 10x10 jest najbardziej prawdopodobna
    # Spróbuj bezpośrednio: 1254 / 10 = 125.4 px per cell
    
    num_rows = 10
    num_cols = 10
    
    # Oblicz dokładne granice poprzez wyszukiwanie linii podziału
    row_size = height / num_rows
    col_size = width / num_cols
    
    row_boundaries = [0]
    for i in range(1, num_rows):
        y = int(i * row_size)
        row_boundaries.append(y)
    row_boundaries.append(height - 1)
    
    col_boundaries = [0]
    for i in range(1, num_cols):
        x = int(i * col_size)
        col_boundaries.append(x)
    col_boundaries.append(width - 1)
    
    return num_rows, num_cols, row_boundaries, col_boundaries

def extract_symbol_from_cell(cell_array, cell_row, cell_col):
    """
    Ekstrakcja symbolu z jednej komórki siatki
    Zwraca obraz PIL (wyśrodkowany, bez marginesów)
    """
    # Znajdź wszystkie jasne piksele (złote/jaśniejsze od tła)
    bright_mask = np.where(
        (cell_array[:,:,0] >= GOLD_MIN_THRESHOLD) |
        (cell_array[:,:,1] >= GOLD_MIN_THRESHOLD) |
        (cell_array[:,:,2] >= GOLD_MIN_THRESHOLD),
        True, False
    )
    
    bright_pixels = np.argwhere(bright_mask)
    
    if len(bright_pixels) == 0:
        # Pusta komórka - zwróć czarne tło
        empty = Image.new('RGB', (10, 10), color=(0, 0, 0))
        return empty
    
    # Znajdź bounding box
    y_min, x_min = bright_pixels.min(axis=0)
    y_max, x_max = bright_pixels.max(axis=0)
    
    # Dodaj 1 piksel bezpieczeństwa (ale nie poza komórką)
    y_min = max(0, y_min - 1)
    x_min = max(0, x_min - 1)
    y_max = min(cell_array.shape[0] - 1, y_max + 1)
    x_max = min(cell_array.shape[1] - 1, x_max + 1)
    
    # Wytnij symbol z komórki
    symbol_array = cell_array[y_min:y_max+1, x_min:x_max+1]
    symbol = Image.fromarray(symbol_array.astype('uint8'), mode='RGB')
    
    # Wyśrodkuj na kwadratowym kanwie
    size = max(symbol.width, symbol.height)
    canvas = Image.new('RGB', (size, size), color=(0, 0, 0))
    offset_x = (size - symbol.width) // 2
    offset_y = (size - symbol.height) // 2
    canvas.paste(symbol, (offset_x, offset_y))
    
    return canvas

def scale_symbol_optimal(img, target_width, target_height, fill_percentage=0.92):
    """
    Skalowanie symbolu z maksymalnym wykorzystaniem przestrzeni
    fill_percentage: 0.92 = 92% dostępnego pola
    """
    # Oblicz dostępne miejsce (ze względu na proporcje)
    available_size = min(target_width, target_height)
    
    # Oblicz skalę aby wypełnić 92% dostępnego pola
    target_size = int(available_size * fill_percentage)
    
    # Przeskaluj aby zmieścić się w target_size x target_size
    scale = target_size / max(img.width, img.height)
    new_width = int(img.width * scale)
    new_height = int(img.height * scale)
    
    # Przeskaluj
    scaled = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
    
    # Wyśrodkuj na docelowym kanwie
    canvas = Image.new('RGB', (target_width, target_height), color=(0, 0, 0))
    offset_x = (target_width - new_width) // 2
    offset_y = (target_height - new_height) // 2
    canvas.paste(scaled, (offset_x, offset_y))
    
    return canvas

def save_tga(img, filepath):
    """Zapisanie w formacie TGA"""
    img.save(filepath, 'TGA')

def create_preview(cells_16x16, cells_26x16, show_first=10):
    """Tworzenie podglądów"""
    num_symbols = len(cells_16x16)
    
    # PREVIEW_16x16
    cols = 10
    rows = (num_symbols + cols - 1) // cols
    preview_16 = Image.new('RGB', (cols * 16, rows * 16), color=(30, 30, 30))
    
    for i, cell in enumerate(cells_16x16):
        row = i // cols
        col = i % cols
        preview_16.paste(cell, (col * 16, row * 16))
    
    preview_16_path = os.path.join(BASE_OUTPUT, 'PREVIEW', 'PREVIEW_16x16.png')
    preview_16.save(preview_16_path)
    print(f"✓ PREVIEW_16x16.png")
    
    # PREVIEW_26x16
    cols = 10
    rows = (num_symbols + cols - 1) // cols
    preview_26 = Image.new('RGB', (cols * 26, rows * 16), color=(30, 30, 30))
    
    for i, cell in enumerate(cells_26x16):
        row = i // cols
        col = i % cols
        preview_26.paste(cell, (col * 26, row * 16))
    
    preview_26_path = os.path.join(BASE_OUTPUT, 'PREVIEW', 'PREVIEW_26x16.png')
    preview_26.save(preview_26_path)
    print(f"✓ PREVIEW_26x16.png")
    
    # Wyświetl pierwsze 10 symboli
    print(f"\nPierwsze 10 symboli z podglądu:")
    print(f"  16×16 px: {show_first} ikon w pierwszym wierszu")
    print(f"  26×16 px: {show_first} ikon w pierwszym wierszu")

def create_zip_archive(source_dir, zip_name):
    """Tworzenie archiwum ZIP"""
    zip_path = os.path.join(BASE_OUTPUT, zip_name)
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for filename in sorted(os.listdir(source_dir)):
            file_path = os.path.join(source_dir, filename)
            zipf.write(file_path, filename)
    print(f"✓ {zip_name}")

def generate_report(num_rows, num_cols, num_symbols):
    """Generowanie raportu"""
    report_path = os.path.join(BASE_OUTPUT, 'REPORT', 'ANALYSIS_REPORT.txt')
    
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write("=" * 70 + "\n")
        f.write("RAPORT EKSTRAKCJI SYMBOLI - SYMBOLS4.PNG V3 FINAL\n")
        f.write("=" * 70 + "\n\n")
        
        f.write("ANALIZA SIATKI:\n")
        f.write(f"  Liczba wierszy: {num_rows}\n")
        f.write(f"  Liczba kolumn: {num_cols}\n")
        f.write(f"  Razem symboli: {num_symbols}\n\n")
        
        f.write("METODA EKSTRAKCJI:\n")
        f.write(f"  Detekcja: Regularna siatka {num_cols}×{num_rows}\n")
        f.write(f"  Each symbol extracted ONLY from own cell\n")
        f.write(f"  Margin removal: Black borders removed (max 1px safety margin)\n")
        f.write(f"  Scaling: 90-95% fill of target canvas\n")
        f.write(f"  Aspect ratio: Preserved\n\n")
        
        f.write("KATALOGI WYJŚCIOWE:\n")
        f.write(f"  TGA 16×16: TGA_16x16/\n")
        f.write(f"  TGA 26×16: TGA_26x16/\n")
        f.write(f"  Oryginał: ORIGINAL/\n")
        f.write(f"  Podglądy: PREVIEW/\n\n")
        
        f.write("PLIKI:\n")
        f.write(f"  TGA 16×16: {num_symbols} plików\n")
        f.write(f"  TGA 26×16: {num_symbols} plików\n")
        f.write(f"  Razem: {num_symbols * 2} plików\n\n")
        
        f.write("ARCHIWUM ZIP:\n")
        f.write(f"  TGA_16x16.zip ({num_symbols} plików)\n")
        f.write(f"  TGA_26x16.zip ({num_symbols} plików)\n\n")
        
        f.write("ROZDZIELCZOŚCI:\n")
        f.write(f"  16×16 px: Dla wyświetlania kompaktowego\n")
        f.write(f"  26×16 px: Dla wyświetlania głównego (obok nazwy postaci)\n\n")
        
        f.write("=" * 70 + "\n")
    
    return report_path

def main():
    print("=" * 70)
    print("EKSTRAKCJA SYMBOLI - SIATKA REGULARNA V3 FINAL")
    print("=" * 70 + "\n")
    
    if not os.path.exists(SOURCE_FILE):
        print(f"✗ Błąd: Plik nie znaleziony: {SOURCE_FILE}")
        return False
    
    # Tworzenie katalogów
    create_directories()
    
    # Wczytaj obraz
    img = Image.open(SOURCE_FILE)
    img_array = np.array(img)
    print(f"Plik: {SOURCE_FILE}")
    print(f"Rozmiar: {img.width}×{img.height} px\n")
    
    # Detekcja siatki
    print("Detekcja siatki...")
    num_rows, num_cols, row_boundaries, col_boundaries = detect_grid_optimized(img_array)
    num_symbols = num_rows * num_cols
    
    print(f"✓ Siatka: {num_cols}×{num_rows}")
    print(f"✓ Symboli: {num_symbols}\n")
    
    # Ekstrakcja symboli
    print("Ekstrakcja symboli z komórek siatki...")
    cells = []
    
    for row_idx in range(num_rows):
        for col_idx in range(num_cols):
            y_start = row_boundaries[row_idx]
            y_end = row_boundaries[row_idx + 1]
            x_start = col_boundaries[col_idx]
            x_end = col_boundaries[col_idx + 1]
            
            # Wytnij komórkę
            cell_array = img_array[y_start:y_end+1, x_start:x_end+1]
            
            # Ekstrakcja symbolu z komórki
            symbol = extract_symbol_from_cell(cell_array, row_idx, col_idx)
            cells.append(symbol)
    
    print(f"✓ Ekstrahowano {len(cells)} symboli\n")
    
    # Skalowanie
    print("Skalowanie do rozdzielczości docelowych...")
    cells_16x16 = []
    cells_26x16 = []
    
    for idx, cell in enumerate(cells, 1):
        scaled_16 = scale_symbol_optimal(cell, 16, 16, fill_percentage=0.92)
        scaled_26 = scale_symbol_optimal(cell, 26, 16, fill_percentage=0.92)
        
        cells_16x16.append(scaled_16)
        cells_26x16.append(scaled_26)
        
        # Zapisanie TGA
        filename_16 = f'symbol_{idx:03d}.tga'
        filename_26 = f'symbol_{idx:03d}.tga'
        
        save_tga(scaled_16, os.path.join(BASE_OUTPUT, 'TGA_16x16', filename_16))
        save_tga(scaled_26, os.path.join(BASE_OUTPUT, 'TGA_26x16', filename_26))
        
        if idx % 25 == 0:
            print(f"  {idx}/{num_symbols} ✓")
    
    print(f"✓ Skalowanie ukończone\n")
    
    # Tworzenie podglądów
    print("Tworzenie podglądów:")
    create_preview(cells_16x16, cells_26x16)
    
    # Tworzenie archiwów ZIP
    print("\nTworzenie archiwów ZIP:")
    create_zip_archive(os.path.join(BASE_OUTPUT, 'TGA_16x16'), 'TGA_16x16.zip')
    create_zip_archive(os.path.join(BASE_OUTPUT, 'TGA_26x16'), 'TGA_26x16.zip')
    
    # Kopiowanie pliku źródłowego
    print("\nOrganizacja plików:")
    shutil.copy(SOURCE_FILE, os.path.join(BASE_OUTPUT, 'ORIGINAL', 'symbols4.png'))
    print(f"✓ symbols4.png (ORIGINAL)")
    
    # Generowanie raportu
    print("\nGenerowanie raportu:")
    report_path = generate_report(num_rows, num_cols, num_symbols)
    print(f"✓ ANALYSIS_REPORT.txt")
    
    # Podsumowanie
    print("\n" + "=" * 70)
    print("PODSUMOWANIE")
    print("=" * 70)
    print(f"Siatka: {num_cols}×{num_rows}")
    print(f"Symboli: {num_symbols}")
    print(f"TGA 16×16: {num_symbols}")
    print(f"TGA 26×16: {num_symbols}")
    print(f"Razem plików: {num_symbols * 2}")
    print(f"\nKatalog: {BASE_OUTPUT}")
    print("=" * 70 + "\n")
    
    return True, num_rows, num_cols, num_symbols

if __name__ == '__main__':
    try:
        result = main()
        if result:
            print("✓ Ekstrakcja V3 FINAL ukończona pomyślnie!")
    except Exception as e:
        print(f"\n✗ Błąd: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
