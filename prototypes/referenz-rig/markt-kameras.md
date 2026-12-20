# Marktrecherche: Action-Cam für Multi-Kamera-Rig (Fußballfeld) – Stand 21.12.2026

**Ziel:** ≤ 80 € neu, wasserdicht (Gehäuse ok), Weitwinkel, 4K, > 90 min Daueraufnahme (Akku oder USB-Powerbank bei Record-while-charging), Gyroflow-Profil (DB oder Selbstkalibrierung), GoPro-Mount / 1/4".

**Geometrie (Kamera 5 m hinter Seitenlinie, Mittellinie, 5 m hoch):** Gegenseite Mitte ≈ 73 m, ferne Eckfahnen ≈ 90 m, nahe Eckfahnen ≈ 53 m; das Feld spannt horizontal ≈ 169° auf. Bei 4K und ~100° HFOV (fx ≈ 2100 px) deckt 1 px in 80 m Entfernung ≈ 3,8 cm ab (Bildmitte; zum Rand hin wegen Fisheye schlechter). Bei interpoliertem 4K aus ~2,7K-Sensordaten liegt die echte Auflösung bei ≈ 5,5 cm/px, bei 1440p-Sensoren (SJ4000 Air) bei ≈ 7 cm/px. **Echte Sensorauflösung schlägt also jede andere Eigenschaft.**

> **Datenlage:** Amazon.de, idealo und geizhals haben automatisierte Abrufe zum Teil blockiert. Die Preise stammen deshalb aus idealo/Check24-Suchseiten, testberichte.de, eBay.de und Herstellershops. Vor dem Kauf bitte auf Amazon.de gegenprüfen. „Unbestätigt“ heißt: nur eine schwache Quelle.

---

## 1. Kerntabelle

| Modell | Preis neu (Quelle) | Sensor / SoC | Echte Auflösung | Laufzeit / USB-Betrieb | Gyroflow-DB (16:9) | Bewertung |
|---|---|---|---|---|---|---|
| **Rollei Actioncam 9s Plus** | ≈ 77–95 € (Joybuy 76,58 €; geizhals-Ø ≈ 95 €) | Sony IMX278 13 MP (unbestätigt) | vermutlich **nativ 4K** (test.de: UHD-Schärfe „gut“) | **114 min UHD gemessen auf Akku** (test.de), 1000 mAh; USB-Betrieb unbekannt | `Other/Rollei_9s Plus_2.75 mm 2.8__4k_16by9_3840x2160-60.00fps.json` (RMS 1,16); 2.7K-Profil vorhanden, aber **defekt** (fx negativ) | **Top-Kandidat** |
| **Lamax X5.2** | 78,90 € (Galaxus); auch Amazon.de B0DH562WWR | 8,29-MP-Sensor, Modell unbekannt | Hersteller wirbt mit „real 4K30“ (Lamax kennzeichnet sonst „interpolated“ ausdrücklich) | 1200 mAh, 135 min 1080p (Alza); USB-C; Record-while-charging **unbekannt** | **kein Profil** (nur X9.1/X9.2/X8) → selbst kalibrieren | **Top-Kandidat**, ungetestet |
| **AKASO EK7000 Pro** | 79 € (Bundle) / 89,99 € (idealo); Jan. 2025 71,99 € bei Amazon | OV4689 (4 MP) + iCatch SPCA6350 (Plattform, unbestätigt für Pro) | **4K hochskaliert**, echt ≈ 2688×1520 | 2× 1050 mAh, ≈ 90 min 1080p; AKASO-FAQ: Powerbank 5V/2A während Aufnahme ok; Loop 1/3/5 min | `AKASO/AKASO_EK7000pro_170__4k_16by9_3840x2160-30.00fps.json` (RMS 1,02); 1080p-Profil | Budget-Fallback (2.7K nutzen) |
| **AKASO EK7000** | ab 50 € (idealo/Check24), 4K30-Variante 75,99 € | OV4689 + SPCA6350 | **4K hochskaliert** (25 fps, MJPEG), echt 2.7K | 90 min/Akku; Loop nicht in 2.7K/4K, Split bei 4 GB; ein Bericht über Einfrieren in 4K | nur 1080p-Profile (3×) | Billig, aber schwach |
| SJCAM SJ4000 Air | 44,99 € (SJCAM eBay-Shop) | GalaxyCore GC4653 (4 MP, 2560×1440) + Allwinner V3 | **4K interpoliert (2880×2160)**, echt ≈ 1440p | 900 mAh; Car-Mode, USB-Betrieb undokumentiert | `SJCAM/SJCAM_4000 AIR_Wide__4k_…30.01fps.json`, `SJCAM/SJCAM_SJ4000 Air___2.5k_…2688x1520-30.02fps.json` | Zu wenig echte Auflösung |
| SJCAM C300 | ≈ 89 € Amazon.de (Pocket 65,99 €) | 1/2.8" Sony (IMX355 + NT96660?, unbestätigt) | 4K wahrscheinlich hochskaliert (kein Mehrdetail ggü. 2K, smartzone) | **> 5 h mit 2800-mAh-Modul gemessen** | viele 2.5K-Profile (2560×1440), kein 4K-16:9 | Laufzeit top, Auflösung nicht |
| AKASO V50 X | ab 110,49 € (idealo) | HiSilicon Hi3559V200 + Sony IMX458 13 MP | wahrscheinlich **nativ 4K30** | 1350 mAh ≈ 60 min 4K; Driving Mode nur in alter FW (V1.3) | 2× 4K (RMS 1,6/2,1 = schwach), 2.7K, 2K | Über Budget, sonst gut |
| AKASO Brave 4 Pro | ab 114,99 € | Allwinner V316 + IMX386 (unbestätigt) | wahrscheinlich nativ 4K30 | 1350 mAh, 110 min 4K lt. Manual; **Driving Mode** (Daueraufnahme an Strom) | kein Profil (nur „Brave 4 4k“ in 1080p) | Über Budget |
| Apeman A100 (Trawo) / Crosstour CT9500 | nur gebraucht/Restposten (≈ 59 € privat eBay) | Hi3559V200 + IMX458 (Forum-Teardown) | nativ 4K30/50 | 1350 mAh ≈ 30–60 min; USB-Betrieb unbekannt; Hitze bekannt | A100: 2.7K + 1080p; CT9500: keins | Nicht mehr neu erhältlich |
| Campark V40 | ausverkauft (Campark 89 $) | „Sony“, unbekannt | nativ 4K30 behauptet | 2× 1350 mAh; Manual: an USB weiter nutzbar (unbestätigt) | keins (nur X30/X40) | Nicht erhältlich |
| Xiaomi YI 4K | nur gebraucht | Ambarella A9SE75 + IMX377 | **nativ 4K30** | 1400 mAh ≈ 72 min; nimmt an USB auf, ein Bericht über Abbruch nach 60–90 min | viele 4K-/2.7K-Profile, z. B. `Xiaomi/Xiaomi_Yi 4k___4k_16by9_3840x2160-29.97fps.json` (RMS 0,54) | Bestes Profil, aber nur gebraucht |
| GoPro HERO8 Black (gebraucht) | ≈ 96–184 € (MPB), 129–165 € (eBay.de) | GP1 + IMX677-Klasse | nativ 4K60 | Aufnahme an USB-C laut Manual; Akku muss drin bleiben; Hitze bei 4K | sehr viele Profile | Über 80 € |

