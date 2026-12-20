# Extrinsics einer statischen (Fisheye-)Kamera allein aus den Spielfeldlinien

Research zu Issue #3. Stand: 2026-12-20.

**Frage:** Welche Verfahren und Bibliotheken mit permissiver Lizenz bestimmen Position und Ausrichtung einer statischen Kamera relativ zum Platz, und zwar ohne Startwert, nur aus dem Bild, bei bekannten Intrinsics (auch Fisheye) und bekanntem Platzmodell? Welche Genauigkeit ist erreichbar? Wie robust sind die Verfahren, wenn nur ein Teil des Platzes sichtbar ist? Wie erkennt man, dass sich die Kamera während der Aufnahme verschoben hat?

Kennzeichnung: Aussagen mit Quellenangabe [n] stammen aus der jeweiligen Primärquelle. Was als **(eigene Ableitung)** markiert ist, habe ich aus der Geometrie hergeleitet oder nachgerechnet. Keine Quelle belegt diese Punkte direkt, sie sollten im Prototyp geprüft werden.

---

## Kurzantwort

1. **Die Geometrie ist gelöst, das Problem liegt in der Detektion.** Die Intrinsics sind bekannt und der Platz ist eben. Damit folgen die 6 Freiheitsgrade der Pose direkt aus wenigen Bild-zu-Platz-Korrespondenzen (Punkte oder Linien), etwa über PnP/IPPE in OpenCV (Apache-2.0) [9]. Die Brennweite muss nicht mitgeschätzt werden. Die Broadcast-Verfahren mussten das tun, und es war dort die schwierigste Größe. Schwierig ist bei uns vor allem, Linien und Keypoints robust zu finden und eindeutig zuzuordnen.
2. **Den Stand der Technik für Broadcast-Bilder (Pinhole) liefern PnLCalib [1] und TVCalib [3].** PnLCalib erkennt Keypoints und Linien-Endpunkte, schätzt daraus eine Homographie per DLT/RANSAC und verfeinert sie mit einer Punkt-Linien-Optimierung (PnL). Es braucht keinen Startwert. TVCalib minimiert iterativ einen Segment-Reprojektionsfehler aus mehreren Startwerten. Sein Kalibriermodul braucht kein Training und erlaubt ein beliebiges Distortion-Modell.
3. **Keines der fertigen Pakete ist so für ein kommerzielles Produkt nutzbar.** PnLCalib ist GPL-2.0-or-later, seine Gewichte sind zwar CC BY 4.0, wurden aber auf SoccerNet trainiert. TVCalib ist MIT, seine Segmentierungsgewichte stammen aber ebenfalls aus SoccerNet. Bei der Sportlight-Siegerlösung liegt keine Lizenz bei. SCCvSD ist BSD-2, aber veraltet. „Optimizing through learned errors“ steht unter einer Non-Commercial-Lizenz. Übernehmen lassen sich **die Algorithmen**: TVCalib-Code (MIT), OpenCV (Apache-2.0), Kornia (Apache-2.0), SciPy (BSD-3). **Detektor-Gewichte müssen wir selbst trainieren**, am besten auf synthetisch gerenderten Fisheye-Bildern.
4. **Pinhole-Verfahren lassen sich auf Fisheye übertragen, aber nicht durch Entzerren des ganzen Bildes.** Bei 140–170° Sichtfeld wird ein rektilinear entzerrtes Bild am Rand um den Faktor 8–130 gestreckt **(eigene Ableitung)**. Besser ist es, nur die **erkannten Linienpixel und Keypoints** zu entzerren, also in Sehstrahlen umzurechnen (`cv2.fisheye.undistortPoints`), oder den Reprojektionsfehler direkt im Fisheye-Bild mit dem Vorwärtsmodell zu minimieren, wie TVCalib es mit seiner generischen `distort`/`undistort`-Funktion vorsieht [3].
5. **Die Genauigkeit liegt bei etwa 0,2–0,6 m im Bild-zu-Platz-Fehler.** Broadcast-Verfahren erreichen auf WC14 einen mittleren Projektionsfehler von 0,60 m, auf TS-WorldCup 0,23 m (PnLCalib [1]). Eine Pose-Verfeinerung für **statische 4K-Kameras an Amateurplätzen** erreicht 0,17 m ± 0,11 m [5]. Bei 5–7 m Masthöhe begrenzt der flache Blickwinkel die Genauigkeit auf der gegenüberliegenden Platzseite: Dort entspricht ein Pixel 0,6–1,3 m in Blickrichtung **(eigene Ableitung)**.
6. **Bei teilweise sichtbarem Platz versagen die Verfahren, sobald weniger als etwa 4 eindeutige Merkmale sichtbar sind.** PnLCalib braucht mindestens 4 Keypoints und kalibriert bei Nicht-Hauptkameras nur 78–80 % der Bilder [1]. Für uns ist das harmloser, weil die Kamera statisch ist: Man kalibriert **einmal aus einem Hintergrundbild, über viele Frames gemittelt und ohne Spieler**, nicht pro Frame. Außerdem gibt die Mastgeometrie starke Plausibilitätsbedingungen vor (Kamera außerhalb des Feldes, 3–15 m hoch) **(eigene Ableitung)**.
7. **Eine Verschiebung erkennt man mit einem billigen Wächter pro N Frames.** Er misst entweder den Abstand der erkannten Linien zum projizierten Platzmodell (Chamfer-Distanz) oder die globale Bildbewegung des statischen Hintergrunds gegenüber einem Referenzbild (ORB + RANSAC). Überschreitet einer der Werte eine Schwelle, startet eine lokale Re-Kalibrierung mit der alten Pose als Startwert. Lokale Verfeinerung aus einer alten Pose ist genau der Fall, den die Evolution-Strategy-Arbeit [5] für Wind und Temperaturdrift abdeckt.
8. **Das LLM taugt nicht als Geometrie-Solver, aber als Hypothesen-Filter und Plausibilitätsprüfer.** Laut Anthropic-Doku sind Koordinaten- und Lokalisierungsausgaben „approximate“ [11]. Sinnvoll ist es zu fragen, welche Platzmerkmale sichtbar sind und auf welcher Seite. Ebenso kann es eine Überlagerung des projizierten Modells als „passt/passt nicht“ bewerten.

