# Detektion und Tracking von Spielern und Ball im Fisheye-Sportvideo

Research zu Issue #2, Stand 2026-12-20. Lizenzangaben wurden direkt aus den
LICENSE-Dateien bzw. der GitHub-API (`license.spdx_id`) der jeweiligen Repos
gelesen, Benchmark-Zahlen aus den Papers bzw. offiziellen READMEs. Wo etwas
nicht aus einer Primärquelle belegt ist, steht es als **eigene Abschätzung** oder
**nicht verifiziert** dabei.

## Kurzantwort

- **Detektor (Spieler, Schiris):** ein DETR-artiger Echtzeit-Detektor unter
  Apache-2.0: **D-FINE** (empfohlen) oder **RT-DETR/RT-DETRv2**; **RF-DETR**
  (N/S/M/L) als stärkere Alternative. Nachtrainiert wird mit eigenen
  Blender-Daten und eigenen Real-Labels. Startgewichte sollten nur aus
  **COCO-only-Checkpoints** kommen. Objects365-vortrainierte Gewichte sind
  lizenzrechtlich ungeklärt.
- **Kleine Spieler:** Inferenz über **gekachelte Bildausschnitte** (SAHI, MIT,
  oder eine eigene Kachelung mit fester Geometrie), nicht über das auf
  640 px verkleinerte Gesamtbild.
- **Fisheye:** auf dem Originalbild detektieren (mit Kachelung) oder auf einer
  einmalig berechneten **virtuellen Ansicht**, z. B. einer zylindrischen
  Projektion mit nivellierter Achse. Die Kamera steht fest, also reicht eine
  einzige Kalibrierung für die ganze Aufnahme. Getrackt wird in
  **Platzkoordinaten (Meter)**, nicht im verzerrten Bild.
- **Tracker:** ByteTrack, OC-SORT oder BoT-SORT als Bewegungs-Tracker (alle
  MIT). Für die Implementierung bieten sich **`roboflow/trackers`** (Apache-2.0)
  oder **`supervision`** (MIT) an, als Alternative **Norfair** (BSD-3). Darüber
  liegt eine Tracklet-Nachverknüpfung über Appearance-Embedding und
  Teamzugehörigkeit.
- **Ball:** Er ist am fernen Spielfeldrand nur etwa **2 px** groß (eigene
  Abschätzung, siehe unten). Nötig ist deshalb ein **Mehrframe-Heatmap-Modell**
  im Stil von TrackNet oder WASB (WASB: MIT, TrackNetV3: MIT), selbst trainiert
  auf eigenen Daten. Darauf folgen ein physikalisch plausibles Tracking und eine
  Lückeninterpolation. Lücken bei verdecktem oder fernem Ball muss das System
  akzeptieren und als solche kennzeichnen.
- **Lizenzbedingt ausgeschlossen:** Ultralytics YOLOv5/v8/11/26 (AGPL-3.0),
  YOLOv10 (AGPL-3.0), YOLOv6/v7/v9 (GPL-3.0), YOLO-World (GPL-3.0),
  YOLO-NAS-Gewichte (proprietär, nicht kommerziell), DEIMv2 (nicht kommerziell),
  StrongSORT (GPL-3.0), BoxMOT (AGPL-3.0), sn-gamestate (GPL-3.0),
  Deep-EIoU (keine Lizenz), RF-DETR Atto/Femto/Pico/XL/2XL (PML 1.0).
- **Lizenzbedingt ausgeschlossen (Daten):** SoccerNet (NDA, gated), SportsMOT
  (CC BY-NC 4.0), MOT17 (CC BY-NC-SA 3.0), FishEye8K-Daten (proprietär).
  Damit fallen auch alle darauf trainierten Gewichte weg, z. B. die
  ByteTrack-MOT-Gewichte, die Deep-EIoU-Gewichte und die ReID-Gewichte
  `fastreid_mot17_sbs50`.

## 1. Was die Testgeometrie für die Objektgrößen bedeutet

