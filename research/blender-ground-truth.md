# Ground Truth aus der Blender-Szene und Entstehung des Testvideos

Research zu Issue #5. Stand: 2026-12-20, Blender 5.3.1 (hash 6dba84d904e6).

Untersucht wurden:

- `abstoss_433_vs_442raute.blend`: headless per bpy abgefragt, nie gespeichert. Das Änderungsdatum ist weiterhin 2026-12-17 22:07.
- `abstoss_k06_beide_4m80.mp4`: mit OpenCV ausgelesen.
- Die vier eingebetteten Texte. Sie liegen unverändert unter [`blender-scripts/`](blender-scripts/).

Zeilenangaben wie `build.py:222` beziehen sich auf diese Dateien. Messwerte stammen aus eigenen Skripten, siehe „Methode“ am Ende.

## Kurzfassung

1. **Bodenreferenzpunkt:** Pro Spieler eignet sich der **Ursprung des Armature-Objekts** (`A_02_RAV` usw.). Er liegt immer bei z = 0 und ist genau der Laufweg `P[name]` aus `choreo.py`. Das Becken-Bone liegt in jedem Frame exakt senkrecht darüber (Abweichung 0,000 m). Der Schwerpunkt des sichtbaren Körpers weicht im Mittel 7 cm ab (p95 12 cm, max. 17 cm). Die Mitte zwischen den Knöcheln weicht im Mittel 5 cm ab (p95 13 cm, max. 33 cm).
2. **Team, Rolle, Track-ID:** Sie stehen nur im Namen (`<Team>_<Rückennummer>_<Rolle>`, z. B. `B_10_ZOM`) und in der Collection (`Team_A_433`, `Team_B_442_Raute`). Custom Properties gibt es keine. Der Objektname ist stabil und taugt als Track-ID.
3. **Ball:** `Ball_Spielball` liefert je Frame die 3D-Position. z ist **konstant 0,122 m** (Radius 0,11 + Linienhöhe 0,012). Der Ball ist in dieser Szene also nie in der Luft, auch beim Abstoß nicht.
4. **Projektion:** `project()` aus `kameras.py` passt pixelgenau zum Video. Formel: Pixel x = u·1280 (+1280 für die rechte Hälfte), Pixel y = (1−v)·720. Links liegt `Kamera_K06_Links_4m80`, rechts `Kamera_K06_Rechts_4m80`. Video-Frame n (1-basiert) entspricht Blender-Frame n.
5. **Renderer:** **Eevee** (TAA 32 Samples, AgX). Er rendert in 5.3.1 die Fisheye-Kamera, obwohl das Handbuch Panorama-Kameras als „Cycles only“ führt. Ein Eevee-Render von Frame 49, auf 1280×720 verkleinert, erreicht gegen das Video 41,2 dB PSNR. Cycles erreicht 37,6 dB.
6. **Komposition:** Zwei Renders mit 1920×1080, flächengemittelt auf 1280×720 verkleinert und nebeneinandergesetzt. Kodiert wurde mit **Blenders eigenem FFmpeg**: Lavf62.12.100 und die x264-Parameter `crf=20 keyint=15 bframes=0` entsprechen genau den Einstellungen in `kameras.py`. Der Kompositionsschritt selbst ist **nicht in der .blend gespeichert**: kein VSE-Strip, kein Compositor-Baum, keine zweite Szene.
7. **Renderzeit** auf diesem Laptop (Intel Core Ultra 5 235U, Intel Graphics): **etwa 9–11 s je Frame und Kamera** bei 1920×1080 mit Eevee. Das ganze Testvideo (391 Frames × 2 Kameras) braucht also rund 2,2 h. Ein GT-Export aller 391 Frames dauert etwa 4 s, ein Neuaufbau der Szene per `build.py` 2 s.
8. **Variationen:** Leicht änderbar sind die Laufwege, Ballkontakte und Dauer (`choreo.py`), Trikotfarben, Licht und Himmel (`build.py`) sowie Mastposition, Höhen, Neigungen, Öffnungswinkel und Auflösung (`kameras.py`). Der Neuaufbau ist deterministisch, alle Zufallsquellen haben feste Seeds.