**Ausgeschieden:** Jadfezy K-06 (nur 1080p), Apeman A80 (Novatek 96660 + IMX078, „4K24“ interpoliert), Campark X20, Crosstour CT9000, Apeman A79 (vermutlich interpoliert / kaum erhältlich), YI Lite (4K nur 15–20 fps, IMX206), AKASO Brave 4 (Altversion nicht nativ, 90–100 €), Brave 7 LE (≥ 153 €), V50 Elite (≥ 140 €), SJ8 Pro / SJ10 Pro / SJ11 (nativ, aber ≥ 145 €), Wolfang/Apexcam/Surfola/Dragon Touch (Reviews: 4K ohne Detail, kein Sensor bekannt), Victure AC920 / Apeman A87 / Campark X30 / Crosstour CT9900 (4K60-Werbung ohne Sensorbeleg, praktisch nicht mehr neu erhältlich).

---

## 2. Empfehlung (Top 3)

**Kurz gesagt:** Natives 4K, sicher > 90 min und neu ≤ 80 € erfüllt kein Modell nachweislich. Am nächsten kommen:

1. **Rollei Actioncam 9s Plus.** Als einzige Kamera ≤ ~80 € ist sie unabhängig mit guter UHD-Schärfe getestet (Stiftung Warentest). Die Laufzeit von **114 min in UHD auf Akku** ist gemessen, die 90-min-Anforderung ist also ohne USB-Trick erfüllt. Ein 4K-Gyroflow-Profil liegt in der DB. Nachteile: Ohne Gehäuse undicht, also das Gehäuse verwenden. Die App ist datenschutzkritisch (für den Rig irrelevant, offline nutzen). Der Preis schwankt um 80–95 €. Ob die Laufzeit im geschlossenen Gehäuse bei Wärme hält, ist ungetestet.
2. **Lamax X5.2 (78,90 €).** Als einzige Kamera ≤ 80 € wird „real 4K“ vom Hersteller explizit beworben, und der 8,3-MP-Sensor passt genau zu 3840×2160. Die Laufzeit von 135 min (1080p) ist gut, für 4K wahrscheinlich ≥ 90 min (unbestätigt). Ein Gyroflow-Profil fehlt, Selbstkalibrierung ist nötig (Schachbrett, ~15 Bilder, in Gyroflow integriert). USB-Betrieb ist ungeklärt.
3. **AKASO EK7000 Pro (≈ 79 €) als Budget-Fallback.** Gyroflow-4K-Profil vorhanden, AKASO bestätigt Powerbank-Betrieb während der Aufnahme, Loop-/Split-Aufnahme, 40-m-Gehäuse, zwei Akkus. Der 4K-Modus ist aber hochskaliert, also **2.7K aufnehmen**: gleiche echte Detailauflösung, kleinere Dateien. Damit ist er klar schlechter als 1 und 2.