**Eigene Abschätzung.** Angenommen ist ein äquidistantes Fisheye-Modell
`r = f·θ`, dessen horizontales FOV die volle Bildbreite von 1920 px abdeckt.
Damit gilt `f = 960 px / (FOV/2)`, also etwa 786 px/rad bei 140° und etwa
647 px/rad bei 170°. Weitere Annahmen: Platz 105 × 68 m, Mast 5 m hinter der
Seitenlinie an der Mittellinie, Spielergröße 1,8 m, Balldurchmesser 0,22 m.
Die Winkelausdehnung ≈ Größe / Distanz wird mit `f` multipliziert. In
Radialrichtung ist die Auflösung eines äquidistanten Fisheyes konstant, in
Tangentialrichtung wird sie zum Rand hin um den Faktor θ/sin θ größer. Die
Werte sind deshalb eine **Untergrenze**. Ob Blenders Fisheye-Kamera das FOV
auf die Bildbreite bezieht, hängt von der Sensor-Fit-Einstellung ab und muss in
den Testszenen geprüft werden.

| Position | Distanz | Spieler (140° / 170°) | Ball (140° / 170°) |
|---|---|---|---|
| Nahe Seitenlinie, Mitte (5 m vor dem Mast) | 7–8 m | 170–200 px / 140–170 px | 20–25 px / 17–20 px |
| Platzmitte | ~39 m | ~36 px / ~30 px | ~4,4 px / ~3,6 px |
| Nahe Eckfahne | ~53 m | ~27 px / ~22 px | ~3,3 px / ~2,7 px |
| Ferne Seitenlinie, Mitte | ~73 m | ~19 px / ~16 px | ~2,4 px / ~1,9 px |
| Ferne Eckfahne | ~90 m | ~16 px / ~13 px | ~1,9 px / ~1,6 px |

Daraus folgt:

- Die Skala schwankt im selben Bild etwa um den Faktor 15. In der
  fernen Hälfte sind die Spieler **13–20 px** groß, also im Bereich, den das
  Issue mit „unter 30 px“ beschreibt.
- In der fernen Hälfte ist der Ball **1,5–4 px** groß. Aus einem einzelnen
  Frame ist er dort kaum detektierbar. Man braucht zeitlichen Kontext
  (Bewegung, mehrere Frames) und muss Lücken in Kauf nehmen.
- Wird das 1920×1080-Bild für einen 640-px-Detektor als Ganzes verkleinert
  (Faktor 3), bleiben von einem fernen Spieler etwa 5–7 px übrig. Kachelung
  oder höhere Eingangsauflösung ist daher Pflicht.

## 2. Detektoren: Lizenz, Genauigkeit, Aufwand

### 2.1 Kandidaten mit permissiver Code-Lizenz

