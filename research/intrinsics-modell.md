# Kameramodell für die intrinsischen Parameter

Recherche zu Issue #6: Welches Kameramodell soll die intrinsischen Parameter beschreiben, damit echte und synthetische (Blender-)Kameras gleich abgebildet werden?

Stand: 2026-12-20, Blender 5.3.1 (lokal installiert), OpenCV 4.x, Gyroflow-Linsen-DB (Stand Nov. 2026).

## Kurzfassung

1. **Intern zählt nur die Abbildung Pixel ↔ Sehstrahl.** Die Software sollte ein Kameramodell als Paar `project(Strahl) → Pixel` / `unproject(Pixel) → Strahl` kapseln. Alles danach (Strahl-Platz-Schnitt, Tracking) ist vom Linsenmodell unabhängig. Pixelkonvention wie in OpenCV: Ursprung oben links, Pixelmitten auf ganzzahligen Koordinaten, Bildmitte bei `((W-1)/2, (H-1)/2)`.
2. **Eingabemodelle für v1:**
   - `opencv_fisheye` (Kannala-Brandt mit 4 Koeffizienten: `fx, fy, cx, cy, k1..k4`). Das ist der Standard für Action-Cams. Gyroflow-Profile und `cv2.fisheye.calibrate` liefern genau dieses Format.
   - `opencv` (Lochkamera mit Brown-Conrady-Verzeichnung: `fx, fy, cx, cy, k1, k2, p1, p2[, k3]`) für rektilineare Kameras.
   - `blender_fisheye_polynomial` (`sensor_width_mm, k0..k4, shift_x, shift_y`). Das bildet Blenders eigenes Modell 1:1 ab, damit synthetische Testszenen **ohne Näherung** beschrieben sind.
   - Equidistant (`r = f·θ`) braucht kein eigenes Modell. Es ist `opencv_fisheye` mit `k1..k4 = 0` und zugleich exakt in Blender darstellbar.
3. **Blenders `FISHEYE_LENS_POLYNOMIAL` ist nicht Kannala-Brandt.** Blender bildet den Sensorradius in mm auf den Winkel ab: `θ = −(k0 + k1·r + … + k4·r⁴)`. Kannala-Brandt/OpenCV geht den umgekehrten Weg (`θ_d(θ)`, ungerade Potenzen). Equidistant lässt sich exakt umrechnen. Allgemeine KB-Profile gehen nur über einen Fit. Bei echten AKASO-EK7000-Profilen ergibt das 0,6–2,5 px Fehler in den Bildecken (RMS 0,1–0,5 px).
4. **Exakte Wiedergabe beliebiger Modelle in Blender** gibt es über eine **Cycles-Custom-Kamera (OSL)**. Gemessen: ≤ 0,04 px Abweichung mit dem EK7000-KB-Profil. Einschränkung: nur Cycles auf CPU oder OptiX, nicht EEVEE.
5. **EEVEE kann seit Blender 5.3 Panoramakameras** rendern, auch `FISHEYE_LENS_POLYNOMIAL`. Gemessen weicht EEVEE ≤ 0,04 px von Cycles bzw. der Formel ab.
6. **Woher Nutzer die Werte bekommen:**
   1. Gyroflow-Linsen-DB (CC0, rund 9.800 Profile, EK7000 enthalten, Jadfezy nicht).
   2. Eigene Kalibrierung per Schachbrett/ChArUco mit OpenCV (Apache-2.0) oder dem Gyroflow-Kalibrator als externem Werkzeug.
   3. Herstellerangabe zum Bildwinkel nur als grober Notbehelf.
7. **Wichtiger Befund für die Testszenen:** Drei unabhängige Gyroflow-Kalibrierungen der EK7000 bei 1080p ergeben **f ≈ 1130–1210 px, also etwa 115–124° diagonal**, nicht 170°. Die aktuellen synthetischen Szenen nehmen 170° diagonal equidistant an, also f ≈ 742 px. Sie simulieren damit eine deutlich weitwinkligere Linse als die echte Kamera.