## 1. Wie die Skripte zusammenhängen

| Skript | Aufgabe | Abhängigkeit |
|---|---|---|
| `choreo.py` | Reines numpy: Laufwege `P[name]` (x,y), Blickrichtung `Y[name]` (yaw) und Ballweg `ball` (x,y) mit 120 Hz (`FPS=30`, `SUB=4`) über `DUR=13 s`. Enthält Ereignisliste `EVENTS`, Schlüsselspieler `KEY` (Wegpunkte), Blockspieler `BLOCK` (reagieren verzögert auf den Ball) und `check()` (Plausibilitätsbericht). | keine |
| `gait.py` | Prozedurale Körperanimation: Schrittphasen, weltfest aufgesetzte Füße, Bein-IK, Oberkörper, Kopf zum Ball, Schuss-, Annahme- und Dribbelbewegungen. Liefert Bone-Rotationen `D` und den Beckenhub `pel`. | `from choreo import *` |
| `build.py` | Baut die Collections `Platz`, `Team_A_433`, `Team_B_442_Raute` und `Ball` neu. Rasen, Linien, Tore, Eckfahnen, Sonne, 22 Figuren (Mesh, Armature, Rückennummer), Ball. Backt alles als lineare Keyframes für die Frames 1–391, setzt Timeline-Marker und Welt. | lädt `choreo.py` und `gait.py` aus den eingebetteten Texten (`build.py:5-11`) |
| `kameras.py` | Eigene Collection `Kamera`: Umland, Stativ, Halterungen und 6 Fisheye-Kameras. Setzt Auflösung und FFmpeg-Ausgabe. Enthält `project()`. | unabhängig von den anderen |

Ablauf in Blender laut Docstrings: `choreo.py` ändern, dann `build.py` ausführen (Alt+P). `kameras.py` wird getrennt ausgeführt (`build.py:1-2`, `kameras.py:5`).

Headless klappt der Neuaufbau ohne Speichern so:

```python
g = {'__name__': '__main__'}
exec(compile(bpy.data.texts['build.py'].as_string(), 'build.py', 'exec'), g)
ok, report, info = g['RESULT']
```

Gemessen: 2,1 s, `ok=True`. Die Positionen aller Armatures und des Balls in den Frames 1, 100, 250 und 391 sind danach **bitgleich** mit der gespeicherten Szene. Die Animation ist also vollständig aus den Skripten reproduzierbar.

## 2. Ground Truth je Frame

### 2.1 Zeitachse

- `frame_start=1`, `frame_end=391`, 30 fps (`build.py:253`). Es gilt Zeit t = (Frame−1)/30 s.
- Intern rechnet `choreo.py` mit 120 Hz. Gebacken wird jeder 4. Schritt (`ix=np.arange(len(frames))*ch.SUB`, `build.py:222`), linear interpoliert. In ganzen Frames entsprechen die Keyframe-Werte also genau dem choreografierten Zustand.
- Timeline-Marker bei `round(t*30)+1` (`build.py:258-259`): 49 Abstoss TW, 82/106 RIV Annahme/Pass, 145/172 RAV Annahme/Pass, 199 Doppelpass, 235 Mitnahme, dann Dribbling bei 268, 301, 319, 337, 355 und 373.

### 2.2 Spielerposition: welcher Referenzpunkt?

Aufbau einer Figur (`build.py:221-231`):

- Das Armature-Objekt `<Name>` bekommt `location.x/y = P[name]` und `rotation_euler.z = Y[name]`. `location.z` wird nicht animiert und bleibt 0.
- Das Mesh `<Name>_Koerper` ist per Parent und Armature-Modifier daran gebunden.
- Der Beckenknochen `Becken` (Kopf bei z = 0,92 m in Ruhelage, `build.py:159`) wird nur **vertikal** verschoben: `pel = [0, 0, hz−HIPZ]` (`gait.py:156`). Er dreht sich um seinen Kopf. Alle anderen Knochen hängen daran.
- Die Füße stehen weltfest auf dem Rasen, Schrittfolge und IK kommen aus `gait.py:54-87`, `gait.py:158-168`.
- Die Objektskalierung `sc` liegt zwischen 0,975 und 1,04. Torhüter haben 1,05 (`build.py:197`). Sie skaliert die Figur um den Ursprung, verschiebt ihn also nicht.