---

## 1. Geometrische Grundlage

### 1.1 Pose aus ebenem Platz bei bekannten Intrinsics

- Die Feldmarkierungen liegen (näherungsweise) in der Ebene Z = 0. Für eine Pinhole-Kamera gilt dann H ∝ K [r1 r2 t]. Mit bekanntem K folgen r1, r2, t direkt aus der Homographie, und r3 = r1 × r2. Diese Homographie-Zerlegung („HDecomp“) nutzen TVCalib und PnLCalib als Baseline bzw. als Initialisierung [1][3].
- OpenCV bietet für ebene Objekte `SOLVEPNP_IPPE` („Infinitesimal Plane-Based Pose Estimation“) und den global optimalen Löser `SOLVEPNP_SQPNP` (ab 3 Punkten) [9]. Für Fisheye gibt es `cv::fisheye::solvePnP` / `solvePnPRansac`. Sie entzerren die Punkte intern mit `undistortPoints` und rufen danach `cv::solvePnP` auf [9].
- **Linien statt Punkte:** Jede erkannte Platzlinie liefert 2 Bedingungen. PnLCalib kombiniert Punkt- und Linienresiduen in einer Kostenfunktion C = α·Σ Linienfehler + (1−α)·Σ Punktfehler mit α = 0,6, hält K fest und optimiert (R, t) per nichtlinearer Least-Squares-Optimierung [1]. TVCalib verwendet den senkrechten Abstand der Pixel zur reprojizierten Linie, bei Kreisen den Abstand zur nächsten Punktwolke [3]. OpenCV hat keinen PnL-Löser. Mit `scipy.optimize.least_squares` (BSD-3) lässt er sich mit wenig Aufwand nachbauen **(eigene Ableitung)**.
- **Symmetrie (eigene Ableitung):** Der Platz ist punktsymmetrisch zur Mitte und spiegelsymmetrisch zu beiden Mittelachsen. Eine gespiegelte Zuordnung ergäbe eine uneigentliche Rotation (det = −1). Nach der Projektion auf eine echte Rotation läge die Kamera unter dem Boden, so dass der Test „Kamera über dem Platz“ diese Lösung verwirft. Übrig bleibt die **180°-Drehung**, also die Frage, ob die Kamera an dieser oder an der gegenüberliegenden Seitenlinie steht. Aus Linien allein ist das prinzipiell nicht unterscheidbar. Für die 2D-Positionen ist es unerheblich, es braucht nur eine feste Konvention (z. B. „Kamera bei y < 0“). Bei mehreren Kameras muss die Konvention gemeinsam aufgelöst werden. PnLCalib löst die Links-Rechts-Mehrdeutigkeit ebenfalls heuristisch in einem Nachverarbeitungsschritt [1].

