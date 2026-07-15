#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Przetwarzanie plikówsymbols2.png i symbols3.png
Automatyczna detekcja symboli i konwersja do TGA
"""

import os
import zipfile
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np
from scipy import ndimage
from datetime import datetime

class SymbolBatchProcessor:
    def __init__(self, source_file, file_number):
        self.source_file = Path(source_file)
        self.file_number = file_number
        self.base_path = Path("C:/AI_PROJECTS/ICON_EXTRACTOR")
        self.output_16x16_dir = self.base_path / f"SYMBOLS{file_number}_16x16_TGA"
        self.output_26x16_dir = self.base_path / f"SYMBOLS{file_number}_26x16_TGA"
        self.zip_16x16_file = self.base_path / f"SYMBOLS{file_number}_16x16_TGA.zip"
        self.zip_26x16_file = self.base_path / f"SYMBOLS{file_number}_26x16_TGA.zip"
        self.diagnostic_file = self.base_path / f"detected_symbols{file_number}.png"
        self.report_file = self.base_path / f"REPORT_SYMBOLS{file_number}.txt"
        
        self.img = None
        self.img_array = None
        self.detected_objects = []
        self.bg_threshold = 20
        self.safety_margin = 1
        
    def load_image(self):
        """Wczytanie obrazu"""
        if not self.source_file.exists():
            print(f"✗ Nie znaleziono pliku: {self.source_file}")
            return False
        
        try:
            self.img = Image.open(str(self.source_file))
            self.img_array = np.array(self.img.convert('RGB'))
            print(f"✓ Wczytano obraz: {self.source_file.name}")
            print(f"✓ Rozdzielczość: {self.img.width}x{self.img.height} px")
            return True
        except Exception as e:
            print(f"✗ Błąd wczytywania: {str(e)}")
            return False
    
    def detect_symbols(self):
        """Automatyczna detekcja symboli"""
        print(f"\n=== AUTOMATYCZNA DETEKCJA SYMBOLI ===\n")
        
        # Detekcja pikseli niebędących tłem
        r = self.img_array[:, :, 0]
        g = self.img_array[:, :, 1]
        b = self.img_array[:, :, 2]
        
        foreground = (r >= self.bg_threshold) | (g >= self.bg_threshold) | (b >= self.bg_threshold)
        
        # Etykietowanie komponentów spójnych
        structure = np.ones((3, 3), dtype=int)
        labeled_array, num_features = ndimage.label(foreground, structure=structure)
        
        print(f"✓ Znaleziono komponentów: {num_features}")
        
        # Ekstrakcja informacji o każdym komponencie
        objects = []
        for label_id in range(1, num_features + 1):
            object_mask = labeled_array == label_id
            coords = np.argwhere(object_mask)
            
            if len(coords) < 50:  # Filtrowanie małych artefaktów
                continue
            
            y_min, y_max = coords[:, 0].min(), coords[:, 0].max()
            x_min, x_max = coords[:, 1].min(), coords[:, 1].max()
            
            width = x_max - x_min + 1
            height = y_max - y_min + 1
            area = len(coords)
            
            objects.append({
                'label_id': label_id,
                'x_min': x_min,
                'y_min': y_min,
                'x_max': x_max,
                'y_max': y_max,
                'width': width,
                'height': height,
                'area': area,
                'center_x': (x_min + x_max) / 2.0,
                'center_y': (y_min + y_max) / 2.0,
                'mask': object_mask
            })
        
        # Sortowanie po obszarze (od największego)
        objects.sort(key=lambda x: x['area'], reverse=True)
        
        # Limit do 16 największych lub wszystkie (jeśli mniej)
        if len(objects) > 16:
            self.detected_objects = objects[:16]
            print(f"⚠ Znaleziono {len(objects)} symboli, użyto 16 największych")
        else:
            self.detected_objects = objects
            print(f"✓ Znaleziono {len(self.detected_objects)} symboli")
        
        return len(self.detected_objects) > 0
    
    def extract_symbol(self, obj):
        """Ekstrakcja i czyszczenie symbolu"""
        # Wycięcie symbolu
        symbol_img = self.img.crop((
            obj['x_min'],
            obj['y_min'],
            obj['x_max'] + 1,
            obj['y_max'] + 1
        ))
        
        # Usunięcie zbędnych marginesów
        symbol_array = np.array(symbol_img.convert('RGB'))
        r = symbol_array[:, :, 0]
        g = symbol_array[:, :, 1]
        b = symbol_array[:, :, 2]
        
        foreground = (r >= self.bg_threshold) | (g >= self.bg_threshold) | (b >= self.bg_threshold)
        coords = np.argwhere(foreground)
        
        if len(coords) > 0:
            y_min, y_max = coords[:, 0].min(), coords[:, 0].max()
            x_min, x_max = coords[:, 1].min(), coords[:, 1].max()
            
            # Dodanie marginesu bezpieczeństwa
            x_min = max(0, x_min - self.safety_margin)
            y_min = max(0, y_min - self.safety_margin)
            x_max = min(symbol_img.width - 1, x_max + self.safety_margin)
            y_max = min(symbol_img.height - 1, y_max + self.safety_margin)
            
            symbol_img = symbol_img.crop((x_min, y_min, x_max + 1, y_max + 1))
        
        return symbol_img
    
    def scale_to_16x16(self, symbol_img):
        """Skalowanie do 16x16"""
        width, height = symbol_img.size
        aspect_ratio = width / height
        
        if aspect_ratio > 1:
            new_width = 16
            new_height = int(16 / aspect_ratio)
        else:
            new_height = 16
            new_width = int(16 * aspect_ratio)
        
        scaled = symbol_img.resize((new_width, new_height), Image.Resampling.LANCZOS)
        
        canvas = Image.new('RGB', (16, 16), (0, 0, 0))
        offset_x = (16 - new_width) // 2
        offset_y = (16 - new_height) // 2
        
        canvas.paste(scaled, (offset_x, offset_y))
        
        return canvas
    
    def scale_to_26x16(self, symbol_img):
        """Skalowanie do 26x16"""
        width, height = symbol_img.size
        aspect_ratio = width / height
        
        if aspect_ratio > (26 / 16):
            new_width = 26
            new_height = int(26 / aspect_ratio)
        else:
            new_height = 16
            new_width = int(16 * aspect_ratio)
        
        scaled = symbol_img.resize((new_width, new_height), Image.Resampling.LANCZOS)
        
        canvas = Image.new('RGB', (26, 16), (0, 0, 0))
        offset_x = (26 - new_width) // 2
        offset_y = (16 - new_height) // 2
        
        canvas.paste(scaled, (offset_x, offset_y))
        
        return canvas
    
    def process_symbols(self):
        """Przetworzenie symboli"""
        print(f"\n=== PRZETWARZANIE SYMBOLI ===\n")
        
        self.output_16x16_dir.mkdir(parents=True, exist_ok=True)
        self.output_26x16_dir.mkdir(parents=True, exist_ok=True)
        
        print(f"=== 16x16 px ===")
        for idx, obj in enumerate(self.detected_objects, 1):
            symbol_img = self.extract_symbol(obj)
            canvas_16x16 = self.scale_to_16x16(symbol_img)
            
            tga_filename = f"symbol_{idx:02d}.tga"
            tga_path = self.output_16x16_dir / tga_filename
            canvas_16x16.save(str(tga_path), "TGA")
            
            obj['scaled_16x16'] = canvas_16x16
            obj['original_width'] = symbol_img.width
            obj['original_height'] = symbol_img.height
            
            print(f"  {idx:2d}. {tga_filename}")
        
        print(f"\n=== 26x16 px ===")
        for idx, obj in enumerate(self.detected_objects, 1):
            symbol_img = self.extract_symbol(obj)
            canvas_26x16 = self.scale_to_26x16(symbol_img)
            
            tga_filename = f"symbol_{idx:02d}.tga"
            tga_path = self.output_26x16_dir / tga_filename
            canvas_26x16.save(str(tga_path), "TGA")
            
            obj['scaled_26x16'] = canvas_26x16
            
            print(f"  {idx:2d}. {tga_filename}")
    
    def create_zips(self):
        """Tworzenie archiwów ZIP"""
        print(f"\n=== TWORZENIE ARCHIWÓW ZIP ===\n")
        
        # ZIP 16x16
        if self.zip_16x16_file.exists():
            self.zip_16x16_file.unlink()
        
        with zipfile.ZipFile(str(self.zip_16x16_file), 'w', zipfile.ZIP_DEFLATED) as zf:
            for tga_file in sorted(self.output_16x16_dir.glob("*.tga")):
                zf.write(str(tga_file), arcname=tga_file.name)
        
        size_16x16 = self.zip_16x16_file.stat().st_size / 1024
        count_16x16 = len(list(self.output_16x16_dir.glob("*.tga")))
        print(f"✓ {self.zip_16x16_file.name} ({count_16x16} plików, {size_16x16:.1f} KB)")
        
        # ZIP 26x16
        if self.zip_26x16_file.exists():
            self.zip_26x16_file.unlink()
        
        with zipfile.ZipFile(str(self.zip_26x16_file), 'w', zipfile.ZIP_DEFLATED) as zf:
            for tga_file in sorted(self.output_26x16_dir.glob("*.tga")):
                zf.write(str(tga_file), arcname=tga_file.name)
        
        size_26x16 = self.zip_26x16_file.stat().st_size / 1024
        count_26x16 = len(list(self.output_26x16_dir.glob("*.tga")))
        print(f"✓ {self.zip_26x16_file.name} ({count_26x16} plików, {size_26x16:.1f} KB)")
    
    def generate_diagnostic_image(self):
        """Generowanie obrazu diagnostycznego"""
        print(f"\n=== GENEROWANIE OBRAZU DIAGNOSTYCZNEGO ===\n")
        
        diagnostic_img = self.img.copy()
        draw = ImageDraw.Draw(diagnostic_img)
        
        colors = [
            (255, 0, 0),      # Czerwony
            (0, 255, 0),      # Zielony
            (0, 0, 255),      # Niebieski
            (255, 255, 0),    # Żółty
            (255, 0, 255),    # Magenta
            (0, 255, 255),    # Cyjan
            (255, 128, 0),    # Pomarańczowy
            (128, 0, 255),    # Fioletowy
        ]
        
        for idx, obj in enumerate(self.detected_objects):
            x1, y1 = obj['x_min'], obj['y_min']
            x2, y2 = obj['x_max'], obj['y_max']
            
            color = colors[idx % len(colors)]
            
            draw.rectangle([x1, y1, x2, y2], outline=color, width=2)
            
            # Środek
            cx, cy = int(obj['center_x']), int(obj['center_y'])
            radius = 4
            draw.ellipse([cx - radius, cy - radius, cx + radius, cy + radius],
                        fill=(255, 255, 0), outline=color)
            
            # Numer
            draw.text((x1 + 5, y1 + 5), f"{idx + 1:02d}", fill=color)
        
        diagnostic_img.save(str(self.diagnostic_file), "PNG")
        print(f"✓ Obraz diagnostyczny: {self.diagnostic_file.name}")
        
        return True
    
    def generate_report(self):
        """Generowanie raportu"""
        print(f"\n=== GENEROWANIE RAPORTU ===\n")
        
        with open(str(self.report_file), "w", encoding="utf-8") as f:
            f.write("=" * 100 + "\n")
            f.write(f"RAPORT PRZETWARZANIA - SYMBOLS{self.file_number}.PNG\n")
            f.write("=" * 100 + "\n\n")
            
            f.write(f"Data wykonania: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            f.write("PARAMETRY ŹRÓDŁA\n")
            f.write("-" * 100 + "\n")
            f.write(f"Plik źródłowy:        {self.source_file.name}\n")
            f.write(f"Rozdzielczość:        {self.img.width}x{self.img.height} px\n")
            f.write(f"Liczba wykrytych:     {len(self.detected_objects)}\n\n")
            
            f.write("PARAMETRY DETEKCJI\n")
            f.write("-" * 100 + "\n")
            f.write(f"Próg tła (RGB):       < {self.bg_threshold}\n")
            f.write(f"Margines bezpieczeństwa: {self.safety_margin} px\n")
            f.write(f"Filtrowanie artefaktów: Tak\n\n")
            
            f.write("SZCZEGÓŁY SYMBOLI\n")
            f.write("-" * 100 + "\n")
            f.write(f"{'Lp':<3} {'X_Min':<6} {'Y_Min':<6} {'X_Max':<6} {'Y_Max':<6} "
                   f"{'Szer':<5} {'Wys':<5} {'Śr.X':<7} {'Śr.Y':<7}\n")
            f.write("-" * 100 + "\n")
            
            for idx, obj in enumerate(self.detected_objects, 1):
                f.write(f"{idx:<3} {obj['x_min']:<6} {obj['y_min']:<6} {obj['x_max']:<6} "
                       f"{obj['y_max']:<6} {obj['width']:<5} {obj['height']:<5} "
                       f"{obj['center_x']:<7.0f} {obj['center_y']:<7.0f}\n")
            
            f.write("\n" + "=" * 100 + "\n")
            f.write("KATALOGI WYJŚCIOWE\n")
            f.write("=" * 100 + "\n\n")
            
            f.write(f"16x16 px:    {self.output_16x16_dir}\n")
            f.write(f"26x16 px:    {self.output_26x16_dir}\n\n")
            
            f.write("ARCHIWA ZIP\n")
            f.write("-" * 100 + "\n")
            f.write(f"16x16 px:    {self.zip_16x16_file}\n")
            f.write(f"26x16 px:    {self.zip_26x16_file}\n\n")
            
            f.write("PLIKI DIAGNOSTYCZNE\n")
            f.write("-" * 100 + "\n")
            f.write(f"Obraz:       {self.diagnostic_file}\n")
            f.write(f"Raport:      {self.report_file}\n\n")
            
            f.write("=" * 100 + "\n")
            f.write("PRZETWARZANIE ZAKOŃCZONE POMYŚLNIE\n")
            f.write("=" * 100 + "\n")
        
        print(f"✓ Raport: {self.report_file.name}")
    
    def run(self):
        """Główny proces"""
        if not self.load_image():
            return False
        
        if not self.detect_symbols():
            print(f"✗ Nie wykryto symboli w {self.source_file.name}")
            return False
        
        self.process_symbols()
        self.create_zips()
        self.generate_diagnostic_image()
        self.generate_report()
        
        return True


def main():
    """Główna funkcja"""
    print("╔" + "=" * 98 + "╗")
    print("║" + " " * 20 + "PRZETWARZANIE SYMBOLI - SYMBOLS2.PNG I SYMBOLS3.PNG" + " " * 27 + "║")
    print("║" + " " * 28 + "Niezależna detekcja i konwersja" + " " * 40 + "║")
    print("╚" + "=" * 98 + "╝")
    print()
    
    files_to_process = [
        ("C:/AI_PROJECTS/ICON_EXTRACTOR/symbols2.png", 2),
        ("C:/AI_PROJECTS/ICON_EXTRACTOR/symbols3.png", 3),
    ]
    
    all_success = True
    
    for source_file, file_number in files_to_process:
        print(f"\n{'='*100}")
        print(f"PRZETWARZANIE PLIKU: SYMBOLS{file_number}.PNG")
        print(f"{'='*100}\n")
        
        processor = SymbolBatchProcessor(source_file, file_number)
        
        if not processor.run():
            all_success = False
            print(f"\n✗ BŁĄD: Przetwarzanie symbols{file_number}.png zakończyło się niepowodzeniem")
        else:
            print(f"\n✓ Przetwarzanie symbols{file_number}.png zakończone pomyślnie")
    
    # Podsumowanie
    print(f"\n╔" + "=" * 98 + "╗")
    if all_success:
        print(f"║" + " " * 25 + "PRZETWARZANIE OBYDWU PLIKÓW ZAKOŃCZONE POMYŚLNIE" + " " * 24 + "║")
    else:
        print(f"║" + " " * 30 + "PRZETWARZANIE UKOŃCZONE Z BŁĘDAMI" + " " * 34 + "║")
    print(f"╚" + "=" * 98 + "╝")
    
    return all_success


if __name__ == "__main__":
    try:
        success = main()
        exit(0 if success else 1)
    except Exception as e:
        print(f"\n✗ BŁĄD: {str(e)}")
        import traceback
        traceback.print_exc()
        exit(1)