**Wenn das Budget auf ≈ 110 € steigen darf:** Die **AKASO V50 X** (Hi3559V200 + IMX458, wahrscheinlich nativ 4K30, 5 FOV-Stufen, H.265) ist der sicherste Native-4K-Kandidat. Ihre DB-Profile sind schwach (RMS 1,6–2,1), eine eigene Kalibrierung empfiehlt sich. Dafür ist sie bei Händlern verfügbar.

**Vor dem Serienkauf: ein Exemplar 1 und 2 mit Amazon-Rückgaberecht testen:**
- Mit ffprobe Auflösung und Bitrate prüfen.
- Auflösungstest in 4K gegen 2.7K: Siemensstern oder Schrift in 50–80 m Entfernung. Zeigt 4K kein Mehrdetail, ist es interpoliert.
- 100-min-Testaufnahme im geschlossenen Gehäuse, mit und ohne Powerbank. Dabei prüfen: Hört die Aufnahme bei einer Dateigrenze auf? Gibt es Lücken zwischen den Split-Dateien? Überhitzt die Kamera?
- Bei Rollei und Lamax prüfen, ob die Kamera bei angeschlossener Powerbank aufnimmt oder in den Lade-/Massenspeichermodus wechselt.

---

## 3. Details je Kriterium

### 3.1 Videomodi / FOV / Bitrate
- **Rollei 9s Plus:** 4K60/30, 2.7K, 1080p; 170°. Bitrate nicht ermittelt.
- **Lamax X5.2:** 4K30, 2.7K60, 1080p60, 720p120. Stabilisierung „MAXsmooth“. FOV-Stufen und Bitrate nicht ermittelt; das Manual-PDF war per Bot nicht abrufbar.
- **EK7000 Pro:** 4K25/30, 2.7K30, 1080p60. Winkel 170° bis 70° (Schmal = Digitalcrop). EIS.
- **EK7000:** 4K30/25, 2.7K30, 1080p60/30, 720p120. Kein FOV-Menü. ≈ 60 Mbit/s in 4K (schwache Quelle).
- **V50 X:** 4K30, 2.7K30, 2K60, 1080p90. FOV 170/140/110/90/70°. Verzeichnungskorrektur. H.264/H.265.
- **SJ4000 Air:** 4K30 (2880×2160 interpoliert), 2.7K30, 1080p60, 170°. Keine Korrektur.
- **SJCAM C300:** 4K30, 2K60, 1080p120. 154°. Verzeichnungskorrektur, 6-Achsen-EIS.
- **Hinweis für den Rig:** Verzeichnungskorrektur und EIS **ausschalten**, da Gyroflow mit dem Rohbild und einem passenden Profil arbeitet. Das schmalere FOV per Digitalcrop bringt bei hochskalierenden Kameras keine echte Auflösung.