### 1.2 Fisheye-Modell

OpenCVs Fisheye-Modul (Kannala-Brandt) definiert θ = atan2(ρ, z) und θ_d = θ(1 + k1θ² + k2θ⁴ + k3θ⁶ + k4θ⁸), Pixel u = f_x·(θ_d/ρ)·x + c_x [9]. Mit k1..k4 = 0 ist das **genau unser equidistantes Modell r = f·θ**. Laut Doku bleibt die Strahlrichtung auch bei und jenseits von 90° erhalten [9]. Es gibt einen Fallstrick: `fisheye::solvePnP` setzt Skew = 0 voraus, man sollte also mit `CALIB_FIX_SKEW` arbeiten [9].

**(eigene Ableitung):** Ein Sehstrahl ist v = (sinθ·cosφ, sinθ·sinφ, cosθ) mit θ = r/f. Eine 3D-Gerade bildet zusammen mit dem Projektionszentrum eine Ebene. Auf der Einheitskugel wird sie deshalb zu einem **Großkreis**, und ihre Ebenennormale n erfüllt nᵀv = 0. Diese Bedingung ist der natürliche Linienresiduum-Term für Fisheye: Man braucht weder ein entzerrtes Bild noch Geradenfits im verzerrten Bild.

---

## 2. Verfahren und Bibliotheken im Überblick

| Verfahren | Prinzip | Startwert nötig? | Distortion / Fisheye | Lizenz Code | Gewichte / Trainingsdaten | Kommerziell nutzbar? |
|---|---|---|---|---|---|---|
| **PnLCalib** (Gutiérrez-Pérez & Agudo, 2024–26) [1] | 2× HRNetV2-w48: Keypoint- und Linien-Endpunkt-Heatmaps; bis zu 30 Linien-Schnittpunkte + Ellipsen-Punkte; DLT+RANSAC → Zhang-Zerlegung → PnL-Refinement | Nein (Voting über Keypoint-Teilmengen und RANSAC-Schwellen) | Paper: Pinhole, Distortion vernachlässigt, als Future Work genannt; Fisheye-Aufnahmen aus dem Tor „cannot be calibrated“ [1]. Repo: Distortion-Optimierung nachträglich ergänzt (`utils_calib_wp.py`) [1a] | **GPL-2.0-or-later** [1a] | CC BY 4.0, aber trainiert auf SoccerNet-Calibration „under a research agreement that has since expired“ [1a] | Code nein (Copyleft). Gewichte formal CC BY, aber Herkunft aus NDA-Daten und keine MIT/Apache/BSD-Lizenz → **nein** |
| **No Bells, Just Whistles (NBJW)** [2] | Vorgänger von PnLCalib, DLT ohne Refinement | Nein | nicht erwähnt | GPL-2.0 (LICENSE-Datei) | SoccerNet, WC14, TSWC | nein |
| **TVCalib** (Theiner & Ewerth, WACV 2023) [3] | DeepLabV3-Segmentierung je Linie/Kreis; differenzierbarer Segment-Reprojektionsfehler; Optimierung von FoV, Pan, Tilt, Roll, t | Ja, Prior-Verteilungen; mehrere Starts (center/left/right), bestes Ergebnis per argmin | **Generisch:** beliebige differenzierbare `distort`/`undistort`-Funktion; radiale k1,k2 gemeinsam optimierbar (via Kornia) [3] | **MIT** [3a] | Segmentierungsmodell `train_59.pt` auf SoccerNet-Calib | **Code ja**, Gewichte nein |
| **Sportlight** (Falaleev & Chen, SN-Challenge-Sieger 2023) [4] | HRNet-Keypoints (57 Punkte inkl. Ellipsen-Tangentenpunkte) + Linien-Detektion + Heuristiken | Nein | – | **keine Lizenzdatei** (= alle Rechte vorbehalten) | SoccerNet | nein |
| **Rypeść et al., Evolution Strategy** (2022) [5] | U-Net-Liniensegmentierung, Warp in Vogelperspektive, ES-Optimierung von 6-DoF-Extrinsics | **Ja**, „reasonably well initialization“ nötig; darf z. B. nicht in die Gegenrichtung schauen [5] | Intrinsics fix und bekannt | kein Code gefunden | In-house-Datensatz | nur als Idee |
| **SCCvSD** (Chen & Little, 2019) [6] | Retrieval in Datenbank synthetischer Kamerabilder (Siamese-Netz) + Lucas-Kanade-Refinement | Nein (Datenbank deckt Pose-Raum ab) | Pinhole | **BSD-2-Clause** | **rein synthetisch** trainiert | Ja, aber veraltet (IoU ≈ 0,95 auf WC14) |
| **Jiang et al. „Optimizing through learned errors“** [7] | gelernter Fehlerschätzer + Gradientenabstieg | Ja | Pinhole | **Non-Commercial-Lizenz (Sportlogiq)** | WC14 | nein |
| **KpSFR** (Chu et al., 2022) [8] | Keypoint-basierte Homographie | Nein | Pinhole | MIT | WC14 / TS-WorldCup (Lizenzlage der Daten unklar) | Code ja, Gewichte fraglich |
| **roboflow/sports** [10] | YOLOv8-Pose für Platz-Keypoints + Homographie | Nein | Pinhole | MIT | Beispiele hängen von `ultralytics` ab (**AGPL-3.0**) | nur ohne ultralytics |
| **OpenCV** calib3d / fisheye [9] | PnP (IPPE, SQPnP, RANSAC), Fisheye-Projektion/Entzerrung, ORB, findHomography | – | Kannala-Brandt, enthält equidistant | **Apache-2.0** | – | **ja** |
| **Kornia** | differenzierbare Geometrie, Distortion-Modelle (von TVCalib genutzt [3]) | – | – | **Apache-2.0** | – | ja |

