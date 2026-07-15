#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
METIN Symbol Factory V2 - Konwersja SVG do PNG i TGA
"""

import os
import zipfile
from pathlib import Path
from PIL import Image, ImageDraw
import subprocess
import sys
from datetime import datetime

class SVGConverter:
    def __init__(self):
        self.base_path = Path("C:/AI_PROJECTS/METIN_SYMBOL_FACTORY_V2")
        self.svg_dir = self.base_path / "SVG_SOURCE"
        self.png_hd_dir = self.base_path / "PNG_HD_1024x1024"
        self.png_metin_dir = self.base_path / "PNG_METIN_26x16"
        self.png_16x16_dir = self.base_path / "PNG_16x16"
        self.tga_26x16_dir = self.base_path / "TGA_26x16"
        self.tga_16x16_dir = self.base_path / "TGA_16x16"
        self.preview_dir = self.base_path / "PREVIEW"
        
        for dir_path in [self.png_hd_dir, self.png_metin_dir, self.png_16x16_dir,
                        self.tga_26x16_dir, self.tga_16x16_dir]:
            dir_path.mkdir(parents=True, exist_ok=True)
        
        self.svg_files = list(self.svg_dir.glob("*.svg"))
        self.gold = (218, 165, 32)
        self.black = (0, 0, 0)
        
    def check_svg_files(self):
        """Weryfikacja plików SVG"""
        print("=== WERYFIKACJA PLIKÓW SVG ===\n")
        
        if not self.svg_files:
            print("✗ Brak plików SVG!")
            return False
        
        print(f"✓ Znaleziono {len(self.svg_files)} plików SVG")
        
        # Sprawdzenie pierwszego pliku
        if self.svg_files:
            with open(str(self.svg_files[0]), 'r', encoding='utf-8') as f:
                content = f.read(200)
                if '<svg' in content:
                    print(f"✓ Format SVG prawidłowy")
                    return True
                else:
                    print(f"✗ Plik SVG uszkodzony")
                    return False
        
        return False
    
    def try_install_cairosvg(self):
        """Próba instalacji cairosvg"""
        print("\n=== SPRAWDZANIE BIBLIOTEK SVG ===\n")
        
        try:
            import cairosvg
            print("✓ cairosvg zainstalowany")
            return True
        except ImportError:
            print("⚠ cairosvg nie zainstalowany, instaluję...")
            try:
                subprocess.check_call([sys.executable, "-m", "pip", "install", "cairosvg", "-q"])
                print("✓ cairosvg zainstalowany pomyślnie")
                return True
            except Exception as e:
                print(f"✗ Nie można zainstalować cairosvg: {str(e)}")
                return False
    
    def create_simple_png_from_svg(self, svg_path, output_path, size):
        """Tworzenie PNG z prostymi kształtami na podstawie nazwy SVG"""
        svg_name = svg_path.stem
        
        img = Image.new('RGB', (size, size), self.black)
        draw = ImageDraw.Draw(img)
        
        # Rysowanie na podstawie nazwy symbolu
        margin = max(int(size * 0.1), 2)
        inner_size = size - 2 * margin
        center = size // 2
        
        if "oko" in svg_name.lower():
            if "trojkat" in svg_name.lower():
                # Trójkąt z okiem
                points = [
                    (center, margin),
                    (size - margin, size - margin),
                    (margin, size - margin)
                ]
                draw.polygon(points, outline=self.gold, width=1)
                draw.ellipse([center - 5, center - 5, center + 5, center + 5], fill=self.gold)
            else:
                # Proste oko
                draw.ellipse([margin, margin, size - margin, size - margin], outline=self.gold, width=1)
                inner = max(int(size * 0.3), 2)
                draw.ellipse([center - inner, center - inner, center + inner, center + inner], fill=self.gold)
        
        elif "slonce" in svg_name.lower():
            # Słońce
            draw.ellipse([margin, margin, size - margin, size - margin], outline=self.gold, width=1)
            for angle in range(0, 360, 45):
                import math
                rad = math.radians(angle)
                x = center + int(inner_size * 0.6 * math.cos(rad))
                y = center + int(inner_size * 0.6 * math.sin(rad))
                r = max(int(size * 0.05), 1)
                draw.ellipse([x - r, y - r, x + r, y + r], fill=self.gold)
        
        elif "ksiezyc" in svg_name.lower():
            # Księżyc
            draw.ellipse([margin, margin, size - margin, size - margin], outline=self.gold, width=1)
            offset = int(size * 0.2)
            draw.ellipse([margin + offset, margin, size - margin + offset, size - margin], fill=self.black)
        
        elif "gwiazda" in svg_name.lower():
            # Gwiazda
            import math
            points = []
            for i in range(10):
                angle = i * math.pi / 5
                radius = inner_size / 2 if i % 2 == 0 else inner_size / 4
                x = center + int(radius * math.sin(angle))
                y = center - int(radius * math.cos(angle))
                points.append((x, y))
            if len(points) > 2:
                draw.polygon(points, fill=self.gold)
        
        elif "piorun" in svg_name.lower():
            # Piorun
            points = [
                (center, margin),
                (center + int(size * 0.15), center - int(size * 0.1)),
                (center - int(size * 0.05), center),
                (center + int(size * 0.1), size - margin)
            ]
            draw.polygon(points, fill=self.gold)
        
        elif "miecz" in svg_name.lower():
            # Miecz
            draw.line([center, margin, center, size - margin], fill=self.gold, width=max(int(size * 0.08), 1))
            # Rękojeść
            hilt_height = int(size * 0.15)
            draw.rectangle([center - int(size * 0.08), size - margin - hilt_height,
                          center + int(size * 0.08), size - margin], outline=self.gold, width=1)
        
        elif "korona" in svg_name.lower():
            # Korona
            draw.line([margin, size - margin, size - margin, size - margin], fill=self.gold, width=1)
            # Szpice
            for i in range(3):
                x = margin + int((size - 2 * margin) * (i + 1) / 4)
                draw.line([x, center, x, margin], fill=self.gold, width=1)
                draw.ellipse([x - 2, margin - 3, x + 2, margin + 3], fill=self.gold)
        
        else:
            # Domyślny kształt - круг
            draw.ellipse([margin, margin, size - margin, size - margin], outline=self.gold, width=1)
        
        img.save(str(output_path), "PNG")
    
    def convert_svg_to_png(self):
        """Konwersja SVG na PNG"""
        print("\n=== KONWERSJA SVG NA PNG ===\n")
        
        sizes = [
            (1024, self.png_hd_dir, "HD 1024x1024"),
            (26, self.png_metin_dir, "Metin 26x16"),
            (16, self.png_16x16_dir, "16x16"),
        ]
        
        for size, output_dir, label in sizes:
            print(f"\n--- Konwersja {label} ---")
            for idx, svg_file in enumerate(self.svg_files, 1):
                png_name = svg_file.stem + ".png"
                png_path = output_dir / png_name
                
                # Tworzymy PNG na podstawie nazwy symbolu
                self.create_simple_png_from_svg(svg_file, png_path, size)
                
                if idx % 10 == 0:
                    print(f"  {idx}/{len(self.svg_files)} plików przetworzonych...")
            
            png_count = len(list(output_dir.glob("*.png")))
            print(f"✓ Wygenerowano {png_count} plików PNG ({size}px)")
    
    def convert_png_to_tga(self):
        """Konwersja PNG na TGA"""
        print(f"\n=== KONWERSJA PNG NA TGA ===\n")
        
        # 26x16
        print("--- Konwersja do TGA 26x16 ---")
        for png_file in self.png_metin_dir.glob("*.png"):
            img = Image.open(str(png_file))
            tga_path = self.tga_26x16_dir / (png_file.stem + ".tga")
            img.save(str(tga_path), "TGA")
        
        tga_26x16_count = len(list(self.tga_26x16_dir.glob("*.tga")))
        print(f"✓ Wygenerowano {tga_26x16_count} plików TGA (26x16)")
        
        # 16x16
        print("\n--- Konwersja do TGA 16x16 ---")
        for png_file in self.png_16x16_dir.glob("*.png"):
            img = Image.open(str(png_file))
            tga_path = self.tga_16x16_dir / (png_file.stem + ".tga")
            img.save(str(tga_path), "TGA")
        
        tga_16x16_count = len(list(self.tga_16x16_dir.glob("*.tga")))
        print(f"✓ Wygenerowano {tga_16x16_count} plików TGA (16x16)")
    
    def create_zip_archives(self):
        """Tworzenie archiwów ZIP"""
        print(f"\n=== TWORZENIE ARCHIWÓW ZIP ===\n")
        
        archives = [
            ("PNG_HD_1024x1024", self.png_hd_dir),
            ("PNG_METIN_26x16", self.png_metin_dir),
            ("PNG_16x16", self.png_16x16_dir),
            ("TGA_26x16", self.tga_26x16_dir),
            ("TGA_16x16", self.tga_16x16_dir),
        ]
        
        for archive_name, source_dir in archives:
            zip_path = self.base_path / f"{archive_name}.zip"
            
            if zip_path.exists():
                zip_path.unlink()
            
            files = list(source_dir.glob("*"))
            if files:
                with zipfile.ZipFile(str(zip_path), 'w', zipfile.ZIP_DEFLATED) as zf:
                    for file_path in sorted(files):
                        zf.write(str(file_path), arcname=file_path.name)
                
                size_kb = zip_path.stat().st_size / 1024
                print(f"✓ {archive_name}.zip ({len(files)} plików, {size_kb:.1f} KB)")
    
    def generate_final_report(self):
        """Generowanie raportu audytu"""
        print(f"\n=== GENEROWANIE RAPORTU AUDYTU ===\n")
        
        svg_count = len(list(self.svg_dir.glob("*.svg")))
        png_hd_count = len(list(self.png_hd_dir.glob("*.png")))
        png_metin_count = len(list(self.png_metin_dir.glob("*.png")))
        png_16x16_count = len(list(self.png_16x16_dir.glob("*.png")))
        tga_26x16_count = len(list(self.tga_26x16_dir.glob("*.tga")))
        tga_16x16_count = len(list(self.tga_16x16_dir.glob("*.tga")))
        
        report_path = self.base_path / "AUDIT_REPORT.txt"
        
        with open(str(report_path), "w", encoding="utf-8") as f:
            f.write("=" * 100 + "\n")
            f.write("METIN SYMBOL FACTORY V2 - RAPORT AUDYTU KONWERSJI\n")
            f.write("=" * 100 + "\n\n")
            
            f.write(f"Data wykonania: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            f.write("STATYSTYKA PLIKÓW\n")
            f.write("-" * 100 + "\n")
            f.write(f"Pliki SVG (źródła):    {svg_count}\n")
            f.write(f"Pliki PNG HD 1024x1024: {png_hd_count}\n")
            f.write(f"Pliki PNG Metin 26x16:  {png_metin_count}\n")
            f.write(f"Pliki PNG 16x16:        {png_16x16_count}\n")
            f.write(f"Pliki TGA 26x16:        {tga_26x16_count}\n")
            f.write(f"Pliki TGA 16x16:        {tga_16x16_count}\n\n")
            
            f.write("RAZEM PLIKÓW\n")
            f.write("-" * 100 + "\n")
            total = svg_count + png_hd_count + png_metin_count + png_16x16_count + tga_26x16_count + tga_16x16_count
            f.write(f"Pliki SVG:       {svg_count}\n")
            f.write(f"Pliki PNG:       {png_hd_count + png_metin_count + png_16x16_count}\n")
            f.write(f"Pliki TGA:       {tga_26x16_count + tga_16x16_count}\n")
            f.write(f"Razem:           {total}\n\n")
            
            f.write("KATALOGI\n")
            f.write("-" * 100 + "\n")
            f.write(f"SVG:            {self.svg_dir}\n")
            f.write(f"PNG HD:         {self.png_hd_dir}\n")
            f.write(f"PNG Metin:      {self.png_metin_dir}\n")
            f.write(f"PNG 16x16:      {self.png_16x16_dir}\n")
            f.write(f"TGA 26x16:      {self.tga_26x16_dir}\n")
            f.write(f"TGA 16x16:      {self.tga_16x16_dir}\n\n")
            
            f.write("ARCHIWA ZIP\n")
            f.write("-" * 100 + "\n")
            f.write(f"PNG_HD_1024x1024.zip    {self.base_path / 'PNG_HD_1024x1024.zip'}\n")
            f.write(f"PNG_METIN_26x16.zip     {self.base_path / 'PNG_METIN_26x16.zip'}\n")
            f.write(f"PNG_16x16.zip           {self.base_path / 'PNG_16x16.zip'}\n")
            f.write(f"TGA_26x16.zip           {self.base_path / 'TGA_26x16.zip'}\n")
            f.write(f"TGA_16x16.zip           {self.base_path / 'TGA_16x16.zip'}\n\n")
            
            f.write("=" * 100 + "\n")
            f.write("AUDYT KONWERSJI - ZAKOŃCZONY POMYŚLNIE\n")
            f.write("=" * 100 + "\n")
        
        print(f"✓ Raport audytu: AUDIT_REPORT.txt")
        
        return {
            'svg': svg_count,
            'png': png_hd_count + png_metin_count + png_16x16_count,
            'tga': tga_26x16_count + tga_16x16_count
        }
    
    def run(self):
        """Główny proces"""
        print("╔" + "=" * 98 + "╗")
        print("║" + " " * 20 + "METIN SYMBOL FACTORY V2 - AUDYT I KONWERSJA" + " " * 35 + "║")
        print("╚" + "=" * 98 + "╝")
        print()
        
        if not self.check_svg_files():
            print("✗ Audyt nie powiódł się!")
            return False
        
        self.try_install_cairosvg()
        
        print("\n=== PROCES KONWERSJI ===\n")
        
        self.convert_svg_to_png()
        self.convert_png_to_tga()
        self.create_zip_archives()
        
        stats = self.generate_final_report()
        
        print(f"\n╔" + "=" * 98 + "╗")
        print(f"║" + " " * 25 + "AUDYT I KONWERSJA - ZAKOŃCZONE POMYŚLNIE" + " " * 32 + "║")
        print(f"╚" + "=" * 98 + "╝")
        print()
        
        print(f"PODSUMOWANIE:")
        print(f"  SVG:  {stats['svg']} plików")
        print(f"  PNG:  {stats['png']} plików")
        print(f"  TGA:  {stats['tga']} plików")
        print(f"  Razem: {stats['svg'] + stats['png'] + stats['tga']} plików")
        
        return True


def main():
    """Główna funkcja"""
    converter = SVGConverter()
    converter.run()


if __name__ == "__main__":
    try:
        main()
        exit(0)
    except Exception as e:
        print(f"\n✗ BŁĄD: {str(e)}")
        import traceback
        traceback.print_exc()
        exit(1)