---

## 1. Die Kandidatenmodelle

### 1.1 OpenCV-Lochkamera mit Verzeichnung (Brown-Conrady)

OpenCV projiziert zuerst perspektivisch, `x' = x/z, y' = y/z`. Danach wendet es eine radiale, tangentiale und optional prismatische Verzeichnung an:

```
x'' = x'·(1+k1r²+k2r⁴+k3r⁶)/(1+k4r²+k5r⁴+k6r⁶) + 2p1x'y' + p2(r²+2x'²) + s1r² + s2r⁴
u = fx·x'' + cx,   v = fy·y'' + cy
```

Die Koeffizienten werden in der Reihenfolge `(k1, k2, p1, p2[, k3[, k4, k5, k6[, s1..s4[, τx, τy]]]])` übergeben.
Quelle: `modules/calib3d/include/opencv2/calib3d.hpp`, Zeilen 239–316, Branch 4.x ([GitHub](https://github.com/opencv/opencv/blob/4.x/modules/calib3d/include/opencv2/calib3d.hpp)).

Einschränkung: Wegen `x/z` ist das Modell nur für θ < 90° definiert. Bei sehr großen Bildwinkeln wird es numerisch ungünstig. Für Action-Cams mit 120–170° ist es ungeeignet.

### 1.2 OpenCV-Fisheye = Kannala-Brandt (KB4)

Aus der OpenCV-Dokumentation (`@defgroup calib3d_fisheye`, dieselbe Datei):

```
θ   = atan2(√(x²+y²), z)            // "preserves the ray direction at and beyond 90 degrees"
θ_d = θ·(1 + k1θ² + k2θ⁴ + k3θ⁶ + k4θ⁸)
x'  = (θ_d/ρ)·x,  y' = (θ_d/ρ)·y
u   = fx·(x' + α·y') + cx,   v = fy·y' + cy
```

`α` ist die Scherung. Sie wird bei `fisheye::CALIB_FIX_SKEW` festgehalten und ist in der Praxis 0.

Das zugrunde liegende Paper ist Kannala & Brandt, *A Generic Camera Model and Calibration Method for Conventional, Wide-Angle, and Fish-Eye Lenses*, IEEE TPAMI 28(8), 2006 ([PDF der Autoren](https://users.aalto.fi/~kannalj1/publications/tpami2006.pdf)):

- Gl. (6): `r(θ) = k1θ + k2θ³ + k3θ⁵ + k4θ⁷ + k5θ⁹ + …`. Es gibt nur ungerade Potenzen, „without any loss of generality“.
- „first five terms, up to the ninth power of θ, give enough degrees of freedom for good approximation of different projection curves“.
- Tabelle I: Das 5-Term-Modell P9 bildet die Projektionen stereografisch, equidistant, equisolid und orthografisch mit 0,0 px Fehler ab, die perspektivische mit 0,1 px. Das Modell deckt also Fisheye **und** konventionelle Objektive ab.
- Optional gibt es noch einen asymmetrischen Teil (Modell p23, 23 Parameter). OpenCV implementiert ihn nicht.

OpenCVs KB4 ist P9 mit dem ersten Koeffizienten fest auf 1 (in `f` aufgegangen) und vier weiteren Termen bis θ⁹.

### 1.3 Weitere Modelle

- **Lensfun:** `poly3`, `poly5`, `ptlens`, `acm`. Die Verzeichnung bezieht sich jeweils auf einen Projektionstyp, z. B. rectilinear, fisheye oder equisolid, in normierten Koordinaten (`include/lensfun/lensfun.h.in`, [GitHub](https://github.com/lensfun/lensfun)). Die Bibliothek steht unter LGPL-3.0, die Datenbank unter CC BY-SA 3.0. Die Datei `data/db/actioncams.xml` enthält nur DJI, GoPro, GitUp und Hasselblad, **kein AKASO und kein Jadfezy**. Lensfun ist auf Wechselobjektive ausgelegt und wegen der Share-alike-Lizenz der Daten für dieses Projekt zweitrangig.
- **Gyroflow:** Neben `opencv_fisheye` (Default) kennt Gyroflow `opencv_standard`, `poly3`, `poly5`, `ptlens`, `insta360`, `sony`, `gopro_superview`/`hyperview` und `generic_polynomial` (`src/core/stabilization/distortion_models/`, [GitHub](https://github.com/gyroflow/gyroflow)). Profile ohne `distortion_model` gelten als `opencv_fisheye`: `impl Default for DistortionModels { … Self::OpenCVFisheye … }` in `mod.rs`.

## 2. Blender: so rechnet `FISHEYE_LENS_POLYNOMIAL` wirklich

### 2.1 Formel aus dem Quellcode

Blender 5.3 liefert den Cycles-Kernel als Quelltext mit, in `C:\Program Files\Blender Foundation\Blender 5.3\5.3\scripts\addons_core\cycles\source\kernel\camera\projection.h`, Funktion `fisheye_lens_polynomial_to_direction`:

```c
u = (u - 0.5f) * width;          // width/height = Sensorgröße in mm
v = (v - 0.5f) * height;
const float r = sqrtf(u * u + v * v);
const float theta = -(coeff0 + dot(coeffs, make_float4(r, r2, r2*r, r2*r2)));
if (fabsf(theta) > 0.5f * fov) return zero_float3();   // fisheye_fov schneidet ab
```

Die Rückrichtung `direction_to_fisheye_lens_polynomial`, die u. a. für den Vector-Pass gebraucht wird, löst nach `r` per Newton-Verfahren mit 20 Iterationen.

Was daraus folgt:

- **Richtung der Abbildung:** `θ = f(r)`, also vom Sensorradius in **mm** zum Winkel in **rad**. Das ist die Umkehrung von KB, wo `r = f(θ)` gilt.
- **Vorzeichen:** Das Handbuch schreibt `θ = k0 + k1r + …` (`render/cycles/object_settings/cameras.rst`). Der Code negiert aber. Deshalb ist der Default `k1 = −0.01999` negativ, und für equidistant gilt `k1 = −θ_max/r_max`. Der Projektansatz `k1 = −θ_max/r_max` ist also richtig.
- **Sensorgröße:** In `intern/cycles/blender/camera.cpp` ([projects.blender.org](https://projects.blender.org/blender/blender/src/branch/main/intern/cycles/blender/camera.cpp)) gilt bei `sensor_fit = AUTO` und W ≥ H: `sensorwidth = sensor_width`, `sensorheight = sensor_width · H/W` (mit Pixel-Aspekt). Bei 36 mm und 1920×1080 ergibt das 36 × 20,25 mm, also **s = W/36 = 53,33 px/mm**.
- **Isotrop, keine Tangentialterme:** Es gibt nur ein `f`, also `fx = fy`, und kein `p1/p2`.
- **`fisheye_fov`** ist nur eine Abschneidegrenze. Sie muss ≥ 2·θ in der Bildecke sein, sonst bleiben die Ecken schwarz.
- **Hauptpunkt** lässt sich über `shift_x/shift_y` verschieben, siehe unten.

### 2.2 Empirisch geprüfte Pixelabbildung

Für den Test wurden in Blender 5.3.1 kleine leuchtende Kugeln in bekannten Richtungen (θ = 0…70°, vier Azimute) mit 1920×1080 gerendert. Die Bildschwerpunkte wurden dann mit der Formel verglichen. Ergebnis für `sensor_fit=AUTO`, Pixel-Aspekt 1 und OpenCV-Pixelkonvention:

```
r_mm = θ⁻¹(θ)  mit  θ(r_mm) = −(k0 + k1·r_mm + k2·r_mm² + k3·r_mm³ + k4·r_mm⁴)
u = cx + (W/sensor_width)·r_mm·cos φ
v = cy − (W/sensor_width)·r_mm·sin φ          (φ: Azimut, +x rechts, +y oben im Kamerasystem)
cx = (W−1)/2 − shift_x·W
cy = (H−1)/2 + shift_y·H
```

| Test | max. Abweichung |
|---|---|
| Cycles, equidistant `k1=−0.0718335` (170° diag.) | 0,064 px |
| Cycles, `k1..k4 = −0.06, 3e‑4, −2e‑5, 1e‑7` | 0,058 px |
| Cycles, `shift_x=0.05` bzw. `shift_y=0.03/0.02/0.1` | 0,078 px |
| **EEVEE**, equidistant wie oben | 0,040 px |

Die Bildmitte liegt bei (959,5; 539,5) und entspricht damit genau OpenCVs `(W−1)/2` (`getDefaultNewCameraMatrix(…, centerPrincipalPoint=true)`, `calib3d.hpp` Z. 4011). Bei Panoramakameras wirkt der Shift **je Achse relativ zur eigenen Bildgröße**: Der Viewplane ist [0,1]² und wird um `shift` verschoben, siehe `camera.cpp`. Bei Perspektivkameras bezieht sich der Shift dagegen auf die größere Bildseite.

### 2.3 Umrechnung OpenCV/KB → Blender

**Equidistant (KB mit k1..k4 = 0, fx = fy = f):** Die Umrechnung ist exakt.

```
k0 = 0,  k1 = −W / (sensor_width · f_px),  k2 = k3 = k4 = 0
shift_x = ((W−1)/2 − cx) / W,   shift_y = (cy − (H−1)/2) / H
fisheye_fov ≥ 2 · θ_Ecke  (z. B. π)
```

Beispiele bei 1920×1080 und 36 mm:

- 170° diagonal ergibt f = 1101,4/1,4835 = 742,5 px und k1 = −0,071834.
- 140° diagonal ergibt f = 901,6 px und k1 = −0,059157.

**Allgemeines KB4:** Diese Umrechnung geht **nicht exakt**. Man fittet die Umkehrfunktion θ(r) als Polynom 4. Grades mit k0 = 0, nach kleinsten Quadraten und mit `dr/dθ` gewichtet, damit der Pixelfehler minimal wird. Ergebnis für die Gyroflow-Profile der EK7000 bei 1080p:

| Profil | max. Fehler (Ecke) | RMS über r |
|---|---|---|
| `AKASO_EK7000__170 FOV_1080p…` | 1,95 px | 0,45 px |
| `AKASO_EK7000___1080p… - Jeromy Nichols` | 0,61 px | 0,11 px |
| `AKASO_EK7000___1080p…` | 2,47 px | 0,50 px |

Weitere Fehlerquellen: Blender kennt kein `fx ≠ fy`, keine Scherung und keine Tangentialverzeichnung. Bei den EK7000-Profilen ist `fx/fy − 1` < 0,1 %, das ist vernachlässigbar.

**Blender-Polynom → Software:** Exakt, wenn die Software das Modell `blender_fisheye_polynomial` direkt implementiert. Die Eingabedaten dafür sind `sensor_width`, `k0..k4`, `shift`, `W`, `H` und die Formel aus 2.2. Eine Umrechnung in KB4 wäre wieder nur ein Fit.

### 2.4 Exakter Weg für beliebige Modelle: Cycles-Custom-Kamera (OSL)

Seit Blender 5.x gibt es den Kameratyp `CUSTOM`. Ein OSL-Shader bekommt die Rasterposition (0..1) und liefert den Strahl zurück (Handbuch `render/cycles/osl/camera.rst`). Für KB muss der Shader die Projektion umkehren, θ_d → θ, per Newton-Verfahren. Mit dem folgenden Shader und dem EK7000-Profil lag die gemessene Abweichung zur OpenCV-Formel bei ≤ 0,042 px:

```c
shader kb_camera(
    float fx = 1209.479, float fy = 1209.731, float cx = 959.256, float cy = 612.492,
    float k1 = -0.152830, float k2 = 0.023752, float k3 = -0.013313, float k4 = 0.004225,
    output point position = 0.0, output vector direction = 0.0, output color throughput = 1.0)
{
    vector res; getattribute("cam:image_resolution", res);
    point rp = camera_shader_raster_position();
    float pu = rp[0] * res[0] - 0.5;            // OpenCV-Pixelkoordinate
    float pv = (1.0 - rp[1]) * res[1] - 0.5;    // Blender-Raster: y nach oben
    float xd = (pu - cx) / fx, yd = (pv - cy) / fy;
    float td = hypot(xd, yd), th = td;
    for (int i = 0; i < 20; i++) {
        float t2 = th*th;
        float f  = th*(1 + t2*(k1 + t2*(k2 + t2*(k3 + t2*k4)))) - td;
        float df = 1 + t2*(3*k1 + t2*(5*k2 + t2*(7*k3 + t2*9*k4)));
        th -= f/df;
    }
    float s = (td > 1e-9) ? sin(th)/td : 1.0;
    direction = normalize(vector(xd*s, -yd*s, cos(th)));  // Custom-Kamera: +x rechts, +y oben, +z Blickrichtung
}
```

Einschränkungen laut Handbuch:

- „Custom cameras are not supported with GPU rendering unless using the OptiX backend.“
- Der Vector-Pass und Window-Texturkoordinaten funktionieren nicht, weil sie die inverse Abbildung brauchen.
- EEVEE unterstützt keine Custom-Kameras. Die 5.3-Release-Notes zählen nur die eingebauten Panoramatypen auf.

Nach demselben Muster lässt sich auch Brown-Conrady exakt rendern. Dafür muss der Shader die Verzeichnung iterativ umkehren.

### 2.5 EEVEE

Release-Notes Blender 5.3 ([EEVEE & Viewport](https://developer.blender.org/docs/release_notes/5.3/eevee/)): „EEVEE can now render panoramic cameras: Equirectangular, Equiangular Cubemap Face, Fisheye Equidistant, Fisheye Equisolid, Fisheye Lens Polynomial, Central Cylindrical, and Mirror Ball. The following are not supported yet: Depth of field. Raytracing. Volumetrics temporal reprojection in viewport.“

Gemessen stimmt EEVEE bei `FISHEYE_LENS_POLYNOMIAL` auf 0,04 px mit Cycles bzw. der Formel überein, siehe 2.2. Vor 5.3 hat EEVEE Panoramakameras nicht unterstützt.

### 2.6 Rektilineare Kameras in Blender

Mit `type = PERSP` bildet Blender eine ideale Lochkamera ab: `f_px = lens_mm · W / sensor_width` bei horizontalem Fit. Diese Standardbeziehung wurde hier nicht nachgemessen. Brown-Conrady-Verzeichnung gibt es beim Rendern nicht nativ. Sie lässt sich exakt über eine OSL-Custom-Kamera erzeugen (2.4) oder näherungsweise mit dem Compositor-Knoten „Movie Distortion“ nachträglich auftragen.

## 3. Woher Nutzer die Werte bekommen

### 3.1 Gyroflow-Linsenprofil-Datenbank (erste Wahl)

Das Repo [`gyroflow/lens_profiles`](https://github.com/gyroflow/lens_profiles) steht unter der Lizenz **CC0-1.0** (laut GitHub-API und LICENSE-Datei) und enthält **9.821 JSON-Profile**. Es lässt sich also ohne Einschränkung mitliefern oder abfragen. Gyroflow selbst ist GPL-3.0 und darf deshalb nicht eingebunden werden. Als externes Werkzeug ist es unproblematisch.

Format, am Beispiel von `AKASO/AKASO_EK7000__170 FOV_1080p_16by9_1920x1080-60.00fps.json`:

```json
"calib_dimension": {"w": 1920, "h": 1080},
"fisheye_params": {
  "RMS_error": 0.459,
  "camera_matrix": [[1209.48, 0, 959.26], [0, 1209.73, 612.49], [0, 0, 1]],
  "distortion_coeffs": [-0.15283, 0.023752, -0.013313, 0.0042251]
},
"distortion_model": null,
"input_horizontal_stretch": 1.0, "num_images": 15, "official": false
```

`distortion_model: null` bedeutet `opencv_fisheye` (KB4). Das Profil lässt sich daher 1:1 als `opencv_fisheye`-Eingabe übernehmen. Weicht die Videoauflösung bei gleichem Seitenverhältnis und gleichem Sensormodus ab, skaliert man K linear.

**AKASO-Profile:** EK7000 (drei 1080p-Profile), EK7000 Pro (4K und 1080p), Brave 4/6/7/8, V50-Serie, Keychain und weitere, insgesamt 35 AKASO-Dateien. **Jadfezy oder K-06: keine Treffer.** Lensfun hat ebenfalls keines von beiden.

Aus den KB-Koeffizienten berechneter Bildwinkel der EK7000-Profile (θ aus θ_d invertiert, Hauptpunkt in der Mitte angenommen):

| Profil | f [px] | cx, cy | H / V / D [°] |
|---|---|---|---|
| EK7000 „170° FOV“ 1080p | 1209,5 | 959, 612 | 102 / 53 / 124 |
| EK7000 1080p (Jeromy Nichols) | 1151,1 | 950, 570 | 99 / 54 / 115 |
| EK7000 1080p | 1133,1 | 905, 433 | 100 / 55 / 115 |
| EK7000 Pro „170“ 4K | 2154,5 | 1921, 1065 | 105 / 58 / 121 |

Einordnung:

- Die Angabe „170°“ des Herstellers passt **nicht** zum diagonalen Bildwinkel im Video. Gemessen sind es etwa 115–124° diagonal und etwa 100° horizontal.
- Die Hauptpunkte der Amateurkalibrierungen streuen stark (cy zwischen 433 und 612). Das spricht für schwach bestimmte Kalibrierungen mit 8–15 Bildern. Profile sind ein Startwert, keine Garantie.
- Elektronische Bildstabilisierung (EIS) verändert die effektiven Intrinsics. Für statische Kameras muss sie aus sein. Viele Profilnamen tragen deshalb „Stabilization Off“.

### 3.2 Eigene Kalibrierung (empfohlen für Kameras ohne Profil, z. B. Jadfezy K-06)

- **OpenCV**, `cv2.fisheye.calibrate` oder `cv2.calibrateCamera`: Lizenz Apache-2.0. Man filmt ein Schachbrett oder ChArUco-Board in 15–30 Posen, die das ganze Bild bis in die Ecken abdecken. Ausgabe ist direkt K plus `k1..k4` bzw. `k1,k2,p1,p2,k3`, also genau die Eingabeformate aus der Kurzfassung. Die Software kann dafür ein kleines Kalibrier-Hilfsskript mitliefern.
- **Gyroflow-Kalibrator** (GUI, GPL, nur als separates Werkzeug): erzeugt dasselbe JSON-Format wie die DB und kann das Ergebnis in die DB hochladen.

### 3.3 Herstellerangaben (nur Notbehelf)

Aus dem Bildwinkel lässt sich unter Annahme von equidistant, diagonal und Hauptpunkt in der Bildmitte `f = r_diag/(FOV/2)` schätzen. Bei der EK7000 liegt diese Schätzung um den Faktor 1,5–1,6 daneben (742 statt etwa 1150 px). Die Werte sollten deshalb höchstens als Startwert für eine automatische Verfeinerung dienen, z. B. über Platzlinien. Das wäre ein eigenes Ticket.

## 4. Empfehlung

1. **Schnittstelle:** In der Spezifikation `CameraModel.project / unproject` festlegen, mit OpenCV-Pixelkonvention und Kamerasystem x rechts, y unten, z voraus. Das Modell wird per `model`-Feld plus Parametern beschrieben, mit Bildgröße (`W`, `H`) als Pflichtangabe.
2. **v1 unterstützt** `opencv_fisheye` (KB4), `opencv` (Brown-Conrady, 5 Koeffizienten) und `blender_fisheye_polynomial`. Ein Gyroflow-JSON-Importer ist fast kostenlos zu haben, weil `fisheye_params` direkt `opencv_fisheye` ist. Weitere Gyroflow- und Lensfun-Modelle (`poly3`, `ptlens`, GoPro SuperView usw.) und das rationale OpenCV-Modell können später über dieselbe Schnittstelle dazukommen.
3. **Synthetische Szenen:** Zu jeder Szene die Intrinsics als Ground Truth im Format der Software ablegen. Für den Renderweg gibt es drei Optionen:
   - **a) Native** `FISHEYE_LENS_POLYNOMIAL`: Funktioniert in Cycles und EEVEE. Die Ground Truth wird dann als `blender_fisheye_polynomial` oder, bei reinem equidistant, als `opencv_fisheye` mit k = 0 angegeben. Beides ist exakt.
   - **b) OSL-Custom-Kamera mit echtem KB-Profil:** Funktioniert nur in Cycles mit CPU oder OptiX. Damit wird der `opencv_fisheye`-Pfad exakt mit realistischer Verzeichnung getestet.
   - **c) Fit KB → Blender-Polynom:** Nur sinnvoll, wenn Toleranzen im Bereich von etwa 2 px akzeptabel sind.
4. **Testszenen korrigieren:** Die Annahme „170° diagonal equidistant“ für die EK7000 entspricht nicht der realen 1080p-Optik. Besser ist es, eines der Gyroflow-EK7000-Profile zu verwenden (über Weg b) oder näherungsweise equidistant mit f ≈ 1150 px. Für die Jadfezy K-06 (140°) gibt es keine Daten. Sie sollte selbst kalibriert werden. Bis dahin bleibt die 140°-Annahme (f ≈ 902 px) ein Platzhalter.

## Quellen

- OpenCV `calib3d.hpp` (Branch 4.x), Fisheye- und Pinhole-Modell, `getDefaultNewCameraMatrix`: https://github.com/opencv/opencv/blob/4.x/modules/calib3d/include/opencv2/calib3d.hpp. docs.opencv.org war für automatisierten Abruf gesperrt, der Doku-Text stammt aus diesen Quell-Kommentaren.
- Kannala, Brandt (2006), TPAMI 28(8): https://users.aalto.fi/~kannalj1/publications/tpami2006.pdf
- Blender 5.3.1, Cycles-Kernel `kernel/camera/projection.h` (lokal mitgeliefert), `intern/cycles/blender/camera.cpp`: https://projects.blender.org/blender/blender/src/branch/main/intern/cycles/blender/camera.cpp
- Blender-Handbuch: `render/cycles/object_settings/cameras.rst` (Fisheye Lens Polynomial), `render/cycles/osl/camera.rst` (Custom Camera)
- Blender 5.3 Release Notes, EEVEE: https://developer.blender.org/docs/release_notes/5.3/eevee/
- Gyroflow-Linsen-DB (CC0): https://github.com/gyroflow/lens_profiles; Gyroflow-Verzeichnungsmodelle (GPL-3.0): https://github.com/gyroflow/gyroflow/tree/master/src/core/stabilization/distortion_models
- Lensfun (LGPL-3.0, DB CC BY-SA 3.0): https://github.com/lensfun/lensfun (`include/lensfun/lensfun.h.in`, `data/db/actioncams.xml`)
- Eigene Messungen: Render-Tests mit Blender 5.3.1 im Hintergrundmodus (Cycles CPU, EEVEE), Schwerpunkt-Vergleich leuchtender Kugeln mit der Formel. KB→Polynom-Fit mit numpy über die Gyroflow-Profile.