Zu den Lizenzen: Die Angaben für Code wurden über die GitHub-API bzw. LICENSE-Dateien geprüft. Dass bei Sportlight und sn-calibration eine Lizenz fehlt, zeigt die GitHub-API (`license: null`). Für die SoccerNet-Daten verlangt die Webseite für geschützte Videoinhalte ein NDA über Hugging Face. Zur kommerziellen Nutzung der Calibration-Annotationen sagt sie nichts [12]. Daraus folgt: **SoccerNet, WC14 und TS-WorldCup nicht als Trainingsdaten verwenden**, solange keine schriftliche kommerzielle Erlaubnis vorliegt.

---

## 3. Erreichbare Genauigkeit

### 3.1 Berichtete Werte (Broadcast, Pinhole)

Aus PnLCalib, Tabellen zur Kamerakalibrierung und zur Homographie [1]:

| Datensatz | Methode | JaC@5px | JaC@10 | CR (Abdeckung) | Proj.-Fehler Platz (Mittel / Median) |
|---|---|---|---|---|---|
| SN22-test-center | TVCalib | 54,8 % | 78,5 % | 100 % | – |
| SN22-test-center | PnLCalib SV + PnL | 80,6 % | 91,6 % | 98,7 % | – |
| SN23-test (alle Kameras) | Sportlight [4] | 76,6 % | – | 73,6 % | – |
| SN23-test (alle Kameras) | PnLCalib MV + PnL | 78,7 % | 89,6 % | 78,4 % | – |
| WC14-test | PnLCalib SV + PnL | 85,9 % | 93,7 % | 100 % | **0,60 m / 0,42 m** |
| TS-WorldCup-test | PnLCalib SV + PnL | – | – | – | **0,23 m / 0,20 m** |

- JaC@t ist ein Jaccard-Maß: Eine Linie zählt als korrekt, wenn alle annotierten Punkte innerhalb von t Pixeln (bei 960×540) der projizierten Linie liegen [12a].
- Bei TVCalib bestimmt die **Segmentierungsqualität** das Ergebnis. Mit Ground-Truth-Segmenten erreicht es AC@5 = 65,3 %, mit vorhergesagten 54,8 % [3]. Daraus folgt: Der Detektor ist der Engpass, nicht der Solver.
- **Statische Kameras, Amateurplätze (am nächsten an unserem Fall):** Rypeść et al. nutzen 4K-Kameras in Fußballakademien, die auf 6 Plätzen fest montiert sind. Ihr Pose-Refinement senkt den Real-World-Error (Rückprojektion der Platz-Keypoints) von 2,30 m ± 4,07 auf **0,17 m ± 0,11** (kleine Störung) bzw. von 8,05 m auf **0,20 m ± 0,13** (große Störung) [5]. Das gilt allerdings mit Startwert, nicht ohne.

### 3.2 Übertragung auf unser Setup (eigene Ableitung)

Annahmen: Mast 5 m hinter der Seitenlinie an der Mittellinie, Platz 105 × 68 m, equidistantes Fisheye, 170° über 3840 px Breite. Daraus folgen f ≈ 1294 px/rad, also 0,77 mrad pro Pixel. Der Bodenabstand R wird horizontal gemessen.

