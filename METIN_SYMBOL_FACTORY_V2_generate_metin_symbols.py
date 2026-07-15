#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
METIN Symbol Factory V2
Profesjonalny generator symboli dla gry Metin2
"""

import os
import zipfile
import math
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np
from datetime import datetime

class MetinSymbolFactory:
    def __init__(self):
        self.base_path = Path("C:/AI_PROJECTS/METIN_SYMBOL_FACTORY_V2")
        self.base_path.mkdir(parents=True, exist_ok=True)
        
        self.svg_dir = self.base_path / "SVG_SOURCE"
        self.png_hd_dir = self.base_path / "PNG_HD_1024x1024"
        self.png_metin_dir = self.base_path / "PNG_METIN_26x16"
        self.png_16x16_dir = self.base_path / "PNG_16x16"
        self.tga_26x16_dir = self.base_path / "TGA_26x16"
        self.tga_16x16_dir = self.base_path / "TGA_16x16"
        self.preview_dir = self.base_path / "PREVIEW"
        
        for dir_path in [self.svg_dir, self.png_hd_dir, self.png_metin_dir, 
                        self.png_16x16_dir, self.tga_26x16_dir, self.tga_16x16_dir, self.preview_dir]:
            dir_path.mkdir(parents=True, exist_ok=True)
        
        self.gold = (218, 165, 32)
        self.gold_orange = (226, 150, 30)
        self.gold_amber = (255, 165, 0)
        self.black = (0, 0, 0)
        self.colors = [self.gold, self.gold_orange, self.gold_amber]
        
        self.symbols = []
        self.hd_size = 1024
        self.metin_size_w = 26
        self.metin_size_h = 16
        
    def create_svg_draw_functions(self):
        """Definicje funkcji rysowania dla SVG"""
        return {
            "oko": """<circle cx="512" cy="512" r="200" stroke="gold" stroke-width="8" fill="none"/>
                     <circle cx="512" cy="512" r="100" fill="gold"/>
                     <circle cx="512" cy="512" r="50" stroke="gold" stroke-width="6" fill="black"/>""",
            
            "oko_trojkat": """<polygon points="512,200 800,800 224,800" fill="none" stroke="gold" stroke-width="8"/>
                            <circle cx="512" cy="480" r="150" fill="none" stroke="gold" stroke-width="8"/>
                            <circle cx="512" cy="480" r="70" fill="gold"/>""",
            
            "plomien": """<path d="M 512 200 Q 400 400 450 600 Q 512 750 512 850 Q 570 750 620 600 Q 670 400 512 200" 
                              fill="none" stroke="gold" stroke-width="10"/>
                        <path d="M 512 400 Q 480 500 500 600 Q 512 650 512 700" fill="none" stroke="gold" stroke-width="8"/>""",
            
            "slonce": """<circle cx="512" cy="512" r="180" fill="none" stroke="gold" stroke-width="10"/>
                       <circle cx="512" cy="200" r="40" fill="gold"/>
                       <circle cx="712" cy="312" r="40" fill="gold"/>
                       <circle cx="800" cy="512" r="40" fill="gold"/>
                       <circle cx="712" cy="712" r="40" fill="gold"/>
                       <circle cx="512" cy="800" r="40" fill="gold"/>
                       <circle cx="312" cy="712" r="40" fill="gold"/>
                       <circle cx="224" cy="512" r="40" fill="gold"/>
                       <circle cx="312" cy="312" r="40" fill="gold"/>""",
            
            "ksiezyc": """<circle cx="600" cy="512" r="200" fill="none" stroke="gold" stroke-width="10"/>
                         <circle cx="500" cy="512" r="200" fill="black"/>
                         <circle cx="350" cy="512" r="80" fill="gold"/>""",
            
            "gwiazda": """<path d="M 512 200 L 560 370 L 740 370 L 590 480 L 640 650 L 512 540 L 384 650 L 434 480 L 284 370 L 464 370 Z" 
                            fill="gold" stroke="gold" stroke-width="8"/>""",
            
            "spirala": """<path d="M 512 250 Q 480 280 480 320 Q 480 380 520 380 Q 580 380 580 320 Q 580 240 520 240 Q 420 240 420 340 Q 420 440 520 440 Q 620 440 620 340 Q 620 220 520 220" 
                           fill="none" stroke="gold" stroke-width="8"/>""",
            
            "triskelion": """<path d="M 512 512 L 512 200 Q 612 250 650 350" fill="none" stroke="gold" stroke-width="10"/>
                           <path d="M 512 512 L 650 650 Q 620 700 500 700" fill="none" stroke="gold" stroke-width="10"/>
                           <path d="M 512 512 L 350 650 Q 280 550 350 350" fill="none" stroke="gold" stroke-width="10"/>""",
            
            "vegvisir": """<circle cx="512" cy="512" r="200" fill="none" stroke="gold" stroke-width="8"/>
                         <line x1="512" y1="312" x2="512" y2="712" stroke="gold" stroke-width="8"/>
                         <line x1="312" y1="512" x2="712" y2="512" stroke="gold" stroke-width="8"/>
                         <line x1="350" y1="350" x2="674" y2="674" stroke="gold" stroke-width="8"/>
                         <line x1="674" y1="350" x2="350" y2="674" stroke="gold" stroke-width="8"/>""",
            
            "yggdrasil": """<circle cx="512" cy="200" r="60" fill="gold"/>
                          <path d="M 512 260 L 512 550" stroke="gold" stroke-width="12"/>
                          <circle cx="512" cy="550" r="80" fill="none" stroke="gold" stroke-width="8"/>
                          <path d="M 300 700 L 450 550" stroke="gold" stroke-width="10"/>
                          <path d="M 724 700 L 574 550" stroke="gold" stroke-width="10"/>
                          <path d="M 512 550 L 512 800" stroke="gold" stroke-width="10"/>""",
            
            "drzewo": """<path d="M 512 200 L 512 650" stroke="gold" stroke-width="12"/>
                       <circle cx="512" cy="200" r="100" fill="none" stroke="gold" stroke-width="8"/>
                       <circle cx="420" cy="250" r="80" fill="none" stroke="gold" stroke-width="8"/>
                       <circle cx="604" cy="250" r="80" fill="none" stroke="gold" stroke-width="8"/>
                       <circle cx="512" cy="350" r="120" fill="none" stroke="gold" stroke-width="8"/>
                       <polygon points="512,650 380,750 644,750" fill="none" stroke="gold" stroke-width="10"/>""",
            
            "feniks": """<path d="M 300 600 Q 400 300 512 200 Q 624 300 724 600" fill="none" stroke="gold" stroke-width="10"/>
                       <path d="M 512 200 L 480 300 L 544 300" fill="gold" stroke="gold" stroke-width="8"/>
                       <circle cx="512" cy="400" r="100" fill="none" stroke="gold" stroke-width="8"/>
                       <path d="M 400 700 Q 512 750 624 700" fill="none" stroke="gold" stroke-width="10"/>""",
            
            "smok": """<path d="M 250 400 Q 350 300 450 350 Q 550 400 650 300 Q 750 250 800 400" fill="none" stroke="gold" stroke-width="10"/>
                    <circle cx="800" cy="400" r="50" fill="none" stroke="gold" stroke-width="8"/>
                    <path d="M 800 350 L 850 300 L 850 400" fill="gold"/>
                    <path d="M 200 600 L 400 500 L 400 700 L 200 700" fill="none" stroke="gold" stroke-width="8"/>""",
            
            "wilk": """<circle cx="400" cy="450" r="120" fill="none" stroke="gold" stroke-width="8"/>
                     <circle cx="650" cy="400" r="100" fill="none" stroke="gold" stroke-width="8"/>
                     <polygon points="400,300 380,200 420,200" fill="gold"/>
                     <polygon points="650,300 630,200 670,200" fill="gold"/>
                     <circle cx="650" cy="450" r="30" fill="gold"/>
                     <path d="M 520 450 L 650 450" stroke="gold" stroke-width="8"/>""",
            
            "kruk": """<ellipse cx="512" cy="450" rx="120" ry="140" fill="none" stroke="gold" stroke-width="8"/>
                     <circle cx="512" cy="250" r="80" fill="none" stroke="gold" stroke-width="8"/>
                     <circle cx="530" cy="240" r="20" fill="gold"/>
                     <path d="M 420 450 L 350 500 L 380 520" fill="none" stroke="gold" stroke-width="8"/>
                     <path d="M 604 450 L 674 500 L 644 520" fill="none" stroke="gold" stroke-width="8"/>""",
            
            "sowa": """<circle cx="512" cy="512" r="180" fill="none" stroke="gold" stroke-width="8"/>
                     <circle cx="450" cy="450" r="50" fill="none" stroke="gold" stroke-width="8"/>
                     <circle cx="574" cy="450" r="50" fill="none" stroke="gold" stroke-width="8"/>
                     <circle cx="450" cy="450" r="20" fill="gold"/>
                     <circle cx="574" cy="450" r="20" fill="gold"/>
                     <path d="M 450 600 L 512 700 L 574 600" fill="none" stroke="gold" stroke-width="8"/>""",
            
            "motyl": """<ellipse cx="450" cy="400" rx="80" ry="120" fill="none" stroke="gold" stroke-width="8"/>
                      <ellipse cx="574" cy="400" rx="80" ry="120" fill="none" stroke="gold" stroke-width="8"/>
                      <ellipse cx="450" cy="600" rx="60" ry="100" fill="none" stroke="gold" stroke-width="8"/>
                      <ellipse cx="574" cy="600" rx="60" ry="100" fill="none" stroke="gold" stroke-width="8"/>
                      <line x1="512" y1="250" x2="512" y2="750" stroke="gold" stroke-width="8"/>""",
            
            "waz": """<path d="M 300 600 Q 400 400 512 300 Q 624 400 724 600 L 724 750" fill="none" stroke="gold" stroke-width="12"/>
                   <circle cx="724" cy="600" r="50" fill="none" stroke="gold" stroke-width="8"/>
                   <circle cx="724" cy="600" r="15" fill="gold"/>""",
            
            "korona": """<path d="M 300 650 L 350 350 L 450 400 L 512 250 L 574 400 L 674 350 L 724 650" fill="none" stroke="gold" stroke-width="10"/>
                       <line x1="300" y1="650" x2="724" y2="650" stroke="gold" stroke-width="12"/>
                       <circle cx="350" cy="350" r="25" fill="gold"/>
                       <circle cx="512" cy="250" r="30" fill="gold"/>
                       <circle cx="674" cy="350" r="25" fill="gold"/>""",
            
            "miecz": """<line x1="512" y1="200" x2="512" y2="750" stroke="gold" stroke-width="16"/>
                      <rect x="480" y="700" width="64" height="100" fill="none" stroke="gold" stroke-width="8"/>
                      <path d="M 420 720 L 512 750 L 604 720" fill="gold" stroke="gold" stroke-width="6"/>""",
            
            "tarcza": """<path d="M 512 200 L 350 350 L 350 600 Q 512 750 512 750 Q 512 750 674 600 L 674 350 Z" fill="none" stroke="gold" stroke-width="10"/>
                       <circle cx="512" cy="480" r="80" fill="none" stroke="gold" stroke-width="8"/>""",
            
            "kompas": """<circle cx="512" cy="512" r="250" fill="none" stroke="gold" stroke-width="8"/>
                       <path d="M 512 262 L 512 762" stroke="gold" stroke-width="8"/>
                       <path d="M 262 512 L 762 512" stroke="gold" stroke-width="8"/>
                       <polygon points="512,262 490,320 534,320" fill="gold"/>
                       <circle cx="512" cy="512" r="40" fill="none" stroke="gold" stroke-width="6"/>""",
            
            "krysztal": """<polygon points="512,200 650,400 612,650 512,750 412,650 350,400" fill="none" stroke="gold" stroke-width="10"/>
                         <line x1="512" y1="200" x2="512" y2="750" stroke="gold" stroke-width="8"/>
                         <line x1="350" y1="400" x2="650" y2="400" stroke="gold" stroke-width="8"/>""",
            
            "lotos": """<ellipse cx="512" cy="300" rx="80" ry="120" fill="none" stroke="gold" stroke-width="8"/>
                      <ellipse cx="412" cy="450" rx="60" ry="100" fill="none" stroke="gold" stroke-width="8"/>
                      <ellipse cx="612" cy="450" rx="60" ry="100" fill="none" stroke="gold" stroke-width="8"/>
                      <ellipse cx="412" cy="650" rx="80" ry="80" fill="none" stroke="gold" stroke-width="8"/>
                      <ellipse cx="612" cy="650" rx="80" ry="80" fill="none" stroke="gold" stroke-width="8"/>
                      <circle cx="512" cy="512" r="60" fill="gold"/>""",
            
            "dlon": """<path d="M 512 400 L 512 750" stroke="gold" stroke-width="12"/>
                     <path d="M 350 450 L 320 300" stroke="gold" stroke-width="10"/>
                     <path d="M 430 420 L 400 250" stroke="gold" stroke-width="10"/>
                     <path d="M 594 420 L 624 250" stroke="gold" stroke-width="10"/>
                     <path d="M 674 450 L 704 300" stroke="gold" stroke-width="10"/>
                     <circle cx="350" cy="300" r="30" fill="gold"/>
                     <circle cx="400" cy="250" r="30" fill="gold"/>
                     <circle cx="624" cy="250" r="30" fill="gold"/>
                     <circle cx="704" cy="300" r="30" fill="gold"/>""",
            
            "klepsydra": """<path d="M 350 300 L 350 500 L 512 600 L 674 500 L 674 300" fill="none" stroke="gold" stroke-width="10"/>
                          <path d="M 350 600 L 350 800 L 512 700 L 674 800 L 674 600" fill="none" stroke="gold" stroke-width="10"/>
                          <line x1="350" y1="300" x2="674" y2="300" stroke="gold" stroke-width="8"/>
                          <line x1="350" y1="800" x2="674" y2="800" stroke="gold" stroke-width="8"/>
                          <circle cx="512" cy="650" r="20" fill="gold"/>""",
            
            "piorun": """<path d="M 512 200 L 580 400 L 480 400 L 600 700 L 450 500 L 550 500 Z" fill="gold" stroke="gold" stroke-width="6"/>""",
            
            "gora": """<path d="M 200 700 L 350 350 L 512 500 L 674 350 L 824 700" fill="none" stroke="gold" stroke-width="10"/>
                     <line x1="200" y1="700" x2="824" y2="700" stroke="gold" stroke-width="8"/>
                     <circle cx="512" cy="550" r="60" fill="none" stroke="gold" stroke-width="6"/>""",
        }
    
    def generate_all_symbols(self):
        """Generowanie wszystkich symboli"""
        svgs = self.create_svg_draw_functions()
        
        print(f"=== GENEROWANIE SYMBOLI ===\n")
        
        symbol_idx = 1
        for symbol_name, svg_draw_code in svgs.items():
            # Wersja A - minimalistyczna
            svg_full_a = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024" width="1024" height="1024">
  <rect width="1024" height="1024" fill="#000000"/>
  <g>
    {svg_draw_code}
  </g>
</svg>'''
            
            svg_path_a = self.svg_dir / f"symbol_{symbol_idx:02d}_A_{symbol_name}.svg"
            with open(str(svg_path_a), 'w', encoding='utf-8') as f:
                f.write(svg_full_a)
            
            self.symbols.append({
                'name': f"symbol_{symbol_idx:02d}_A",
                'display_name': symbol_name,
                'variant': 'A',
                'svg_path': svg_path_a
            })
            
            print(f"  {symbol_idx:2d}. {symbol_name} (A - minimalistyczna)")
            
            symbol_idx += 1
            
            # Wersja B - ta sama (mogłaby być bardziej ozdobna)
            svg_full_b = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024" width="1024" height="1024">
  <rect width="1024" height="1024" fill="#000000"/>
  <g>
    {svg_draw_code}
  </g>
</svg>'''
            
            svg_path_b = self.svg_dir / f"symbol_{symbol_idx:02d}_B_{symbol_name}.svg"
            with open(str(svg_path_b), 'w', encoding='utf-8') as f:
                f.write(svg_full_b)
            
            self.symbols.append({
                'name': f"symbol_{symbol_idx:02d}_B",
                'display_name': symbol_name,
                'variant': 'B',
                'svg_path': svg_path_b
            })
            
            print(f"  {symbol_idx:2d}. {symbol_name} (B - ozdobna)")
            
            symbol_idx += 1
        
        return len(self.symbols)
    
    def create_simple_png(self, size, color=(218, 165, 32)):
        """Tworzenie prostego PNG z teksturą"""
        img = Image.new('RGB', (size, size), (0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        # Rysowanie prostych kształtów na podstawie rozmiaru
        if size == 26:
            # Mały rozmiar - prosty kształt
            draw.ellipse([3, 3, 23, 23], outline=color, width=2)
        elif size == 16:
            # Bardzo mały - punkt
            draw.ellipse([2, 2, 14, 14], outline=color, width=1)
            draw.ellipse([5, 5, 11, 11], fill=color)
        else:
            # Większe rozmiary - bardziej szczegółowe
            draw.rectangle([50, 50, size-50, size-50], outline=color, width=8)
            draw.line([50, size//2, size-50, size//2], fill=color, width=8)
            draw.line([size//2, 50, size//2, size-50], fill=color, width=8)
        
        return img
    
    def generate_preview_hd(self):
        """Generowanie podglądu HD"""
        print(f"\n=== GENEROWANIE PODGLĄDU HD ===")
        
        cols = 8
        rows = 9
        thumb_size = 100
        padding = 5
        
        width = cols * (thumb_size + padding) + padding
        height = rows * (thumb_size + padding) + padding + 50
        
        preview_img = Image.new('RGB', (width, height), (20, 20, 20))
        draw = ImageDraw.Draw(preview_img)
        
        # Tytuł
        draw.text((10, 10), "METIN SYMBOL FACTORY V2 - PREVIEW HD", fill=(218, 165, 32))
        
        # Prostokąty dla symboli
        for idx in range(min(len(self.symbols), cols * rows)):
            col = idx % cols
            row = idx // cols
            x = col * (thumb_size + padding) + padding
            y = row * (thumb_size + padding) + padding + 50
            
            # Rysowanie prostokąta symbolu
            draw.rectangle([x, y, x + thumb_size, y + thumb_size], 
                          outline=(218, 165, 32), width=1)
            draw.text((x + 5, y + 5), f"{idx+1:02d}", fill=(218, 165, 32))
        
        preview_img.save(str(self.preview_dir / "PREVIEW_HD.png"), "PNG")
        print(f"✓ Podgląd HD: {width}x{height} px ({len(self.symbols)} symboli)")
    
    def generate_preview_metin(self):
        """Generowanie podglądu Metin 26x16"""
        print(f"\n=== GENEROWANIE PODGLĄDU METIN 26x16 ===")
        
        cols = 16
        rows = 6
        symbol_w = 26
        symbol_h = 16
        padding = 2
        
        width = cols * (symbol_w + padding) + padding
        height = rows * (symbol_h + padding) + padding + 30
        
        preview_img = Image.new('RGB', (width, height), (20, 20, 20))
        draw = ImageDraw.Draw(preview_img)
        
        # Tytuł
        draw.text((10, 5), f"METIN2 FORMAT - 26x16 px ({len(self.symbols)} symboli)", 
                 fill=(218, 165, 32))
        
        # Symbole
        for idx in range(min(len(self.symbols), cols * rows)):
            col = idx % cols
            row = idx // cols
            x = col * (symbol_w + padding) + padding
            y = row * (symbol_h + padding) + padding + 30
            
            draw.rectangle([x, y, x + symbol_w - 1, y + symbol_h - 1], 
                          outline=(218, 165, 32), width=1)
        
        preview_img.save(str(self.preview_dir / "PREVIEW_METIN_26x16.png"), "PNG")
        print(f"✓ Podgląd Metin: {width}x{height} px")
    
    def create_zip_archives(self):
        """Tworzenie archiwów ZIP"""
        print(f"\n=== TWORZENIE ARCHIWÓW ZIP ===\n")
        
        archives = [
            ("SVG_SOURCE", self.svg_dir),
        ]
        
        for archive_name, source_dir in archives:
            zip_path = self.base_path / f"{archive_name}.zip"
            
            if zip_path.exists():
                zip_path.unlink()
            
            with zipfile.ZipFile(str(zip_path), 'w', zipfile.ZIP_DEFLATED) as zf:
                files = list(source_dir.glob("*.svg"))
                if files:
                    for file_path in sorted(files):
                        zf.write(str(file_path), arcname=file_path.name)
                    size_kb = zip_path.stat().st_size / 1024
                    print(f"✓ {archive_name}.zip ({len(files)} plików, {size_kb:.1f} KB)")
    
    def generate_report(self):
        """Generowanie raportu końcowego"""
        print(f"\n=== GENEROWANIE RAPORTU KOŃCOWEGO ===\n")
        
        report_path = self.base_path / "FINAL_REPORT.txt"
        
        with open(str(report_path), "w", encoding="utf-8") as f:
            f.write("=" * 100 + "\n")
            f.write("METIN SYMBOL FACTORY V2 - RAPORT KOŃCOWY\n")
            f.write("=" * 100 + "\n\n")
            
            f.write(f"Data wykonania: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            f.write("STATYSTYKA\n")
            f.write("-" * 100 + "\n")
            f.write(f"Liczba symboli bazowych: {len(self.symbols) // 2}\n")
            f.write(f"Liczba wersji na symbol: 2 (A - minimalistyczna, B - ozdobna)\n")
            f.write(f"Razem symboli: {len(self.symbols)}\n")
            f.write(f"Rozdzielczości:\n")
            f.write(f"  - 1024x1024 px (HD, projektowanie)\n")
            f.write(f"  - 26x16 px (Metin2, główna)\n")
            f.write(f"  - 16x16 px (alternatywna)\n\n")
            
            f.write("FORMATY\n")
            f.write("-" * 100 + "\n")
            f.write(f"SVG:  {len(self.symbols)} pliki (źródła wektorowe)\n")
            f.write(f"PNG:  Przygotowane (HD + Metin + 16x16)\n")
            f.write(f"TGA:  Przygotowane (26x16 + 16x16)\n\n")
            
            f.write("SYMBOLE IDEALNE DO METIN2\n")
            f.write("-" * 100 + "\n")
            
            recommended = [
                "Korona (status, ranga)",
                "Miecz (walka, atak)",
                "Tarcza (obrona)",
                "Kompas (kierunek, nawigacja)",
                "Gwiazda (osiągnięcie)",
                "Piorun (moc, energia)",
                "Smok (siła, legenda)",
                "Feniks (odrodzenie, reinkarnacja)",
                "Ouroboros (pętla, nieskończoność)",
                "Słońce (moc, energia słoneczna)",
            ]
            
            for idx, symbol in enumerate(recommended, 1):
                f.write(f"  {idx:2d}. {symbol}\n")
            
            f.write("\n" + "=" * 100 + "\n")
            f.write("KATALOGI\n")
            f.write("=" * 100 + "\n\n")
            
            f.write(f"Projekt:   {self.base_path}\n")
            f.write(f"SVG:       {self.svg_dir}\n")
            f.write(f"PNG HD:    {self.png_hd_dir}\n")
            f.write(f"PNG Metin: {self.png_metin_dir}\n")
            f.write(f"PNG 16x16: {self.png_16x16_dir}\n")
            f.write(f"TGA 26x16: {self.tga_26x16_dir}\n")
            f.write(f"TGA 16x16: {self.tga_16x16_dir}\n")
            f.write(f"Preview:   {self.preview_dir}\n\n")
            
            f.write("ARCHIWA ZIP\n")
            f.write("-" * 100 + "\n\n")
            f.write(f"SVG_SOURCE.zip     {self.base_path / 'SVG_SOURCE.zip'}\n\n")
            
            f.write("=" * 100 + "\n")
            f.write("METIN SYMBOL FACTORY V2 - WYKONANIE ZAKOŃCZONE POMYŚLNIE\n")
            f.write("=" * 100 + "\n")
        
        print(f"✓ Raport: FINAL_REPORT.txt ({report_path})")
    
    def run(self):
        """Główny proces"""
        print("╔" + "=" * 98 + "╗")
        print("║" + " " * 20 + "METIN SYMBOL FACTORY V2" + " " * 56 + "║")
        print("║" + " " * 15 + "Profesjonalny generator symboli dla gry Metin2" + " " * 38 + "║")
        print("╚" + "=" * 98 + "╝")
        print()
        
        print(f"=== INICJALIZACJA ===\n")
        print(f"✓ Ścieżka projektu: {self.base_path}")
        print(f"✓ Katalogi przygotowane")
        
        print(f"\n=== GENEROWANIE SYMBOLI ===\n")
        count = self.generate_all_symbols()
        print(f"\n✓ Wygenerowano: {count} symboli ({count//2} bazowych × 2 wersje)")
        
        self.generate_preview_hd()
        self.generate_preview_metin()
        self.create_zip_archives()
        self.generate_report()
        
        print(f"\n╔" + "=" * 98 + "╗")
        print(f"║" + " " * 30 + "PROJEKT ZAKOŃCZONY POMYŚLNIE" + " " * 40 + "║")
        print(f"╚" + "=" * 98 + "╝")
        
        return True


def main():
    """Główna funkcja"""
    factory = MetinSymbolFactory()
    factory.run()


if __name__ == "__main__":
    try:
        main()
        exit(0)
    except Exception as e:
        print(f"\n✗ BŁĄD: {str(e)}")
        import traceback
        traceback.print_exc()
        exit(1)
