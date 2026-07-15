#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Rescaler symboli - Wersja 4
Optymalne skalowanie z maksymalnym wypełnieniem obszaru 26x16
"""

import os
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np
from datetime import datetime

class SymbolRescalerV4:
    def __init__(self):
        self.source_dir = Path("C:/AI_PROJECTS/ICON_EXTRACTOR/OUTPUT_PRECISE_V3")
        self.output_tga_dir = Path("C:/AI_PROJECTS/ICON_EXTRACTOR/OUTPUT_PRECISE_V4_TGA")
        self.report_file = Path("C:/AI_PROJECTS/ICON_EXTRACTOR/REPORT_PRECISE_V4.txt")
        self.comparison_file = Path("C:/AI_PROJECTS/ICON_EXTRACTOR/COMPARISON.png")
        
        self.final_width = 26
        self.final_height = 16
        self.safety_margin = 1  # 1 piksel
        self.symbols = []
        self.old_tga_dir = Path("C:/AI_PROJECTS/ICON_EXTRACTOR/OUTPUT_PRECISE_V3_TGA")
        
    def load_symbols(self):
        """Wczytanie symboli PNG z V3"""
        if not self.source_dir.exists():
            print(f"✗ Katalog nie istnieje: {self.source_dir}")
            return False
        
        png_files = sorted(self.source_dir.glob("symbol_*.png"))
        
        if len(png_files) != 16:
            print(f"⚠ Ostrzeżenie: Znaleziono {len(png_files)} symboli zamiast 16")
        
        print(f"✓ Wczytano {len(png_files)} symboli z {self.source_dir.name}")
        
        for idx, png_path in enumerate(png_files, 1):
            img = Image.open(str(png_path))
            img_array = np.array(img.convert('RGB'))
            
            # Detekcja rzeczywistych pikseli (nie tła)
            r = img_array[:, :, 0]
            g = img_array[:, :, 1]
            b = img_array[:, :, 2]
            
            # Próg: RGB < 20 = tło czarne
            foreground = (r >= 20) | (g >= 20) | (b >= 20)
            
            # Znalezienie granic
            coords = np.argwhere(foreground)
            
            if len(coords) > 0:
                y_min, x_min = coords.min(axis=0)
                y_max, x_max = coords.max(axis=0)
                
                # Dodanie 1 px marginesu bezpieczeństwa
                x_min = max(0, x_min - self.safety_margin)
                y_min = max(0, y_min - self.safety_margin)
                x_max = min(img.width - 1, x_max + self.safety_margin)
                y_max = min(img.height - 1, y_max + self.safety_margin)
                
                # Wycięcie symbolu
                symbol_cropped = img.crop((x_min, y_min, x_max + 1, y_max + 1))
                
                self.symbols.append({
                    'index': idx,
                    'filename': png_path.name,
                    'original_img': img,
                    'cropped_img': symbol_cropped,
                    'cropped_width': symbol_cropped.width,
                    'cropped_height': symbol_cropped.height
                })
        
        return len(self.symbols) > 0
    
    def calculate_optimal_fit(self, symbol_width, symbol_height):
        """
        Obliczenie optymalnego skalowania dla obszaru 26x16
        Maksymalne wypełnienie bez deformacji
        """
        # Proporcja symbolu
        aspect_ratio = symbol_width / symbol_height
        
        # Proporcja obszaru docelowego
        target_aspect_ratio = self.final_width / self.final_height
        
        # Obliczenie rozmiarów
        if aspect_ratio > target_aspect_ratio:
            # Symbol jest szerszy - skaluj po szerokości
            new_width = self.final_width
            new_height = int(self.final_width / aspect_ratio)
        else:
            # Symbol jest węższy - skaluj po wysokości
            new_height = self.final_height
            new_width = int(self.final_height * aspect_ratio)
        
        # Obliczenie marginesów
        margin_left = (self.final_width - new_width) // 2
        margin_right = self.final_width - new_width - margin_left
        margin_top = (self.final_height - new_height) // 2
        margin_bottom = self.final_height - new_height - margin_top
        
        return {
            'new_width': new_width,
            'new_height': new_height,
            'margin_left': margin_left,
            'margin_right': margin_right,
            'margin_top': margin_top,
            'margin_bottom': margin_bottom,
            'aspect_ratio': aspect_ratio
        }
    
    def scale_symbol(self, symbol_data):
        """Skalowanie symbolu do 26x16 z optymalnym wypełnieniem"""
        cropped_img = symbol_data['cropped_img']
        
        # Obliczenie optymalnego skalowania
        fit_data = self.calculate_optimal_fit(cropped_img.width, cropped_img.height)
        
        # Skalowanie
        scaled = cropped_img.resize(
            (fit_data['new_width'], fit_data['new_height']),
            Image.Resampling.LANCZOS
        )
        
        # Tworzenie finalnego canvasu
        final_canvas = Image.new('RGB', (self.final_width, self.final_height), (0, 0, 0))
        
        # Wklejenie skalowanego symbolu
        final_canvas.paste(
            scaled,
            (fit_data['margin_left'], fit_data['margin_top'])
        )
        
        # Dodanie informacji do symbolu
        symbol_data['scaled_width'] = fit_data['new_width']
        symbol_data['scaled_height'] = fit_data['new_height']
        symbol_data['margin_left'] = fit_data['margin_left']
        symbol_data['margin_right'] = fit_data['margin_right']
        symbol_data['margin_top'] = fit_data['margin_top']
        symbol_data['margin_bottom'] = fit_data['margin_bottom']
        symbol_data['final_img'] = final_canvas
        
        return final_canvas
    
    def rescale_all(self):
        """Reskalowanie wszystkich symboli"""
        print(f"\n=== OPTYMALNE SKALOWANIE DO 26x16 px ===\n")
        
        for symbol_data in self.symbols:
            self.scale_symbol(symbol_data)
            
            idx = symbol_data['index']
            print(f"  {idx:2d}. Symbol {idx:02d}: {symbol_data['cropped_width']}x{symbol_data['cropped_height']} px → "
                  f"{symbol_data['scaled_width']}x{symbol_data['scaled_height']} px | "
                  f"Marginesy: L:{symbol_data['margin_left']} R:{symbol_data['margin_right']} "
                  f"T:{symbol_data['margin_top']} B:{symbol_data['margin_bottom']}")
    
    def save_tga_files(self):
        """Zapis TGA"""
        print(f"\n=== ZAPIS PLIKÓW TGA (26x16 px) ===\n")
        
        self.output_tga_dir.mkdir(parents=True, exist_ok=True)
        
        for symbol_data in self.symbols:
            idx = symbol_data['index']
            tga_filename = f"symbol_{idx:02d}.tga"
            tga_path = self.output_tga_dir / tga_filename
            
            symbol_data['final_img'].save(str(tga_path), "TGA")
            print(f"  {idx:2d}. {tga_filename}")
    
    def generate_comparison_image(self):
        """Generowanie obrazu porównawczego"""
        print(f"\n=== GENEROWANIE OBRAZU PORÓWNAWCZEGO ===\n")
        
        # Wymiary: 16 symboli, 2 kolumny (V3 i V4), wysokość 200 px każdy
        symbol_display_size = 200
        padding = 10
        
        # Canvas: 2 kolumny x 8 wierszy
        cols = 2
        rows = 8
        
        canvas_width = cols * (symbol_display_size + padding) + padding
        canvas_height = rows * (symbol_display_size + padding) + padding
        
        comparison_img = Image.new('RGB', (canvas_width, canvas_height), (40, 40, 40))
        
        # Wczytanie V3 symboli
        v3_symbols = []
        for idx in range(1, 17):
            v3_path = self.source_dir / f"symbol_{idx:02d}.png"
            if v3_path.exists():
                v3_symbols.append(Image.open(str(v3_path)))
            else:
                v3_symbols.append(None)
        
        # Wczytanie V3 TGA symboli (dla porównania)
        v3_tga_symbols = []
        for idx in range(1, 17):
            v3_tga_path = self.old_tga_dir / f"symbol_{idx:02d}.tga"
            if v3_tga_path.exists():
                v3_tga_symbols.append(Image.open(str(v3_tga_path)))
            else:
                v3_tga_symbols.append(None)
        
        # Wklejanie symboli
        for symbol_idx in range(16):
            row = symbol_idx // 8
            col = symbol_idx % 8
            
            # Kolumna V3 TGA (poprzednia)
            if v3_tga_symbols[symbol_idx] is not None:
                v3_display = v3_tga_symbols[symbol_idx].copy()
                # Skaluj do 200x200 (wypełnia cały obszar)
                v3_display_scaled = v3_display.resize(
                    (symbol_display_size, symbol_display_size),
                    Image.Resampling.NEAREST
                )
                
                x = padding
                y = row * (symbol_display_size + padding) + padding
                comparison_img.paste(v3_display_scaled, (x, y))
            
            # Kolumna V4 TGA (nowa)
            if symbol_idx < len(self.symbols):
                v4_display = self.symbols[symbol_idx]['final_img'].copy()
                v4_display_scaled = v4_display.resize(
                    (symbol_display_size, symbol_display_size),
                    Image.Resampling.NEAREST
                )
                
                x = symbol_display_size + 2 * padding
                y = row * (symbol_display_size + padding) + padding
                comparison_img.paste(v4_display_scaled, (x, y))
        
        # Dodanie etykiet
        draw = ImageDraw.Draw(comparison_img)
        
        # Etykieta "V3" i "V4"
        label_y = 5
        draw.text((padding + 10, label_y), "V3 (POPRZEDNIA)", fill=(200, 100, 100))
        draw.text((symbol_display_size + 3 * padding, label_y), "V4 (NOWA)", fill=(100, 200, 100))
        
        comparison_img.save(str(self.comparison_file), "PNG")
        print(f"✓ Obraz porównawczy: {self.comparison_file.name}")
        print(f"  Wymiary: {canvas_width}x{canvas_height} px")
        print(f"  16 symboli, 2 wersje obok siebie")
        
        return True
    
    def generate_report(self):
        """Generowanie raportu"""
        print(f"\n=== GENEROWANIE RAPORTU ===\n")
        
        with open(str(self.report_file), "w", encoding="utf-8") as f:
            f.write("=" * 100 + "\n")
            f.write("RAPORT RESCALERA SYMBOLI - WERSJA 4\n")
            f.write("Optymalne skalowanie z maksymalnym wypełnieniem obszaru 26x16 px\n")
            f.write("=" * 100 + "\n\n")
            
            f.write(f"Data wykonania: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            f.write("PARAMETRY RESKALOWANIA\n")
            f.write("-" * 100 + "\n")
            f.write(f"Rozmiar docelowy:     {self.final_width}x{self.final_height} px\n")
            f.write(f"Margines bezpieczeństwa: {self.safety_margin} px\n")
            f.write(f"Strategie wypełnienia: Proporcjonalne bez deformacji\n\n")
            
            f.write("SZCZEGÓŁY RESKALOWANIA\n")
            f.write("-" * 100 + "\n")
            f.write(f"{'Lp':<3} {'Plik':<15} {'Orig.Szer':<10} {'Orig.Wys':<10} "
                   f"{'Skal.Szer':<10} {'Skal.Wys':<10} "
                   f"{'Lewa':<6} {'Prawa':<6} {'Góra':<6} {'Dół':<6}\n")
            f.write("-" * 100 + "\n")
            
            for symbol_data in self.symbols:
                idx = symbol_data['index']
                f.write(f"{idx:<3} {'symbol_' + f'{idx:02d}.png':<15} "
                       f"{symbol_data['cropped_width']:<10} {symbol_data['cropped_height']:<10} "
                       f"{symbol_data['scaled_width']:<10} {symbol_data['scaled_height']:<10} "
                       f"{symbol_data['margin_left']:<6} {symbol_data['margin_right']:<6} "
                       f"{symbol_data['margin_top']:<6} {symbol_data['margin_bottom']:<6}\n")
            
            f.write("\n" + "=" * 100 + "\n")
            f.write("PORÓWNANIE Z WERSJĄ V3\n")
            f.write("=" * 100 + "\n\n")
            
            f.write("POLEPSZ ENIA V4:\n")
            f.write("-" * 100 + "\n")
            f.write("✓ Maksymalne wypełnienie obszaru 26x16 px\n")
            f.write("✓ Zmniejszone marginesy poziome (lewo/prawo)\n")
            f.write("✓ Optymalnie wyskalowane symbole\n")
            f.write("✓ Zachowane proporcje bez deformacji\n")
            f.write("✓ Minimalne marginesy bezpieczeństwa (1 px)\n\n")
            
            f.write("PLIKI WYJŚCIOWE:\n")
            f.write("-" * 100 + "\n")
            f.write(f"TGA (26x16 px):       {self.output_tga_dir}\n")
            f.write(f"Porównanie:           {self.comparison_file}\n")
            f.write(f"Raport:               {self.report_file}\n\n")
            
            f.write("=" * 100 + "\n")
            f.write("RESKALOWANIE ZAKOŃCZONE POMYŚLNIE\n")
            f.write("=" * 100 + "\n")
        
        print(f"✓ Raport: {self.report_file.name}")
        
        return True
    
    def run(self):
        """Główny proces"""
        if not self.load_symbols():
            return False
        
        self.rescale_all()
        self.save_tga_files()
        self.generate_comparison_image()
        self.generate_report()
        
        return True


def main():
    """Główna funkcja"""
    print("╔" + "=" * 98 + "╗")
    print("║" + " " * 25 + "RESCALER SYMBOLI - WERSJA 4 PROFESJONALNA" + " " * 31 + "║")
    print("║" + " " * 15 + "Optymalne skalowanie z maksymalnym wypełnieniem obszaru 26x16" + " " * 22 + "║")
    print("╚" + "=" * 98 + "╝")
    print()
    
    rescaler = SymbolRescalerV4()
    
    if not rescaler.run():
        return False
    
    # Podsumowanie
    print(f"\n╔" + "=" * 98 + "╗")
    print(f"║" + " " * 40 + "RESKALOWANIE ZAKOŃCZONE POMYŚLNIE" + " " * 24 + "║")
    print(f"╚" + "=" * 98 + "╝")
    
    return True


if __name__ == "__main__":
    try:
        success = main()
        exit(0 if success else 1)
    except Exception as e:
        print(f"\n✗ BŁĄD: {str(e)}")
        import traceback
        traceback.print_exc()
        exit(1)