| Punkt | R | Depressionswinkel (h = 4,8 / 6,8 m) | m/px in Blickrichtung (h = 4,8 / 6,8) | m/px quer |
|---|---|---|---|---|
| nahe Seitenlinie | 10 m | 25,6° / 34,2° | 0,02 / 0,02 | 0,01 |
| Platzmitte | 30 m | 9,1° / 12,8° | 0,15 / 0,11 | 0,02 |
| nahe Eckfahne | 52,7 m | 5,2° / 7,4° | 0,45 / 0,32 | 0,04 |
| ferne Seitenlinie, Mitte | 73 m | 3,8° / 5,3° | 0,86 / 0,61 | 0,06 |
| ferne Eckfahne | 89,9 m | 3,1° / 4,3° | 1,31 / 0,92 | 0,07 |

Formel: Fehler in Blickrichtung ≈ (R² + h²)/h · δα. Daraus folgt: **Ein Tilt-Fehler von 1 mrad (≈ 0,06°) verschiebt Punkte an der fernen Seitenlinie um 0,6–0,9 m.** Die Kalibrierung muss deshalb winkelgenau im Sub-Milliradiant-Bereich sein. Die ferne Seitenlinie ist das wichtigste Merkmal, weil sie Tilt und Roll fixiert. Für v1 ist ein Ziel von **< 0,3 m in der eigenen Platzhälfte und < 1 m auf der fernen Seite** realistisch, wenn über viele Frames gemittelt und mit Sub-Pixel-Linienfits gearbeitet wird. Das ist eine Schätzung und muss im Prototyp gemessen werden. Als Messgröße bietet sich der kameramodell-unabhängige Benchmark-Ansatz ProCC von Magera et al. an. Er ist ausdrücklich auch für Fisheye-Kameras und statische Kameras gedacht [13].

---

## 4. Robustheit bei teilweise sichtbarem Platz

- **Keypoint-Verfahren brauchen ≥ 4 sichtbare Punkte.** PnLCalib versagt bei Nahaufnahmen mit wenigen Landmarken. Auf SN23-test, das auch Nicht-Hauptkameras enthält, kalibriert es nur 78–80 % der Bilder [1]. Es ergänzt deshalb fehlende Punkte durch Schnittpunkte verlängerter Linien und durch Ellipsen-Tangentenpunkte [1]. Sportlight nutzt 57 Punkte aus demselben Grund [4].
- **Linien- bzw. Segment-Verfahren** wie TVCalib oder der PnL-Term brauchen keine Schnittpunkte. Jede sichtbare Linie trägt bei, auch ohne ihre Endpunkte. Bei einer um 40° geschwenkten Kamera mit nur einer Platzhälfte im Bild sind typischerweise Strafraum, Torraum, Seiten- und Torlinie, Mittellinie und ein Teil des Mittelkreises sichtbar. Das reicht für 6 DoF **(eigene Ableitung)**.
- **Lokale Minima:** TVCalib nennt lokale Minima der gradientenbasierten Optimierung als Hauptgrund für abgewiesene Bilder und startet deshalb aus mehreren Initialisierungen [3]. Rypeść et al. zeigen, dass gradientenbasierte Verfahren bei größeren Störungen „to the wrong local minima“ konvergieren, die Evolution Strategy dagegen nicht [5].
- **Vorteile der statischen Kamera (eigene Ableitung):**
  - Ein **zeitlicher Median über einige hundert Frames** entfernt Spieler und Ball weitgehend, so dass ein sauberes Linienbild entsteht.
  - Die Pose ist für die ganze Aufnahme konstant. Man kann Linienevidenz aus vielen Frames sammeln und braucht keine Echtzeit-Lösung pro Frame.
  - Ohne Nutzer-Startwert bleibt trotzdem ein **Produkt-Prior** zulässig: Kamera außerhalb des Spielfelds, Höhe 3–15 m, schaut auf den Platz. Damit wird eine globale Suche (Grid oder Multi-Start wie bei TVCalib, oder Evolution Strategy wie bei [5]) über Position und Gierwinkel handhabbar.
- **Selbstprüfung:** TVCalib weist Ergebnisse ab, deren Verlust über einer Schwelle τ liegt [3]. Für uns heißt das: Liegt der Reprojektionsfehler nach der Optimierung über der Schwelle, wird nicht kalibriert und der Nutzer bekommt einen Hinweis.

---