Gemessen über alle 391 Frames × 22 Spieler (Körpermesh nach Modifier, jedes 10. Frame):

| Referenz | Abstand xy zum Armature-Ursprung: Mittel / p95 / Max |
|---|---|
| Kopf des Beckenknochens (Welt) | 0,000 / 0,000 / 0,000 m |
| Mitte der beiden Knöchel (`Fuss.L/R` head) | 0,052 / 0,134 / 0,333 m |
| Schwerpunkt der Mesh-Vertices | 0,074 / 0,116 / 0,169 m |
| Mitte der Mesh-Bounding-Box | 0,083 / 0,143 / 0,265 m |
| Mitte der Vertices mit z < 0,15 m (Fußbereich) | 0,145 / 0,394 / 0,570 m |

Weitere Werte: Ursprung z immer 0; x zwischen −48,4 und 46,7 m; y zwischen −31,0 und 31,0 m; Spielertempo max. 7,6 m/s. Der Mesh-Boden liegt zwischen −0,008 und 0,19 m (Fuß im Rasen bzw. beide Füße kurz in der Luft). Der Mesh-Kopf liegt zwischen 1,69 und 1,92 m.

**Empfehlung:** Als Ground-Truth-Position den Armature-Ursprung (x, y) exportieren, also den Bodenpunkt senkrecht unter dem Becken. Er ist glatt, hängt nicht von Schritten ab und liegt sichtbar zwischen den Füßen (siehe Overlay in Abschnitt 3.3). Gegen den sichtbaren Körper ist mit einer systematischen Unschärfe von etwa 0,1 m (typisch) bis 0,3 m (Ausfallschritt, Schuss) zu rechnen. Eine Toleranz in dieser Größenordnung gehört in die Bewertungsmetrik. Fußmittelpunkt und Mesh-Fußpunkt sind schlechter: Sie springen mit der Schrittphase.

Zusätzlich lassen sich je Frame mit geringem Aufwand exportieren: Blickrichtung `rotation_euler.z` (rad), Kopfhöhe (`Kopf` tail) sowie aus den projizierten Mesh-Vertices eine 2D-Bounding-Box je Kamera, falls ein Detektor bewertet werden soll.

### 2.3 Team, Rolle, Rückennummer

- Namen aus `choreo.NAMES`, Format `<Team>_<Nr>_<Rolle>`.
  - Team A: `A_01_TW, A_02_RAV, A_03_LAV, A_04_RIV, A_05_LIV, A_06_ZDM, A_07_RA, A_08_HR, A_09_ST, A_10_HL, A_11_LA`
  - Team B: `B_01_TW, B_02_RV, B_03_LV, B_04_IVR, B_05_IVL, B_06_ZDM, B_07_HR, B_08_HL, B_09_STL, B_10_ZOM, B_11_STR`
- Team = erster Buchstabe (`build.py:195`). Torwart = Endung `TW`. Die Rückennummer `int(name[2:4])` wird als Geometrie auf den Rücken modelliert (`build.py:204`).
- Collections: `Team_A_433` und `Team_B_442_Raute` (`build.py:256`). **Keine Custom Properties** an Objekten, Collections oder der Szene (per bpy geprüft).
- Trikotfarben (`build.py:191-192`): A rot `#C4161C`, Hose weiß; B blau `#1746B8`, Hose dunkelblau. Torwart A gelb `#E3D21B`, Torwart B lila `#7A2FA8`. Die Torhüter haben also eigene Farben. Für die Teamzuordnung zählen sie laut GLOSSARY trotzdem zu ihrem Team.
- Spielrichtung: Team A spielt nach +x (`choreo.py:2`), sein Tor `Tor_A` steht bei x = −52,5.
- Schiedsrichter oder andere Personen („Sonstige“ im GLOSSARY) gibt es in der Szene nicht.

