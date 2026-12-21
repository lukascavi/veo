# Render-Durchsatz auf dem Desktop (Wegwerf-Branch, nie mergen)

Ticket: Wie schnell rendert der Desktop einen 4K-Clip des Referenz-Rigs? (lukascavi/veo#12)

## Aufbau
- Desktop: GTX 1070 mit 8 GB (Treiber 560.94), i5-4460 (4 Kerne), 7,9 GB RAM (davon 3,7 GB frei im Leerlauf), Blender 5.3.1 mit Vulkan-Backend, gestartet per SSH (`blender -b`). Kein Umweg über die Desktop-Sitzung nötig.
- Szene `abstoss_433_vs_442raute.blend` (22 Spieler, Ball, Umland), dazu 23 Zusatzfiguren als Kopien (Schiri, 2 Linienrichter, 20 Randpersonen) = 45 Figuren.
- Referenz-Rig aus `prototype/referenz-rig` (`variante_3x_rollei.json`): 3 Kameras, Rollei-Profil als Blender-Fisheye-Polynom, Stativ mit Beinen und Schiene.
- Eevee mit den Einstellungen der .blend (TAA 32, Schatten an, Raytracing aus), PNG 8 bit. Frames 100–105 je Kamera.
- `run.ps1` misst Prozess-RAM (Peak Working Set, Private Bytes), freien System-RAM und VRAM (nvidia-smi, alle 0,5 s).

## Ergebnis (Sekunden pro Kamera-Frame, Median ohne ersten Frame)

| Lauf | Auflösung | Samples | Bewegungsunschärfe | Rendern | PNG schreiben | Summe | 2,5-s-Clip (225 Kamera-Frames) | Clips/24 h |
|---|---|---|---|---|---|---|---|---|
| k4_s32 | 3840×2160 | 32 | aus | 6,7 | 0,9 | 7,6 | 29 min | ~50 |
| k4_s32_mb | 3840×2160 | 32 | an | 7,0 | 0,9 | 7,9 | 30 min | ~48 |
| k4_s16 | 3840×2160 | 16 | aus | 3,6 | 0,9 | 4,5 | 17 min | ~85 |
| k27_s32 | 2704×1520 | 32 | aus | 4,0 | 0,45 | 4,5 | 17 min | ~85 |
| hd_s32 | 1920×1080 | 32 | aus | 2,8 | 0,23 | 3,0 | 11 min | ~125 |

- Erster Frame eines Laufs +0,7 s (Shader), Start und Laden der .blend < 1 s.
- Renderzeit bei 4K etwa 0,19 s pro Sample + 0,45 s fix. Der Fixanteil (Szenenauswertung, 45 Figuren) dominiert bei 1080p.
- Speicher: Peak bei 4K 3,6 GB Private Bytes (1,1 GB Working Set), freier System-RAM fiel nie unter 2,7 GB. VRAM-Peak 3,3 GB von 8 GB (Leerlauf 0,7 GB). 2.7K/1080p: 2,6/2,4 GB RAM, 2,3/2,2 GB VRAM. Kein Engpass.
- GPU-Auslastung im Mittel 64–80 %. PNG schreiben läuft auf der CPU nacheinander, ließe sich parallel zum nächsten Frame erledigen.
- Speicherbedarf: 4K-PNG ~6,6 MB je Kamera-Frame, also ~1,5 GB pro Clip als Einzelbilder. F: (671 GB frei) fasst damit ~450 Clips als PNG, als Video (CRF 20) ein Vielfaches.
- Nicht gemessen: Video-Encoding, Ground-Truth- und 2D-Label-Export pro Clip, Flutlicht (mehr Lichtquellen mit Schatten).

## Nebenbefund: Polynom-Fit des Rollei-Profils
`fitcheck.py`: Der gewichtete Fit aus `rig_in_blender.py` weicht im Bild um 0,3–2,6 px ab (r = 200 px: 2,6 px; r = 1127 px, oberer Rand: 2,0 px) und am Ende des gültigen Profils (r = 1883 px, θ = 55°) um 17 px. Das Gyroflow-Profil flacht ab 55° ab, deshalb bleiben die Bildecken (r bis 2272 px) im Render schwarz. Das Ziel < 0,5 px aus #9 wird damit nicht erreicht.