## 5. Übertragbarkeit von Pinhole-Verfahren auf Fisheye

Es gibt drei Wege, sortiert nach Empfehlung:

**A. Nur Merkmale entzerren, Geometrie auf Sehstrahlen (empfohlen).**
Der Detektor läuft auf dem Fisheye-Bild, oder auf virtuellen Perspektiv-Ausschnitten (siehe C). Danach werden die gefundenen Linienpixel und Keypoints per θ = r/f in Sehstrahlen umgerechnet (`cv2.fisheye.undistortPoints` mit k = 0 [9]). Pose-Initialisierung und PnL-Refinement arbeiten auf diesen Strahlen: Linien als Großkreise (§1.2), Residuen als Winkel. Es entsteht kein Informationsverlust und keine Interpolation. TVCalibs Kalibriermodul ist genau dafür gebaut: „we define distort(x) … and undistort for its inverse function“, also für ein beliebiges Modell [3].

**B. Ganzes Bild rektilinear entzerren (nur eingeschränkt).**
OpenCV kann es (`fisheye::initUndistortRectifyMap`) [9]. Die Streckung durch die Entzerrung beträgt radial sec²θ und tangential tanθ/θ **(eigene Ableitung)**:

| θ (Halbwinkel) | 40° | 60° | 70° | 75° | 80° | 85° |
|---|---|---|---|---|---|---|
| radiale Streckung | 1,7 | 4,0 | 8,5 | 14,9 | 33 | 132 |
| tangentiale Streckung | 1,2 | 1,65 | 2,25 | 2,85 | 4,1 | 7,7 |

Bei 140–170° Sichtfeld wird also der Rand, und damit oft die ferne Seitenlinie, extrem gestreckt und unscharf. Ab 180° ist das Verfahren mathematisch unmöglich. Es taugt deshalb nur für einen zentralen Ausschnitt.

**C. Mehrere virtuelle Pinhole-Ansichten.**
Man rendert z. B. 3–5 perspektivische Ausschnitte mit je ~60–80° Sichtfeld, ausgerichtet auf Platzregionen, und lässt darin einen pinhole-trainierten Detektor laufen. Die Ergebnisse werden in Sehstrahlen zurückgerechnet (dann weiter wie A) **(eigene Ableitung)**.

**Die Domänenlücke bleibt in allen drei Varianten** **(eigene Ableitung)**. Broadcast-Kameras hängen hoch auf der Tribüne und haben enge Sichtfelder. Unsere Kamera steht 5–7 m hoch direkt an der Seitenlinie und sieht den Platz extrem flach, mit starker Verkürzung und dünnen, fernen Linien. Hinzu kommen Amateurplätze: Kunstrasen mit Linien anderer Sportarten, verblasste Linien, Zäune. Vortrainierte Broadcast-Detektoren dürften daher schlecht übertragen. Das ist auch unabhängig von der Lizenz ein Grund, **eigene Detektoren auf synthetischen Fisheye-Renderings** zu trainieren. Chen & Little zeigen, dass ein rein synthetisch trainiertes Verfahren auf echten Broadcast-Bildern funktioniert (IoU ≈ 0,95 auf WC14) [6].

---

## 6. Verschiebung der Kamera während der Aufnahme erkennen

Laut Rypeść et al. verschieben Wind und Temperatur statische Kameras messbar. Das Translationsrauschen war dabei etwa 20-mal größer als das Rotationsrauschen [5]. Das Paper zeigt Kameras, die drei Monate lang nicht nachkalibriert wurden [5]. Bei einem mobilen Mast sind zusätzlich Stöße und das Nachgeben des Mastes zu erwarten.

Vorschlag (eigene Ableitung, Bausteine aus OpenCV [9]):

1. **Referenz:** Nach der Erstkalibrierung werden ein Referenz-Hintergrundbild und die projizierte Linienmaske gespeichert.
2. **Billiger Wächter alle N Frames (z. B. 1 s):**
   - (a) **Bildbewegung des Hintergrunds:** ORB-Features in statischen Bildbereichen (Zäune, Gebäude, Flutlichtmasten, Linien), Matching gegen die Referenz, robuste Schätzung der Rotation auf Sehstrahlen (bzw. Homographie per `findHomography` mit RANSAC). Ein Median-Versatz über ~1 px bedeutet Bewegung.
   - (b) **Linienresiduum:** Chamfer-Distanz zwischen erkannten Linienpixeln und projiziertem Platzmodell (Distanztransformation). Ein Anstieg über die Schwelle bedeutet Bewegung.
   - (a) misst Kamerarotation sehr empfindlich. (b) misst das, was zählt: die Platzregistrierung.