### 3.2 Laufzeit / Daueraufnahme
- AKASO-Support (allgemein): Powerbank 5V/2A während der Aufnahme ist ok. Laufzeiten bei 1080p30: Brave 4 Pro / V50 X 120 min, EK7000 / EK7000 Pro 90 min. [AKASO Battery-FAQ](https://support.akasotech.com/hc/en-us/articles/41323137387801)
- Brave 4 Pro (V35AX) und V50 Elite haben einen **Driving Mode**: Sie nehmen automatisch auf, sobald Strom anliegt, mit Loop und Überschreiben. **Loop ausschalten bzw. auf „unbegrenzt“ stellen und große Karten verwenden**, sonst werden Spielminuten überschrieben.
- FAT32-Split bei 4 GB ist bei allen Billig-Cams üblich (≈ 8–10 min bei 60 Mbit/s). Mit H.265 bzw. niedriger Bitrate werden die Dateien länger. Wichtig ist, ob nahtlos weiter aufgenommen wird. Das ist für keinen Kandidaten belegt, also selbst testen.
- Überhitzung über 90 min: Für keinen Billigkandidaten gibt es eine Messung. Crosstour CT9500 / Apeman A100 sind als warm bekannt, GoPro HERO7/8 überhitzen in 4K nach 20–35 min.

### 3.3 Sync zwischen Kameras
- **Keine** der Kameras hat Timecode, Genlock oder eine Multi-Cam-App. Die Wi-Fi-Apps (DVKING, AKASO GO, SJCAM Zone, Rollei) verbinden immer nur eine Kamera.
- Laut AKASO kann eine **2,4-GHz-Fernbedienung mehrere EK7000 / EK7000 Pro / Brave 4 Pro gleichzeitig starten** ([EK7000](https://support.akasotech.com/hc/en-us/articles/8048931986585), [EK7000 Pro](https://support.akasotech.com/hc/en-us/articles/24666399101977), [Brave 4 Pro](https://support.akasotech.com/hc/en-us/articles/24970106262041)). Reichweite 10 m, nicht bei aktivem Wi-Fi. Auf einem Querbalken ist das praktikabel, liefert aber kein framegenaues Sync.
- **Fallback:** Audio-Klappe bzw. Pfiff zum Anpfiff plus Audio-Kreuzkorrelation. Feinsync danach per Gyro bzw. Bildinhalt.

### 3.4 Gyroflow Lens DB ([gyroflow/lens_profiles](https://github.com/gyroflow/lens_profiles), Stand letzter Commit 13.11.2026)
- Ordner im Repo-Root: `AKASO/`, `SJCAM/`, `apeman/`, `Xiaomi/`, `Eken/`, `ThiEYE/`, `GoPro/` u. a. **Campark, Crosstour, Rollei, Lamax, Wolfang** liegen in `Other/`. **Victure und Jadfezy** haben keine Profile.
- Alle Profile sind Community-Profile (`official: false`), meist mit 7–15 Kalibrierbildern. RMS < 1 ist gut, > 1,5 fraglich.
- Brennweite aus den Profilen (Bildmitte, 16:9-4K): EK7000 Pro fx ≈ 2155 px, V50 X 2181/2694, Rollei 9s Plus 2114, SJ4000 Air 2468 (hochskaliert), Yi 4K 1701 (sehr weit), Crosstour CT9000 2291, Campark X30 2131.
- Vollständige Ordnerlisten: siehe Anhang.

### 3.5 Gehäuse / Halterung / Gewicht / Probleme
- **Rollei 9s Plus:** 126 g. Montage von test.de mit „sehr gut“ bewertet. Body bei 10 m simuliert undicht, also Gehäuse nutzen. Gesamturteil test.de „mangelhaft“ wegen Dichtigkeit und App.
- **Lamax X5.2:** 40-m-Gehäuse, GoPro-Mount.
- **EK7000 Pro:** 40-m-Gehäuse, GoPro-Schnalle. Weich in 4K, Artefakte.
- **EK7000:** 30-m-Gehäuse. Kein EIS, schwach bei wenig Licht, FOV kleiner als die beworbenen 170°.
- **V50 X:** ≈ 80 g, 40-m-Gehäuse. Schwach bei wenig Licht (Flutlicht!).
- **SJ4000 Air:** 60 g, 30-m-Gehäuse.
- **SJCAM C300:** Body nicht wasserdicht, 30-m-Gehäuse dabei. GoPro- und 1/4"-Halter.
- **Allgemein:**
  - Rolling Shutter ist bei fester Montage unkritisch.
  - Dynamikumfang (Schatten der Tribüne gegen Sonne) ist bei allen Billig-Sensoren schwach. Kameras nicht gegen die Sonne ausrichten.
  - Fixfokus-M12-Linsen sind auf Unendlich meist ok, streuen aber je Exemplar. Jede Kamera einzeln prüfen.

### 3.6 Gebrauchte GoPro (eine Zeile)
HERO8 Black gebraucht ≈ 96–184 € (MPB), HERO7 Black ≈ 150–220 €. Beide liegen über 80 € und sind in 4K hitzeanfällig, dafür gibt es die beste Gyroflow-Unterstützung (Gyro-Metadaten im File). Nur sinnvoll, wenn das Budget steigt.

---

## 4. Quellen (Auswahl)
- Stiftung Warentest Rollei 9s Plus: https://www.test.de/Action-Cams-im-Test-1811933-detail/SW14110!SW14110-0010-00/
- testberichte.de Action-Cams unter 100 €: https://www.testberichte.de/foto-video-und-optik/3499/action-cams/action-cams-unter-100-euro.html
- Lamax X5.2: https://lamax-electronics.com/en-sk/products/lamax-x5-2 · digitec (8,29 MP): https://www.digitec.ch/en/s1/product/lamax-x52-lxcamx52nnnga-wi-fi-action-cameras-44726546 · Alza (Laufzeit): https://www.alza.cz/lamax-x5-2-d12249153.htm · Amazon.de: https://www.amazon.de/dp/B0DH562WWR
- AKASO-Preise idealo: https://www.idealo.de/preisvergleich/MainSearchProductCategory.html?q=akaso · Check24: https://preisvergleich.check24.de/ul/hersteller/akaso/
- EK7000 Fake-4K (OV4689/SPCA6350): https://drekitech.com/real-vs-fake-4k-part-3-spca6350-akaso-eken-etc/ · https://drekitech.com/akaso-ek7000-action-cam-review/
- EK7000 Pro interpoliert: https://hagensieker.com/2020/08/01/akaso-ek7000-pro-action-camera-mini-review/ · Manual: https://www.akasotech.com/usermanual/ek7000prov2.pdf · Preis 2025: https://www.pcgameshardware.de/Amazon-Firma-17639/News/Akaso-EK7000-Pro-Action-Cam-4K-Video-GoPro-Alternative-Sale-1463717/
- V50 X (Hi3559V200 + IMX458): https://actiongadgetsreviews.com/akaso-v50x-review · https://www.opinionesmalas.com/44854/ · Manual: https://www.akasotech.com/usermanual/v50x.pdf
- Brave 4 Pro Manual (Driving Mode): https://akasotech.com/imageApi/support/user_manual_pictures/Brave%204%20Pro%20V35AX/brave4pro(v35ax)_en.pdf
- SJ4000 Air (GC4653, interpoliert): https://elinz.com.au/buy/sjcam-sj4000-air-wifi-action-camera-waterproof-und/ACSJ4000AIR · https://www.sjcam.com/cameras/action-cameras/sj4000-air/ · eBay: https://www.ebay.de/itm/406399208045
- SJCAM C300 Laufzeit: https://www.smartzone.de/sjcam-c300-im-test/
- SJ8 Pro: https://www.techreviewer.eu/sjcam-sj8-pro/
- Apeman A100 / CT9500 Teardown: https://dashcamtalk.com/forum/threads/ancient-crosstour-ct9500-action-camera-hardware-firmware-mods.53353/post-646713
- Apeman A80 interpoliert: https://abit.ee/et/riistvara/ssd-ja-hdd/apeman-a80-action-camera-review-budget-camera-gopro-alternative-4k-camera-et
- Campark V40: https://www.campark.net/blogs/action-cameras/honest-review-of-the-campark-v40-4k-action-camera · Manual V40A: https://www.manualslib.com/manual/2798032/Campark-V40a.html
- Jadfezy K-06 (1080p): https://www.ebay.de/itm/860076765654
- YI 4K: https://www.techradar.com/reviews/yi-4k-action-camera · USB-Betrieb: https://dashcamtalk.com/forum/threads/yi-4k-recording-while-connected-to-power-supply.26766/
- GoPro gebraucht: https://www.mpb.com/en-eu/product/gopro-hero8-black/heavily-used · GoPro Labs USB: https://gopro.github.io/labs/control/usb
- Fake-4K-Liste: https://dashcamtalk.com/forum/threads/the-list-of-shame-fake-4k-cameras-and-cmos-size.16490/

---

## Anhang: Gyroflow-Lens-DB, Ordnerinhalte (git tree `main`, abgerufen 21.12.2026)

**AKASO/ (komplett, 35 Dateien)**

```
AKASO/AKASO_B8_Wide_INFO_4k_4by3_3840x2880-29.97fps.json
AKASO/AKASO_Brave 4 4k___1080p_16by9_1920x1080-60.00fps.json
AKASO/AKASO_Brave 6 Plus___1080p_16by9_1920x1080-60.06fps.json
AKASO/AKASO_Brave 7 Le___2.7k_16by9_2704x1520-60.00fps.json
AKASO/AKASO_Brave 7 Le___4k_16by9_3840x2160-30.00fps.json
AKASO/AKASO_Brave 7_G7__1080p_16by9_1920x1080-90.07fps.json
AKASO/AKASO_Brave 7__2.7k - Vertical_720p_9by16_1532x2720-30.00fps.json
AKASO/AKASO_Brave 7_standard__2.7k_16by9_2704x1520-30.01fps.json
AKASO/AKASO_Brave 8__30_4k_4by3_3840x2880-29.97fps.json
AKASO/AKASO_Brave 8__60_4k_16by9_3840x2160-59.94fps.json
AKASO/AKASO_Brave 8___4k_4by3_3840x2880-29.97fps.json
AKASO/AKASO_EK7000Pro_Wide Angle_Extra wide Angle_1080p_16by9_1920x1080-60.00fps.json
AKASO/AKASO_EK7000__170 FOV_1080p_16by9_1920x1080-60.00fps.json
AKASO/AKASO_EK7000___1080p_16by9_1920x1080-60.00fps - Jeromy Nichols.json
AKASO/AKASO_EK7000___1080p_16by9_1920x1080-60.00fps.json
AKASO/AKASO_EK7000pro_170__4k_16by9_3840x2160-30.00fps.json
AKASO/AKASO_KeyChain_1920x1080___1080p_16by9_1920x1088-30.00fps.json
AKASO/AKASO_Keychain___2.7k_16by9_2704x1520-30.00fps - cotegua.json
AKASO/AKASO_Keychain___2.7k_16by9_2704x1520-30.00fps.json
AKASO/AKASO_V50 Elite_-_Wide_2.7k_16by9_2720x1520-60.00fps.json
AKASO/AKASO_V50 Elite_Wide__4k_16by9_3840x2160-60.00fps.json
AKASO/AKASO_V50 Pro__super wide; distortion calibration_ on_1080p_16by9_1920x1080-60.00fps.json
AKASO/AKASO_V50_omnivision__4k_16by9_3840x2160-29.99fps.json
AKASO/AKASO_V50x_Caddx LS108__1080p_16by9_1920x1080-90.11fps.json
AKASO/AKASO_V50x__170 FOV_2k_16by9_2048x1152-60.04fps.json
AKASO/AKASO_V50x___4k_16by9_3840x2160-30.02fps.json
AKASO/AKASO_snapX___4k_16by9_3840x2160-30.00fps.json
AKASO/AKASO_v50 elite___4k_16by9_3840x2160-60.00fps.json
AKASO/AKASO_v50 pro_stock_smoothing_4k_16by9_3840x2160-30.00fps.json
AKASO/AKASO_v50 pro_wide__4k_16by9_3840x2160-30.00fps.json
AKASO/AKASO_v50x___2.7k_16by9_2716x1524-30.00fps.json
AKASO/Akaso_Brave 7_Stock Lens_Stabilization Off_1080p_16by9_1920x1080-60.00fps.json
AKASO/Akaso_V50 Elite_Factory__2.7k_16by9_2719x1520-30.00fps.json
AKASO/Akaso_V50 X___4k_16by9_3840x2160-30.01fps.json
AKASO/akaso_v50 elite__30_4k_16by9_3840x2160-30.00fps.json
```

**apeman/ (komplett)**

```
apeman/Apeman_A100 Trawo___2.7k_16by9_2704x1520-59.94fps.json
apeman/Apeman_A100___1080p_16by9_1920x1080-30.00fps.json
apeman/Apeman_A80_None_None_2.7k_4by3_2880x2160-24.00fps.json
apeman/Apeman_A80__170 angolo_2.7k_4by3_2880x2160-24.00fps.json
apeman/Apeman_A87_Wide__1080p_4by3_1920x1440-59.26fps.json
apeman/Apeman_A87___2.7k_16by9_2720x1520-30.00fps.json
apeman/Apeman_a80___1080p_16by9_1920x1080-24.00fps.json
apeman/apeman_4K___1080p_16by9_1920x1080-59.20fps.json
apeman/apeman_4k___4k_16by9_3840x2160-25.00fps.json
apeman/apeman_A77___1080p_16by9_1920x1080-60.05fps.json
apeman/apeman_A77___2.7k_16by9_2704x1524-30.00fps.json
apeman/apeman_A77___4k_16by9_3840x2160-30.03fps.json
apeman/apeman_A80_Ultra Wide_2K ULTRA WIDE_2.5k_16by9_2560x1440-30.00fps.json
apeman/apeman_A80__H.264 AVC MPEG-4 AVC, Scan_ progressive_1080p_16by9_1920x1080-60.00fps.json
apeman/apeman_A87___4k_16by9_3840x2160-60.00fps.json
```

**SJCAM/ (komplett, 62 Dateien)**

```
SJCAM/SJCAM_11___4k_16by9_3840x2160-30.00fps.json
SJCAM/SJCAM_200pro___2.5k_16by9_2560x1440-30.00fps.json
SJCAM/SJCAM_4000 AIR_Wide__4k_16by9_3840x2160-30.01fps.json
SJCAM/SJCAM_4000air___2.5k_16by9_2688x1520-30.04fps.json
SJCAM/SJCAM_8 Pro_Standard_(error 1.392)_2.7k_16by9_2720x1520-29.97fps.json
SJCAM/SJCAM_8Pro_Standart_stab_4k_16by9_3840x2160-29.97fps.json
SJCAM/SJCAM_C200_SONY IMX335__1080p_16by9_1920x1080-60.00fps.json
SJCAM/SJCAM_C300__2.  Super View_2.5k_4by3_2560x1920-30.00fps.json
SJCAM/SJCAM_C300__2K 60 No anti distor_2.5k_16by9_2560x1440-60.00fps.json
SJCAM/SJCAM_C300__2K_2.5k_16by9_2560x1440-60.00fps.json
SJCAM/SJCAM_C300__2k_2.5k_16by9_2560x1440-60.00fps - RH Yap - 2.json
SJCAM/SJCAM_C300__P_1080p_16by9_1920x1080-60.00fps.json
SJCAM/SJCAM_C300___2.5k_16by9_2560x1440-60.00fps.json
SJCAM/SJCAM_C300___480p_16by9_960x544-30.00fps.json
SJCAM/SJCAM_C_300P__2.5k_16by9_2560x1440-60.00fps.json
SJCAM/SJCAM_C_300R__2.5k_16by9_2560x1440-60.00fps.json
SJCAM/SJCAM_C_300__2.5k_16by9_2560x1440-60.00fps.json
SJCAM/SJCAM_Legend 6___720p_4by3_1440x1080-30.00fps.json
SJCAM/SJCAM_M10+__Wide_1080p_16by9_1920x1080-60.00fps.json
SJCAM/SJCAM_M20__HD No Correction_1080p_16by9_1920x1080-60.00fps.json
SJCAM/SJCAM_SJ 7 STAR_Wide_V1_2.5k_16by9_2560x1440-59.94fps.json
SJCAM/SJCAM_SJ 8 Pro_Without Len correction__4k_16by9_3840x2160-29.97fps.json
SJCAM/SJCAM_SJ10 Pro_standart_stab off_4k_16by9_3840x2160-29.97fps.json
SJCAM/SJCAM_SJ20_Dual__1080p_16by9_1920x1080-30.00fps.json
SJCAM/SJCAM_SJ4000 Air___2.5k_16by9_2688x1520-30.02fps.json
SJCAM/SJCAM_SJ4000___1080p_16by9_1920x1080-30.00fps (2).json
SJCAM/SJCAM_SJ4000___1080p_16by9_1920x1080-30.00fps - Yavor - 2.json
SJCAM/SJCAM_SJ4000___1080p_16by9_1920x1080-30.00fps.json
SJCAM/SJCAM_SJ5000X_default_default_1080p_16by9_1920x1080-60.00fps.json
SJCAM/SJCAM_SJ5000___1080p_16by9_1920x1080-60.00fps.json
SJCAM/SJCAM_SJ5000x___1080p_16by9_1920x1080-60.00fps.json
SJCAM/SJCAM_SJ6 Legend___2.5k_16by9_2560x1440-30.00fps.json
SJCAM/SJCAM_SJ6 legend___1080p_16by9_1920x1080-60.00fps.json
SJCAM/SJCAM_SJ6PRO___4k_16by9_3840x2160-60.00fps.json
SJCAM/SJCAM_SJ7__Wide_4k_16by9_3840x2160-29.97fps.json
SJCAM/SJCAM_SJ7___2.7k_4by3_2880x2160-25.00fps.json
SJCAM/SJCAM_SJ8 PLUS_90 Lens_WIDE_4k_16by9_3840x2160-30.00fps.json
SJCAM/SJCAM_SJ8 PRO_Without Len Correction__4k_16by9_3840x2160-50.00fps.json
SJCAM/SJCAM_SJ8 PRO_Without len correction__4k_16by9_3840x2160-59.94fps.json
SJCAM/SJCAM_SJ8 PRO__sin correccin de lente_4k_16by9_3840x2160-59.94fps.json
SJCAM/SJCAM_SJ8 PRO_int__4k_16by9_3840x2160-50.00fps.json
SJCAM/SJCAM_SJ8 Plus___4k_16by9_3840x2160-30.00fps.json
SJCAM/SJCAM_SJ8 Pro_Without Len Correction__4k_16by9_3840x2160-29.97fps.json
SJCAM/SJCAM_SJ8 Pro___4k_16by9_3840x2160-59.94fps.json
SJCAM/SJCAM_SJ8PRO__@_2.7k_16by9_2720x1520-59.94fps.json
SJCAM/SJCAM_SJ8___4k_16by9_3840x2160-59.94fps.json
SJCAM/SJCAM_c100+ Horizontal___480p_9by16_1088x1920-30.00fps.json
SJCAM/SJCAM_c100+ Vertical___1080p_16by9_1920x1080-60.00fps.json
SJCAM/SJCAM_c100+__4k Horizontal_2.7k_4by3_2880x2160-30.00fps.json
SJCAM/SJCAM_c100+___1080p_16by9_1920x1080-60.00fps.json
SJCAM/SJCAM_c100+___2.5k_16by9_2560x1440-30.00fps.json
SJCAM/SJCAM_c100+___2.7k_4by3_2880x2160-30.00fps.json
SJCAM/SJCAM_c200pro__NA_1080p_16by9_1920x1080-60.00fps.json
SJCAM/SJCAM_c300_PR__2.5k_16by9_2560x1440-60.00fps.json
SJCAM/SJCAM_c300__2.5k sv_2.5k_4by3_2560x1920-30.00fps.json
SJCAM/SJCAM_sj10pro___4k_16by9_3840x2160-29.97fps.json
SJCAM/SJCAM_sj4000___1080p_16by9_1920x1080-30.00fps (3).json
SJCAM/SJCAM_sj6 legend___2.7k_4by3_2880x2160-24.00fps.json
SJCAM/SJCAM_sj6 legend__max_1080p_16by9_1920x1080-60.00fps.json
SJCAM/SJCAM_sj6legend___1080p_16by9_1920x1080-60.00fps.json
SJCAM/SJCAM_sj8 pro___4k_16by9_3840x2160-29.97fps.json
SJCAM/SJCam_4000W___1080p_16by9_1920x1080-30.00fps.json
```

**Xiaomi/ (nur Yi-4K/4K+/Lite-relevante; Ordner hat 64 Dateien)**

```
Xiaomi/Xiaomi_YI 4K+__60 fps_2.7k_16by9_2720x1520-59.94fps.json
Xiaomi/Xiaomi_Yi 4K+_Stock_StockAuto_4k_16by9_3840x2160-59.94fps.json
Xiaomi/Xiaomi_Yi 4K_Wide__2.7k_16by9_2704x1520-59.94fps.json
Xiaomi/Xiaomi_Yi 4K_Wide__2.7k_4by3_2704x2032-0.00fps.json
Xiaomi/Xiaomi_Yi 4K___2.7k_16by9_2704x1520-29.97fps.json
Xiaomi/Xiaomi_Yi 4K___2.7k_16by9_2704x1520-59.94fps.json
Xiaomi/Xiaomi_Yi 4k Action Camera___1080p_16by9_1920x1080-30.03fps.json
Xiaomi/Xiaomi_Yi 4k action camera___1080p_16by9_1920x1080-59.94fps.json
Xiaomi/Xiaomi_Yi 4k+___2.7k_4by3_2720x2032-29.97fps - server.json
Xiaomi/Xiaomi_Yi 4k+___2.7k_4by3_2720x2032-29.97fps.json
Xiaomi/Xiaomi_Yi 4k+___4k_16by9_3840x2160-50.00fps.json
Xiaomi/Xiaomi_Yi 4k+__wide_1080p_16by9_1920x1080-100.00fps.json
Xiaomi/Xiaomi_Yi 4k+__wide_4k_4by3_4000x3008-25.00fps.json
Xiaomi/Xiaomi_Yi 4k__2704 x 1520_2.7k_16by9_2704x1520-59.94fps.json
Xiaomi/Xiaomi_Yi 4k___1080p_16by9_1920x1080-23.98fps.json
Xiaomi/Xiaomi_Yi 4k___1080p_16by9_1920x1080-59.94fps (2).json
Xiaomi/Xiaomi_Yi 4k___1080p_16by9_1920x1080-59.94fps.json
Xiaomi/Xiaomi_Yi 4k___4k_16by9_3840x2160-25.00fps.json
Xiaomi/Xiaomi_Yi 4k___4k_16by9_3840x2160-29.97fps.json
Xiaomi/Xiaomi_Yi 4k___4k_4by3_4000x3008-29.97fps.json
Xiaomi/Xiaomi_Yi 4k__corectionadded_1080p_16by9_1920x1080-59.94fps.json
Xiaomi/Xiaomi_Yi 4k__white_2.7k_16by9_2704x1520-59.94fps.json
Xiaomi/Xiaomi_Yi action camra 4k_Capteur Sony IMX317_4k_1080p_16by9_1920x1080-100.00fps.json
Xiaomi/Xiaomi_Yi action camra_Capteur Sony IMX317__4k_16by9_3840x2160-29.97fps.json
```

**Other/ (Campark, Crosstour, Rollei, Lamax, Wolfang, Eken, Apexcam)**

```
Other/Apexcam_M80 Air___4k_16by9_3840x2160-29.97fps.json
Other/CamPark_X30_150__4k_16by9_3840x2160-30.06fps.json
Other/CamPark_X40_170 Wide Fish-eye__4k_16by9_3840x2160-30.01fps.json
Other/CamPark_X40_170HD Wide-angle fish-eye_120fps_1080p_16by9_1920x1080-118.03fps.json
Other/Crosstour_4K wifi_2.3mm__2.7k_16by9_2704x1524-30.00fps.json
Other/Crosstour_CT 9000_2.3mm__2.5k_16by9_2688x1520-30.06fps.json
Other/Crosstour_CT 9000_20mp__2.5k_16by9_2688x1520-30.06fps.json
Other/Crosstour_CT 9000___2.5k_16by9_2688x1520-30.06fps.json
Other/Crosstour_CT 9000___4k_16by9_3840x2160-30.04fps.json
Other/Crosstour_CT7000___2.5k_16by9_2688x1520-30.04fps.json
Other/EKEN_H9R_170FOV__1080p_16by9_1920x1080-60.00fps.json
Other/EKEN_H9R___1080p_16by9_1920x1080-60.00fps.json
Other/Eken_H9R___1080p_16by9_1920x1080-60.00fps (2).json
Other/Eken_h9__720__720p_16by9_1280x720-120.00fps.json
Other/Eken_h9___1080p_16by9_1920x1080-60.00fps.json
Other/Eken_h9_original__4k_16by9_3840x2160-25.00fps.json
Other/LAMAX_X9.1___01_1080p_16by9_1920x1080-59.25fps.json
Other/Lamax_X8 Electra_wide__1080p_16by9_1920x1080-30.00fps.json
Other/Lamax_X9.2__2,_2.7k_16by9_2704x1520-60.00fps.json
Other/Rollei ()_ac500__60_1080p_16by9_1920x1080-59.94fps.json
Other/Rollei_530___2.7k_16by9_2719x1520-30.00fps.json
Other/Rollei_530___4k_16by9_3840x2160-30.00fps.json
Other/Rollei_9s Plus_2.75 mm 2.8__4k_16by9_3840x2160-60.00fps.json
Other/Rollei_9s Plus___2.7k_16by9_2704x1520-30.00fps.json
Other/Rollei_AC 625___1080p_16by9_1920x1080-60.00fps.json
Other/Rollei_AC500___2.7k_16by9_2720x1536-29.97fps.json
Other/Rollei_Actioncam 7S__2.7k@, no EIS, no DIST_2.5k_16by9_2688x1520-30.04fps.json
Other/WOLFANG_GA420___1080p_16by9_1920x1080-60.00fps.json
Other/WOLFANG_GA420_wide__1080p_16by9_1920x1080-30.00fps - masahiro - 2.json
Other/WOLFANG_GA420_wide__1080p_16by9_1920x1080-30.00fps.json
Other/WOLFANG_GA420_wide__2.7k_16by9_2704x1520-30.00fps - masahiro - 2.json
Other/WOLFANG_GA420_wide__2.7k_16by9_2704x1520-30.00fps.json
Other/Wolfang_GA300___4k_16by9_3840x2160-30.00fps.json
Other/Wolfang_GA300___4k_16by9_3840x2160-60.00fps.json
Other/Wolfang_GA320___4k_16by9_3840x2160-30.00fps.json
Other/wolfang_ga400___4k_16by9_3840x2160-30.00fps.json
```