### 2.4 Ball

- Objekt `Ball_Spielball` (Collection `Ball`): Icosphere mit Radius `R_BALL = 0,11` m (`choreo.py:65`, `build.py:236`).
- `location.x/y` = `ball` aus `choreo.py`. `location.z` = `R_BALL + 0,012` = **0,122 m konstant** (`build.py:246`). Die Rotation ist als Rollbewegung gebacken (Quaternion).
- Gemessen: z in allen Frames 0,122. Start (−47,33; −3,09), Ende (6,93; −24,35). Max. 14,4 m/s.
- **Lücke für v1-Tests:** Der Ball ist hier nie in der Luft. Hohe Bälle, Ballverdeckung durch Spieler in der Luft und Ballhöhe werden von dieser Szene nicht abgedeckt.

### 2.5 Kameras: Pose und Linse

Aus `kameras.py:8-16` und `kameras.py:65-72`, per bpy bestätigt:

| Kamera | Position (m) | rotation_euler (°) | Öffnungswinkel (Diagonale) | k1 |
|---|---|---|---|---|
| `Kamera_AKASO_6m80` | (0, −38,885, 6,80) | (60, 0, 0) | 170° | −0,0718338 |
| `Kamera_K06_Links_6m80` | (−0,12, −38,885, 6,80) | (57,5, 0, 37,5) | 140° | −0,0591572 |
| `Kamera_K06_Rechts_6m80` | (0,12, −38,885, 6,80) | (57,5, 0, −37,5) | 140° | −0,0591572 |
| `Kamera_AKASO_4m80` | (0, −38,885, 4,80) | (60, 0, 0) | 170° | −0,0718338 |
| `Kamera_K06_Links_4m80` | (−0,12, −38,885, 4,80) | (62,5, 0, 40) | 140° | −0,0591572 |
| `Kamera_K06_Rechts_4m80` | (0,12, −38,885, 4,80) | (62,5, 0, −40) | 140° | −0,0591572 |