3. **Reaktion:**
   - Schnelle, kurze Ausschläge, die zur Referenz zurückkehren, sind Wackeln (Wind). Dann je Frame eine kleine Rotationskorrektur anwenden oder die Frames markieren.
   - Ein dauerhafter Versatz ist eine Verschiebung. Dann eine **lokale Re-Kalibrierung mit der alten Pose als Startwert**: Evolution Strategy [5] oder Least Squares. Das ist erheblich einfacher als die Erstkalibrierung, weil der Startwert nahe liegt.
4. Ausgabe: eine Pose-Zeitreihe mit Segmenten und einem Qualitätswert pro Segment.

---

## 7. Rolle des multimodalen LLM (Anthropic API)

- **Nicht als Geometrie-Solver:** Die Anthropic-Doku schreibt: „Claude's coordinate and localization outputs are approximate“, und rät, Ausgaben vor Verwendung zu verifizieren [11]. Große Bilder werden je nach Modell auf eine Maximalkante herunterskaliert, z. B. 3840×2160 auf 1456×819 oder 2576×1449 [11]. Das ist für Sub-Pixel-Linien ungeeignet.
- **Sinnvoll (eigene Ableitung):**
  - (1) **Hypothesen-Pruning:** „Welche Platzmerkmale sind sichtbar (Strafraum links/rechts, Mittelkreis, ferne Seitenlinie)? Gibt es fremde Linien, z. B. von Kleinfeld oder Hockey?“ Das schränkt die Zuordnungssuche ein.
  - (2) **Abschlussprüfung:** Das projizierte Platzmodell wird als Overlay gerendert, und das LLM beurteilt, ob die Linien passen oder wo sie abweichen. Das ist eine zweite, unabhängige Selbstverifikation neben dem Residuum.
  - (3) Erkennen ungeeigneter Aufnahmen, z. B. Nebel, Nacht oder Kamera verdeckt.

---

## 8. Empfehlung für v1

1. **Hintergrundbild:** zeitlicher Median über ~10–30 s Video, verteilt über die Aufnahme.
2. **Liniendetektion:** eigenes, kleines Segmentierungsnetz (z. B. U-Net, Architektur frei wählbar), das pro Platzlinie bzw. Kreisbogen ein Label vergibt. Trainiert wird **ausschließlich auf synthetischen Renderings** mit unserem Kameramodell (equidistant, Höhe 3–15 m, Abstand und Schwenk randomisiert, Rasen- und Lichtvariation, Fremdlinien, Zäune). Für den ersten Prototyp genügen klassische Weiß-auf-Grün-Ridge-Filter ohne Label, dann allerdings mit kombinatorischer Zuordnung.
3. **Sehstrahlen:** Linienpixel → Einheitsvektoren über θ = r/f (OpenCV-Fisheye oder eigene 5 Zeilen).
4. **Globale Initialisierung ohne Nutzer-Startwert:** Multi-Start oder Evolution Strategy über Kamera-Position (x, y außerhalb des Feldes, h ∈ [3, 15] m) und Gier, Nick und Roll, mit Chamfer-Kosten auf der Kugel, nach dem Muster von TVCalib-Multi-Init [3] und ES [5]. Alternativ, wenn Keypoints erkannt werden: SQPnP/IPPE auf ≥ 4 Punkten [9] mit RANSAC über Zuordnungshypothesen.
5. **Verfeinerung:** Punkt- und Linien-Least-Squares (PnL-Kostenfunktion wie [1]) mit SciPy. TVCalibs MIT-Code kann als Referenzimplementierung dienen [3a].
6. **Selbstverifikation:** Residuum-Schwelle (vgl. τ bei TVCalib [3]), optional LLM-Overlay-Check. Bei Fehlschlag gibt es klares Nutzerfeedback statt eines stillen Fehlers.
7. **Drift-Wächter** wie in §6.

Lizenzen in dieser Pipeline: OpenCV (Apache-2.0), SciPy (BSD-3), PyTorch (BSD-3), Kornia (Apache-2.0), TVCalib-Ideen und -Code (MIT). Die Gewichte sind eigene, auf eigenen synthetischen Daten trainiert. GPL- und NC-Code (PnLCalib, NBJW, Jiang et al.), Gewichte ohne Lizenz (Sportlight) und `ultralytics` (AGPL-3.0) sind nicht enthalten.

---