| Modell | Lizenz Code/Gewichte | COCO AP50:95 | Latenz T4 TRT FP16 | Quelle |
|---|---|---|---|---|
| D-FINE-N / S / M / L / X (nur COCO) | Apache-2.0 | 42,8 / 48,5 / 52,3 / 54,0 / 55,8 | 2,12 / 3,49 / 5,62 / 8,07 / 12,89 ms | [D-FINE README](https://github.com/Peterande/D-FINE) |
| D-FINE-S…X (Objects365 + COCO) | Apache-2.0, aber siehe 2.3 | 50,7 / 55,1 / 57,3 / 59,3 | wie oben | ebd. |
| RT-DETR-R18 / R50 (COCO) | Apache-2.0 | 46,5 / 53,1 | 217 / 108 FPS | [RT-DETR README](https://github.com/lyuwenyu/RT-DETR) |
| RT-DETRv2-S / M | Apache-2.0 | 48,1 / 49,9 | 217 / 161 FPS | ebd. |
| RF-DETR-N / S / M / L | Apache-2.0 | 48,4 / 53,0 / 54,7 / 56,5 | 2,3 / 3,5 / 4,4 / 6,8 ms | [RF-DETR README](https://github.com/roboflow/rf-detr) (Messungen von Roboflow) |
| LW-DETR-T…X | Apache-2.0 | 42,9 … 58,3 | 1,9 … 13,0 ms | RF-DETR README (Messung von Roboflow) |
| YOLOX-s / m / l / x | Apache-2.0 | 40,5 / 46,9 / 49,7 / 51,1 | n/a (V100: 9,8–17,3 ms) | [YOLOX README](https://github.com/Megvii-BaseDetection/YOLOX) |
| DEIM (v1) | Apache-2.0 (LICENSE-Datei) | nicht geprüft | nicht geprüft | [DEIM LICENSE](https://github.com/ShihuaHuang95/DEIM/blob/main/LICENSE) |
| DAMO-YOLO, PP-YOLOE (PaddleDetection), MMDetection, Detectron2, torchvision | Apache-2.0 bzw. BSD-3 (torchvision) | modellabhängig | – | GitHub-API `license.spdx_id` |

Anmerkungen:

- In der RF-DETR-Vergleichstabelle hat Roboflow alle Modelle selbst gemessen.
  Deshalb weichen die D-FINE-Werte dort von den Autorenangaben ab, z. B.
  D-FINE-S mit 50,6 statt 48,5.
- COCO-AP sagt wenig über 15-px-Spieler aus. RF-DETR hält fest, dass eine
  höhere Auflösung die Leistung bei kleinen Objekten verbessert
  ([RF-DETR-Paper, Abschnitt 3](https://arxiv.org/html/2511.09554v2)).
- Die Rechenlast ist bei Offline-Verarbeitung unkritisch. **Eigene
  Abschätzung:** Eine Kachelung von 1920×1080 in etwa 8–12 überlappende
  640er-Kacheln ergibt bei 30 fps rund 240–360 Inferenzen pro Videosekunde.
  Mit D-FINE-S (3,5 ms auf T4) sind das grob 1–1,3 s GPU-Zeit pro Videosekunde,
  ein 90-Minuten-Spiel bräuchte also etwa 1,5–2 h auf einer T4, mit Batching
  weniger. Kacheln, die nur Himmel, Zuschauer oder das Spielfeld außerhalb
  der Linien zeigen, lassen sich dank fester Kamera einmalig ausmaskieren.

### 2.2 Lizenzbedingt ausgeschlossen

| Lösung | Lizenz | Quelle |
|---|---|---|
| Ultralytics YOLOv5, YOLOv8, YOLO11, YOLO26 | AGPL-3.0 | [ultralytics/ultralytics](https://github.com/ultralytics/ultralytics), [ultralytics/yolov5](https://github.com/ultralytics/yolov5), RF-DETR README (Lizenzhinweis) |
| YOLOv10 (THU-MIG) | AGPL-3.0 | [THU-MIG/yolov10](https://github.com/THU-MIG/yolov10) |
| YOLOv6 (Meituan), YOLOv7, YOLOv9 | GPL-3.0 | [meituan/YOLOv6](https://github.com/meituan/YOLOv6), [WongKinYiu/yolov7](https://github.com/WongKinYiu/yolov7), [WongKinYiu/yolov9](https://github.com/WongKinYiu/yolov9) |
| YOLO-World | GPL-3.0 | [AILab-CVC/YOLO-World](https://github.com/AILab-CVC/YOLO-World) |
| YOLO-NAS (super-gradients) | Code Apache-2.0, **Gewichte** proprietär: „you may not use the Software for any commercial use, including in connection with any models used in a production environment“ | [LICENSE.YOLONAS.md](https://github.com/Deci-AI/super-gradients/blob/master/LICENSE.YOLONAS.md) |
| DEIMv2 | eigene Lizenz: „No rights are granted for Commercial Use“ | [DEIMv2 LICENSE.md](https://github.com/Intellindust-AI-Lab/DEIMv2/blob/main/LICENSE.md) |
| RF-DETR Atto/Femto/Pico/XL/2XL (`rfdetr[plus]`) | PML 1.0: kommerzielles Self-Hosting nur mit Enterprise-Add-on | [RF-DETR README, Abschnitt License](https://github.com/roboflow/rf-detr#license) |

Die SoccerNet-GSR-Baseline nutzt Ultralytics-YOLO, der Sieger der
GSR-Challenge 2024 YOLOv5. Beide Pipelines lassen sich deshalb nicht direkt
übernehmen ([sn-gamestate README](https://github.com/SoccerNet/sn-gamestate),
[SoccerNet 2024 Results](https://arxiv.org/html/2409.10587)).

### 2.3 Fallstrick: Lizenz der Gewichte ≠ Lizenz der Trainingsdaten

- **COCO:** Die Annotationen stehen unter CC BY 4.0. Für die Bilder gilt:
  „The COCO Consortium does not own the copyright of the images. Use of the
  images must abide by the Flickr Terms of Use.“
  ([COCO Terms of Use](https://github.com/cocodataset/cocodataset.github.io/blob/master/dataset/termsofuse.htm)).
  Das ist der übliche, am ehesten vertretbare Ausgangspunkt, das Restrisiko
  bei den Bildern bleibt aber.
- **Objects365:** Weder die offizielle Übersichtsseite noch eine andere
  Primärquelle nennt eine Lizenz ([objects365.org](https://www.objects365.org/overview.html)).
  D-FINE warnt ausdrücklich: „Checkpoints trained or pretrained on Objects365
  (\*\_obj365, \*\_obj2coco) may be subject to the Objects365 dataset terms
  and should not be assumed to be commercially cleared under the D-FINE
  license.“ ([D-FINE README](https://github.com/Peterande/D-FINE)).
  RF-DETR ist ebenfalls auf Objects365 vortrainiert: „we pre-train RF-DETR-Seg
  on Objects-365“ ([RF-DETR-Paper](https://arxiv.org/html/2511.09554v2)).
  Roboflow bezeichnet die Apache-Modelle trotzdem als „commercially usable
  out of the box“. Ob das rechtlich trägt, ist **nicht verifiziert**. Das ist
  eine Entscheidung für eine juristische Prüfung.
- **Empfehlung:** COCO-only-Checkpoints verwenden (D-FINE `*_coco.pth`,
  RT-DETR COCO, YOLOX) und mit **eigenen Daten** feinjustieren. Eigene Daten
  sind gerenderte Blender-Szenen, deren Rechte vollständig beim Projekt
  liegen, sowie selbst gelabelte Realaufnahmen. Auch ImageNet-vortrainierte
  Backbones (z. B. HGNetv2 in D-FINE) haben eine Datenherkunft, deren
  Nutzungsbedingungen geprüft werden sollten (**nicht verifiziert**).

## 3. Kleine Objekte: Kachelung (Slicing)

- SAHI (MIT) zerlegt das Bild in überlappende Kacheln, inferiert jede Kachel
  und führt die Ergebnisse zusammen. Laut Paper steigt der AP allein durch
  Sliced Inference um 6,8 / 5,1 / 5,3 Punkte (FCOS / VFNet / TOOD). Mit
  zusätzlichem Slice-Aided Fine-Tuning sind es kumuliert 12,7 / 13,4 / 14,5
  Punkte, gemessen auf VisDrone und xView
  ([arXiv:2202.06934](https://arxiv.org/abs/2202.06934),
  [obss/sahi](https://github.com/obss/sahi)). SAHI unterstützt laut README
  RT-DETR, RF-DETR, MMDetection, Detectron2 und TorchVision.
- **Eigene Empfehlung:** Weil die Kamera fest steht, kann man ein **festes,
  geometriebewusstes Kachelraster** verwenden: kleine Kacheln mit starker
  Vergrößerung in der fernen Platzhälfte, große Kacheln vorne. Das spart
  gegenüber gleichmäßiger Kachelung Rechenzeit. Die Zusammenführung
  (NMS/WBF über Kachelgrenzen) liefert SAHI mit, sie lässt sich aber auch in
  wenigen Zeilen selbst implementieren.

## 4. Fisheye-Verzerrung

- Belastbare Primärdaten zu Personen-Detektion in seitlich montierten
  Fisheye-Sportkameras haben wir nicht gefunden. Die nächstliegenden
  Benchmarks sind Verkehrs-Fisheye-Datensätze. In FishEye8K erreichen selbst
  große YOLO-Modelle bei 1280 px Eingang nur APS ≈ 0,13–0,17 für kleine
  Objekte ([FishEye8K README](https://github.com/MoyoG/FishEye8K)). Die
  FishEye8K-Daten stehen allerdings unter einer **proprietären** Lizenz, nur
  der Code ist MIT. Sie scheiden als Trainingsdaten also aus.
- Es gibt zwei praktikable Wege. Beide sind **eigene Bewertung** und sollten
  mit den Blender-Szenen verglichen werden:
  1. **Direkt auf dem Fisheye-Bild** detektieren, mit Kachelung, und den
     Detektor auf gerenderten Fisheye-Frames feinjustieren. So entstehen keine
     Interpolationsartefakte. Der Detektor muss dafür am Bildrand geneigte und
     gekrümmte Personen lernen, was mit synthetischen Daten gut abdeckbar ist.
  2. **Virtuelle Ansicht:** Aus der festen Kalibrierung wird einmalig eine
     Remap-Tabelle berechnet (OpenCV `cv2.fisheye`/`cv2.remap`, Apache-2.0).
     Sie projiziert das Bild auf eine nivellierte zylindrische Ansicht, in der
     Welt-Vertikalen senkrecht bleiben, oder auf mehrere virtuelle
     Lochkamera-Ausschnitte. Eine einzige rektilineare Ansicht ist bei
     140–170° nicht sinnvoll, weil die Randbereiche extrem gestreckt würden.
     Danach funktionieren Standard-Detektoren mit COCO-Vortraining besser.
- Unabhängig davon gilt: Die Bodenposition wird aus dem **Fußpunkt** der Box
  bestimmt, also der Mitte der Unterkante, oder besser aus einem gelernten
  Fußpunkt. Über das Kameramodell wird sie auf die Platzebene projiziert. Das
  Tracking läuft dann in Metern. Auch der Sieger der SoccerNet-GSR-Challenge
  2024 trackt „in pitch coordinates“
  ([SoccerNet 2024 Results](https://arxiv.org/html/2409.10587)). Laut GSR-Paper
  verschlechtern Sprünge die Lokalisierung, weil die Füße als auf der
  Platzebene stehend angenommen werden
  ([arXiv:2404.11335](https://arxiv.org/html/2404.11335)).

## 5. Multi-Object-Tracking

### 5.1 Benchmarks

**SportsMOT** (Basketball, Volleyball, Fußball; Detektor YOLOX). Testset,
Training auf Train+Val
([SportsMOT-Paper, Tab. 3](https://arxiv.org/html/2304.05170v2)):

| Tracker | HOTA | IDF1 | AssA | MOTA |
|---|---|---|---|---|
| ByteTrack | 64,1 | 71,4 | 52,3 | 95,9 |
| OC-SORT | 73,7 | 74,0 | 61,5 | 96,5 |
| MixSort-OC | 74,1 | 74,4 | 62,0 | 96,5 |

Deep-EIoU meldet 77,2 HOTA auf SportsMOT und 85,4 HOTA auf
SoccerNet-Tracking ([arXiv:2306.13074](https://arxiv.org/abs/2306.13074)).
Das Repo hat aber **keine Lizenz**, und die Gewichte sind auf SportsMOT
trainiert. Beides scheidet aus.

**roboflow/trackers** (Apache-2.0, Clean-Room-Implementierungen), HOTA mit
Default-Parametern
([README](https://github.com/roboflow/trackers)):

| Tracker | SportsMOT | SoccerNet* |
|---|---|---|
| SORT | 70,8 | 81,6 |
| ByteTrack | 73,0 | 84,0 |
| OC-SORT | 71,7 | 78,4 |
| BoT-SORT | 73,8 | 84,5 |
| BoT-SORT + ReID | 75,5 (getunt 77,8) | 84,3 (getunt 88,4) |

\*SoccerNet-Werte mit Ground-Truth-Boxen („oracle“), also reine
Assoziationsleistung.

**SoccerNet-Tracking mit eigener Detektion:** Der Sieger der Challenge 2023
erreichte HOTA 75,61 (DetA 75,38, AssA 75,94), die Baseline 42,38
([sn-tracking README](https://github.com/SoccerNet/sn-tracking)). Ein nicht
nachtrainiertes YOLOv8 mit StrongSORT kommt auf HOTA 57,64
([GSR-Paper, Tab. S1](https://arxiv.org/html/2404.11335)). Der Abstand zeigt,
wie stark sich domänenspezifisches Nachtrainieren des Detektors auswirkt.

**Game State Reconstruction (am nächsten an unserem Ziel):** Die Baseline
erreicht GS-HOTA 22,26 auf dem Testset. Im Ablationsexperiment ist die
Bounding-Box-Detektion der größte Einzelverlust: Mit allen anderen Modulen
als Oracle liegt sie bei GS-HOTA 35,28
([arXiv:2404.11335, Tab. 1–2](https://arxiv.org/html/2404.11335)). Der Sieger
2024 kam auf 63,81, die Baseline auf 23,36
([arXiv:2409.10587](https://arxiv.org/html/2409.10587)). Wichtig ist die
Einordnung: SoccerNet besteht aus **Broadcast-Videos** mit bewegter Kamera
und Zoom. Unser Szenario ist statisch und weitwinklig, die Zahlen sind
deshalb nur grob übertragbar.

### 5.2 Empfehlung

- **ByteTrack, OC-SORT oder BoT-SORT** über `roboflow/trackers` (Apache-2.0).
  Gleichwertig sind die ByteTrack-Implementierung in `supervision` (MIT) oder
  **Norfair** (BSD-3), das beliebige Distanzfunktionen erlaubt und damit
  direkt in Platzkoordinaten arbeiten kann. Die Originalrepos von ByteTrack,
  OC-SORT, BoT-SORT, Deep-OC-SORT und Hybrid-SORT stehen ebenfalls unter MIT,
  ihre **mitgelieferten Gewichte** sind aber auf MOT17, CrowdHuman und
  ähnlichen Daten trainiert. MOT17 steht unter CC BY-NC-SA 3.0
  ([motchallenge.net](https://motchallenge.net/data/MOT17/)).
- Kamerabewegungskompensation, das Hauptmerkmal von BoT-SORT, entfällt bei
  statischer Kamera.
- **Verdeckungen und ID-Stabilität:** Auf die Online-Tracker folgt eine
  Offline-Nachverknüpfung von Tracklets über Appearance-Embeddings,
  Teamzugehörigkeit und physikalisch plausible Lauf­geschwindigkeit. So macht
  es auch der GSR-Sieger 2024 („tracklets are refined and concatenated …
  matching … ReID embeddings, TeamID, jersey numbers, and player speed“,
  [arXiv:2409.10587](https://arxiv.org/html/2409.10587)).
- **ReID/Appearance:** Code-Bibliotheken mit permissiver Lizenz sind
  torchreid (MIT) und FastReID (Apache-2.0). Deren vortrainierte Gewichte
  basieren aber auf Forschungsdatensätzen wie Market-1501 und MOT17. Die
  Gewichte sollten deshalb selbst trainiert werden, auf synthetischen
  Identitäten aus Blender, oder man nutzt generische Bild-Embeddings. Eine
  Option ist SigLIP (Gewichte `google/siglip-base-patch16-224`, Repo
  big_vision Apache-2.0), das `roboflow/sports` (MIT) zusammen mit UMAP
  (BSD-3) und KMeans auch zur **Team-Clusterung** einsetzt
  ([team.py](https://github.com/roboflow/sports/blob/main/sports/common/team.py)).
  Die Datenherkunft von SigLIP ist **nicht verifiziert**.
- **McByte** (in `roboflow/trackers`) erzielt laut README auf allen vier
  Benchmarks die beste HOTA. Es braucht aber SAM (sam2: Apache-2.0) und Cutie
  (MIT) und ist entsprechend rechenintensiv. Es ist eine Option für eine
  spätere Version.

## 6. Ball

- **WASB** (BMVC 2023, MIT) verarbeitet 3 aufeinanderfolgende Frames mit
  288×512 px und gibt eine Heatmap aus. Auf dem Soccer-Datensatz (ISSIA,
  1920×1080, 25 fps, fest montierte Kameras) erreicht es F1 88,2 und AP 86,2
  bei 23,6 FPS. Zum Vergleich: TrackNetV2 F1 86,6, DeepBall F1 44,5
  ([arXiv:2311.05237, Tab. 2](https://arxiv.org/html/2311.05237),
  [nttcom/WASB-SBDT](https://github.com/nttcom/WASB-SBDT)). Die Lizenz des
  ISSIA-Datensatzes ist nicht angegeben. Die vortrainierten Gewichte sollten
  deshalb nicht produktiv genutzt werden, die Architektur schon.
- **TrackNetV3** steht unter MIT, die Lizenz deckt ausdrücklich auch die
  „pretrained model checkpoints“ ab
  ([LICENSE](https://github.com/qaz812345/TrackNetV3/blob/main/LICENSE)). Die
  Checkpoints sind allerdings für Badminton trainiert (**nicht verifiziert**),
  für Fußball also nicht direkt nutzbar.
- **Eigene Empfehlung:**
  1. Ein Heatmap-Modell im Stil von WASB oder TrackNet wird auf
     Blender-Renderings trainiert, mit gerendertem Motion-Blur, und zwar auf
     **Kacheln in Originalauflösung**. Ein Downsampling auf 288×512 würde
     einen 2-px-Ball auslöschen.
  2. Die feste Kamera erlaubt Hintergrundmodellierung und Differenzbilder als
     zusätzlichen Kanal. Das ist eine Hypothese und muss getestet werden.
  3. Danach folgt ein Kandidaten-Tracking im Bild mit Plausibilitätsprüfung
     (Geschwindigkeit, ballistische Bahn). Die Bodenposition gilt nur dort als
     belastbar, wo der Ball am Boden liegt oder rollt. Fliegt er, ist ein
     reiner Bildpunkt nicht eindeutig auf den Boden projizierbar.
  4. Lücken werden interpoliert und mit Konfidenz bzw. Status
     („interpoliert“, „unbekannt“) markiert. Ein Ball in Spielerbesitz kann
     an den Spieler angeheftet werden.
- Die Ballerkennung ist der **größte Unsicherheitsfaktor**. Für die ferne
  Platzhälfte sollte die Spezifikation keine lückenlose Erkennung versprechen.

## 7. Trainingsdaten (permissiv)

| Datensatz | Lizenz | Nutzbar? | Quelle |
|---|---|---|---|
| Eigene Blender-Renderings | eigene Rechte | ja, Hauptquelle | – |
| COCO | Annotationen CC BY 4.0, Bilder nach Flickr-ToU | mit Restrisiko (Standard) | [Terms of Use](https://github.com/cocodataset/cocodataset.github.io/blob/master/dataset/termsofuse.htm) |
| Objects365 | keine Lizenz auffindbar | ungeklärt | [objects365.org](https://www.objects365.org/overview.html), D-FINE README |
| SoccerNet (Tracking, GSR) | gated, NDA über Hugging Face | nein (kommerzielle Nutzung nicht freigegeben, NDA-Text nicht eingesehen) | [soccer-net.org/data](https://www.soccer-net.org/data) |
| SportsMOT | CC BY-NC 4.0 | nein | [SportsMOT README](https://github.com/MCG-NJU/SportsMOT) |
| MOT17 | CC BY-NC-SA 3.0 | nein | [motchallenge.net](https://motchallenge.net/data/MOT17/) |
| FishEye8K | Daten proprietär | nein | [FishEye8K README](https://github.com/MoyoG/FishEye8K) |
| Roboflow-Universe-Fußballdatensätze | **nicht verifiziert** (Seite nicht abrufbar) | prüfen | [roboflow/sports](https://github.com/roboflow/sports) |

Ein Widerspruch zum Notieren: `roboflow/trackers` führt SportsMOT als
„CC BY 4.0“, das SportsMOT-Repo selbst nennt CC BY-NC 4.0. Maßgeblich ist das
Original-Repo.

## 8. Rolle des Anthropic-API-Zugangs

Für die Detektion pro Frame kommt das multimodale LLM wegen Kosten, Latenz und
Pixelgenauigkeit bei 15-px-Objekten nicht in Frage (**eigene Bewertung, nicht
gemessen**). Sinnvoll könnte es offline sein, als Hilfe beim Labeln und
Prüfen echter Aufnahmen, etwa zur Teamzuordnung von Tracklets oder zum
Aussortieren falscher Detektionen. Das wäre in einem eigenen Ticket zu
untersuchen.

## Offene Punkte / Folgefragen

1. Juristische Freigabe: Sind Objects365-vortrainierte Apache-Gewichte
   (RF-DETR N–L, D-FINE `obj2coco`) kommerziell nutzbar? Davon hängt ab, ob
   der stärkere Detektor in Frage kommt.
2. Experiment auf den Blender-Szenen: Fisheye direkt gegen zylindrische
   Remap-Ansicht, jeweils mit fester Kachelung (Recall für Spieler unter
   20 px).
3. Domain Gap synthetisch → real: Wie viele echte, selbst gelabelte Frames
   werden gebraucht?
4. Ball: Welche Auflösung bzw. welches FOV ist minimal nötig, damit der Ball
   in der fernen Hälfte überhaupt über 3 px kommt? Diese Frage geht an die
   Hardware-Spezifikation.