- Alle: `type='PANO'`, `panorama_type='FISHEYE_LENS_POLYNOMIAL'`, `k0=k2=k3=k4=0`, `sensor_width=36`, `sensor_fit='HORIZONTAL'`, kein Shift, nicht animiert. `fisheye_fov` = Öffnungswinkel + 2°. Der Bildkreis ist damit größer als die Bilddiagonale, es gibt keine schwarzen Ecken.
- Die Mastposition `POS=(0,−39)` liegt 5 m hinter der Seitenlinie auf Höhe der Mittellinie. Die Kameras sitzen 0,115 m davor (y = −38,885).
- Linsenmodell: äquidistant, r = θ/|k1| (r in mm auf dem Sensor, θ Winkel zur optischen Achse). k1 ist so gewählt, dass die halbe Diagonale des 16:9-Sensors (36 × 20,25 mm) dem halben Herstellerwinkel entspricht (`kameras.py:4`, `kameras.py:71`). Das Blender-Handbuch definiert θ = k0 + k1·r + … ([Cycles › Cameras › Fisheye Lens Polynomial](https://docs.blender.org/manual/en/latest/render/cycles/object_settings/cameras.html)). Das negative k1 liefert hier ein positives θ.
- Daraus folgen Intrinsische Parameter für die Software (Hauptpunkt in der Bildmitte):
  - K-06: f = 1/|k1| = 16,904 mm, also **901,6 px bei 1920 Breite bzw. 601,0 px bei 1280 Breite**.
  - AKASO: f = 13,921 mm, also 742,5 px bzw. 495,0 px.

## 3. Projektion: passt `project()` zum Video?

### 3.1 Die Funktion

`kameras.py:18-22` rechnet Weltpunkte ins Kamerasystem um und normiert sie. Dann gilt θ = arccos(−z_cam), r = −θ/k1, φ = atan2(y_cam, x_cam). Daraus folgen u = 0,5 + r·cos φ / 36 und v = 0,5 + r·sin φ / (36·9/16).

- u und v sind auf das Bild normiert (0..1). **v zählt von unten.**
- Die Funktion prüft weder den Bildrand noch Verdeckung.

### 3.2 Abbildung auf das Video

`abstoss_k06_beide_4m80.mp4`: 2560×720, 30 fps, 391 Frames, H.264.

- Links: `Kamera_K06_Links_4m80` (schwenkt +40°, blickt auf x < 0).
- Rechts: `Kamera_K06_Rechts_4m80`.
- Pixel: x = u·1280 + (0 links | 1280 rechts), y = (1 − v)·720.
- Video-Frame-Index i (0-basiert, OpenCV) entspricht Blender-Frame i+1.

### 3.3 Stichprobe

Ball und alle 22 Spieler-Ursprünge wurden für die Frames 1, 49, 200 und 380 projiziert und ins Video gezeichnet. In vergrößerten Ausschnitten von Frame 49 liegen die Markierungen für nahe und ferne Spieler in beiden Hälften mittig zwischen den Füßen. Die Ballmarkierung sitzt auf dem Ball am Fuß des Torwarts (Abstoß-Frame). Eine sichtbare Abweichung liegt unter etwa 1–2 px.

Abdeckung über alle Frames (ohne Verdeckung):

- Ball: in 99 % der Frames links, in 23 % rechts, in 0 % in keiner Hälfte. Am Ende läuft er nach x > 0 und ist dann nur noch rechts zu sehen.
- Spieler: alle 22 in jedem Frame in mindestens einer Hälfte, im Mittel 7,9 gleichzeitig in beiden. Für das Zusammenführen der Ansichten gibt es also eine echte Überlappung.

### 3.4 Pixelvergleich

Frame 49 bzw. 200 wurde neu gerendert (1920×1080), mit `cv2.INTER_AREA` auf 1280×720 verkleinert und mit der Videohälfte verglichen:

| Vergleich | PSNR |
|---|---|
| Eevee, K06 links, Frame 49 vs. Video-Frame 49 links | **41,2 dB** (bester Versatz 0/0 px) |
| derselbe Render vs. Video-Frame 48 / 50 | 39,5 / 39,2 dB |
| Eevee, K06 rechts, Frame 200 vs. Video-Frame 200 rechts | **41,9 dB** |
| derselbe Render vs. Video-Frame 199 / 201 | 37,4 / 36,9 dB |
| Eevee, K06 links, Frame 200 vs. Video-Frame 200 links | 40,8 dB |
| Eevee rechts, Frame 200 vs. Video-Frame 200 **links** (Gegenprobe) | 21,6 dB |
| Eevee direkt in 1280×720 gerendert vs. Video-Frame 49 links | 39,6 dB |
| Cycles (32 Samples), Frame 49 vs. Video-Frame 49 links | 37,6 dB |

Damit sind Frame-Zuordnung, Seitenzuordnung, Renderer (Eevee) und Herkunft (1920×1080 flächengemittelt verkleinert, nicht direkt 720p) belegt. Die Restdifferenz liegt nur an Kanten (Resampling und H.264).

## 4. Wie das Nebeneinander-Video entstand

Fest steht:

- Die Szene rendert mit `BLENDER_EEVEE`, `taa_render_samples=32`, View Transform AgX, ohne Raytracing, mit Schatten. Auflösung 1920×1080 bei 100 %. Ausgabe `//aufnahme.mp4`, FFMPEG/MPEG4/H264, `constant_rate_factor='HIGH'`, `gopsize=15`, keine B-Frames (`kameras.py:84-88`, per bpy bestätigt). Aktive Kamera ist in der gespeicherten Datei `Kamera_AKASO_6m80`.
- In Blender 5.3.1 gilt `HIGH` = CRF 20 (aus der RNA-Enum: PERC_LOSSLESS 17, HIGH 20, MEDIUM 23, …).
- Das MP4 enthält `Lavf62.12.100` und x264 core 164 mit `crf=20.0 keyint=15 bframes=0 rc=crf`. Blender 5.3 liefert `avformat-62.dll` mit genau der Version 62.12.100 mit. Ein `ffmpeg` ist im System nicht installiert. Die Defaults der ffmpeg-CLI wären außerdem keyint 250, bframes 3, crf 23.
- In der .blend gibt es nur eine Szene, keine Sequencer-Strips (`strips_all` leer) und keinen Compositor-Node-Baum. Kein Skript enthält einen Kompositionsschritt.

Daraus folgt mit hoher Sicherheit: Beide K-06-Ansichten (4,80 m) wurden mit Eevee in 1920×1080 gerendert. Das Video **mit Blenders eigenem FFmpeg und den `kameras.py`-Kodiereinstellungen** zusammengesetzt und geschrieben, vermutlich in einer temporären VSE-Szene mit 2560×720 und zwei auf 2/3 skalierten Strips, die nicht gespeichert wurde. Belegt ist das Ergebnis, nicht die Werkzeugkette. **Der genaue Kompositionsschritt lässt sich aus der .blend nicht reproduzieren** und muss für die Testpipeline neu geschrieben werden.

Ein reproduzierbarer Ersatz, gegen den das bestehende Video mit etwa 41 dB übereinstimmt:

1. Je Kamera headless rendern: `scene.camera = …`, PNG-Sequenz in 1920×1080.
2. Je Frame beide Bilder mit Flächenmittelung (`cv2.INTER_AREA`) auf 1280×720 verkleinern, `hconcat` links | rechts.
3. Mit H.264, CRF 20, GOP 15, ohne B-Frames kodieren. Alternativ Blender-VSE per Skript.

## 5. Renderer und Renderzeit

Gemessen auf dem Entwicklungsrechner (Intel Core Ultra 5 235U, Intel Graphics iGPU), `blender -b … --python …`, nur PNG in den Temp-Ordner:

| Einstellung | Zeit je Frame |
|---|---|
| Eevee, 1920×1080, TAA 32, erstes Frame (inkl. Shader-Kompilierung) | 10,1 s |
| Eevee, 1920×1080, Folgeframes (6 Messungen, beide K-06) | 8,4–11,0 s |
| Eevee, 1280×720 direkt | 5,9–6,1 s |
| Cycles, 1920×1080, 32 Samples (oneAPI-GPU), Denoising an | 26,4 s |

Hinzu kommen etwa 1–2 s Blender-Start je Prozess. Für das komplette Testvideo (391 × 2 Renders) sind also **etwa 2–2,5 h** nötig. Die Szene selbst ist mit 4096 Cycles-Samples (Default) für Cycles nicht praktikabel eingestellt.

**Hinweis Eevee und Fisheye:** Das Blender-Handbuch nennt Panorama-Kameras „Cycles Only“ ([Render › Cameras](https://docs.blender.org/manual/en/latest/render/cameras.html)). Die Eevee-Limitations-Seite nennt „Only perspective and orthographic projections“ ([EEVEE › Limitations](https://docs.blender.org/manual/en/latest/render/eevee/limitations/limitations.html)). Geprüft wurde das gegen die mit dem Blender-MCP gebündelte Handbuchfassung. In Blender 5.3.1 rendert Eevee die `FISHEYE_LENS_POLYNOMIAL`-Kamera aber nachweislich korrekt: gekrümmte Linien, pixelgenaue Übereinstimmung mit `project()`, 41 dB gegen das Video. Das Testsetup hängt damit an Blender ≥ 5.3. Beim Versionswechsel ist zu prüfen, ob Eevee das noch kann. Sonst bleibt Cycles mit etwa 2,5× Renderzeit.

## 6. Leicht änderbare Parameter für Variationen

Nach jeder Änderung `build.py` (Szene) bzw. `kameras.py` (Kameras) ausführen. Beide ersetzen nur ihre eigenen Collections.

`choreo.py` (Spielsituation):

- `DUR` (13 s), `FPS` (30). `SUB` steuert die interne Auflösung.
- `EVENTS`: Ballkontakte (Zeit, Spieler, Art `kick|touch|dribble`, Fuß, Marker-Text).
- `KEY`: Wegpunkte `(t, x, y)` der Schlüsselspieler.
- `BLOCK`: Grundposition, Ballfolge-Faktoren `kx, ky`, Reaktionszeit und Offsets der übrigen Spieler. Hier lassen sich z. B. Pulks und dichte Situationen erzeugen.
- `FACE`: feste Blickrichtungen.
- `R_BALL`: Ballradius.
- Die Zufallsanteile (`wander`) haben feste Seeds und sind damit deterministisch.

`build.py` (Aussehen):

- `KIT`: Trikot-, Hosen-, Stutzen- und Nummernfarben je Team und Torwart. Wichtig für Tests der Teamzuordnung, z. B. ähnliche Farben.
- `SK/HR/BO`: Haut-, Haar- und Schuhfarben. Seed `default_rng(i*7+3)`.
- Größenstreuung `sc` (`uniform(.975,1.04)`).
- Sonne: `energy`, `angle`, Rotation. Bestimmt Schattenrichtung und -härte (`build.py:103-104`).
- Himmelfarbe und -stärke (`build.py:263`).
- Rasenstreifen `n=20` und Farben (`build.py:45-50`).

`kameras.py` (Aufnahme):

- `POS` (Mastposition).
- `EBENEN` (Höhe, Neigung Mono, Schwenk und Neigung Paar).
- `ABSTAND` (Basis der K-06).
- `MONO_WINKEL`, `PAAR_WINKEL` (Öffnungswinkel, daraus k1).
- `RES`, Kodierung.
- Hier lassen sich auch Ungenauigkeiten der Extrinsischen Parameter simulieren, z. B. leicht verdrehter Schwenk.

Szene und Render:

- `render.engine`, `eevee.taa_render_samples`, `resolution_percentage`, aktive Kamera.
- Alternativ andere Kamerapaare: Die AKASO-Mittelkamera und die 6,80-m-Ebene sind schon vorhanden.

## 7. Offene Punkte und Grenzen

- **Keine Verdeckungsinformation:** `project()` kennt weder Bildrand noch Verdeckung. Für eine Sichtbarkeit je Spieler und Kamera bräuchte es z. B. einen Object-Index- oder Cryptomatte-Pass bzw. Raycasts gegen die Meshes.
- **Ball immer am Boden** (siehe 2.4). Für hohe Bälle muss `choreo.py`/`build.py` um eine z-Komponente erweitert werden.
- Der **Kompositionsschritt des Videos ist nicht gespeichert.** Die Rekonstruktion in Abschnitt 4 ist abgeleitet und durch den Pixelvergleich gestützt, aber nicht 1:1 belegt.
- Weder Schiedsrichter („Sonstige“) noch Zuschauer.
- Hängt an Eevee-Fisheye ab Blender 5.3 (siehe Abschnitt 5).

## Methode

Alle Skripte liefen headless (`blender.exe -b abstoss_433_vs_442raute.blend --python <skript>`) aus einem temporären Ordner außerhalb des Repos. Die .blend wurde nie gespeichert.

- Texte extrahiert: `bpy.data.texts[*].as_string()`. Die Dateien in `blender-scripts/` sind byte-gleich.
- Szene abgefragt: Render-, Eevee- und FFmpeg-Einstellungen, Collections, Custom Properties, Kameradaten, Marker, Sequencer und Compositor.
- GT-Export: Für jedes Frame `scene.frame_set(f)`, dann `matrix_world` der Armatures, Welt-Heads der Knochen `Becken`, `Fuss.L/R` und `Kopf`, Ball-Position sowie `project()` aus dem eingebetteten `kameras.py`. Für jedes 10. Frame zusätzlich die ausgewerteten Körpermeshes (`evaluated_get(depsgraph).to_mesh()`).
- Video: OpenCV (`uv run --with opencv-python-headless`). Overlay der projizierten Punkte, Ausschnitte vergrößert, PSNR gegen neu gerenderte Frames mit 1-px-Versatzsuche.
- MP4-Metadaten (Lavf, x264-SEI) direkt aus der Datei gelesen und mit den DLL-Versionen in `Blender 5.3/blender.shared` verglichen.
- CRF-Zuordnung aus `bpy.types.FFmpegSettings.bl_rna.properties['constant_rate_factor'].enum_items`.