## Offene Punkte / Unsicherheiten

- Es wurde **keine Veröffentlichung gefunden, die genau unseren Fall untersucht**: statisches Fisheye, flacher Mast, Amateurplatz, automatische Registrierung. Die Übertragbarkeit ist begründet, aber nicht belegt.
- Die Genauigkeitsziele in §3.2 sind Hochrechnungen und müssen mit Ground Truth gemessen werden, z. B. mit GNSS-eingemessenen Markern auf einem Testplatz.
- Wie gut synthetisch trainierte Liniendetektoren auf echten Amateurplätzen funktionieren (Sim-to-Real), ist das Hauptrisiko.
- Ein Platzmodell aus Google Maps hat eigene Fehler, etwa wenn Linienmaße von der Norm abweichen. Die Kalibrierung kann Platzmaße nicht von Pose-Fehlern trennen, wenn das Modell falsch ist.
- Der genaue Lizenztext der SoccerNet-Calibration-Daten wurde nicht eingesehen, weil das NDA erst nach Anmeldung zugeschickt wird. Er ist für uns irrelevant, solange wir die Daten nicht nutzen.

---

## Quellen

- [1] Gutiérrez-Pérez, Agudo: *PnLCalib: Sports Field Registration via Points and Lines Optimization*, arXiv:2404.08401v5 (2026). https://arxiv.org/html/2404.08401v5
- [1a] Repo und Lizenz: https://github.com/mguti97/PnLCalib (LICENSE: GPL-2.0-or-later; README „License“: Gewichte CC BY 4.0)
- [2] Gutiérrez-Pérez, Agudo: *No Bells, Just Whistles: Sports Field Registration by Leveraging Geometric Properties*, CVPRW 2024. https://github.com/mguti97/No-Bells-Just-Whistles (LICENSE: GPL-2.0)
- [3] Theiner, Ewerth: *TVCalib: Camera Calibration for Sports Field Registration in Soccer*, WACV 2023, arXiv:2207.11709. https://arxiv.org/abs/2207.11709
- [3a] Repo: https://github.com/mm4spa/tvcalib (MIT)
- [4] Falaleev, Chen: *Enhancing Soccer Camera Calibration Through Keypoint Exploitation*, ACM MMSports 2024, arXiv:2410.07401. Repo (ohne Lizenzdatei): https://github.com/NikolasEnt/soccernet-calibration-sportlight
- [5] Rypeść, Kurzejamski, Komorowski: *Sports Camera Pose Refinement Using an Evolution Strategy*, arXiv:2211.02143. https://arxiv.org/abs/2211.02143
- [6] Chen, Little: *Sports Camera Calibration via Synthetic Data*, CVPRW 2019, arXiv:1810.10658. Re-Implementierung: https://github.com/lood339/SCCvSD (BSD-2-Clause)
- [7] Jiang et al.: *Optimizing Through Learned Errors for Accurate Sports Field Registration*, WACV 2020. https://github.com/vcg-uvic/sportsfield_release (LICENSE: „Noncommercial research use only“, Sportlogiq Inc.)
- [8] Chu et al.: *Sports Field Registration via Keypoints-aware Label Condition*, CVPRW 2022. https://github.com/ericsujw/KpSFR (MIT)
- [9] OpenCV 4.x, `modules/calib3d/include/opencv2/calib3d.hpp` (Fisheye-Modell, `solvePnP`-Flags IPPE/SQPNP, `fisheye::solvePnP`, `fisheye::undistortPoints`). https://github.com/opencv/opencv/blob/4.x/modules/calib3d/include/opencv2/calib3d.hpp (Apache-2.0)
- [10] Roboflow Sports: https://github.com/roboflow/sports (MIT; `examples/soccer/requirements.txt` → `ultralytics`, AGPL-3.0)
- [11] Anthropic: *Vision* (Limitations, Resolution). https://platform.claude.com/docs/en/build-with-claude/vision
- [12] SoccerNet Data: https://www.soccer-net.org/data
- [12a] SoccerNet Calibration DevKit (Metrik, Kameramodell): https://github.com/SoccerNet/sn-calibration
- [13] Magera et al.: *A Universal Protocol to Benchmark Camera Calibration for Sports*, CVPRW 2024, arXiv:2404.09807. https://arxiv.org/abs/2404.09807
- Weitere Lizenzprüfungen per GitHub-API: kornia/kornia (Apache-2.0), scipy/scipy (BSD-3-Clause), ultralytics/ultralytics (AGPL-3.0).
