# Wo bringen multimodale LLMs (Claude API) in der Pipeline einen echten Nutzen?

Research-Ticket: [#4](https://github.com/lukascavi/veo/issues/4), Teil der Karte [#1](https://github.com/lukascavi/veo/issues/1).
Stand: 2026-12-20. Alle Fakten zu Modellen, Preisen und Limits stammen aus der offiziellen Claude-Plattform-Doku (Quellen am Ende, Kürzel in eckigen Klammern). Eigene Rechnungen und Einschätzungen sind als solche markiert.

## Kurzantwort

- **Pro Frame: nein.** Claude verarbeitet keine Videos, nur Einzelbilder [Vision], und liefert Koordinaten nur „approximativ“ [Vision, Limitations]. Ein 90-Minuten-Spiel hat 162.000 Frames pro Kamera. Das kostet pro Kamera und Spiel etwa 130 $ (Haiku 5.5) bis 5.300 $ (Opus 5.5), dauert wegen der Rate Limits Stunden und liefert trotzdem keine brauchbare Positionsgenauigkeit (eigene Rechnung, siehe unten).
- **Pixelgenaue Lokalisierung (Linien-Keypoints, Spielerfußpunkte, Ball): nein.** Bei 4,80 m Masthöhe entspricht 1 px Fehler in 60 m Entfernung schon etwa 1,2 m auf dem Platz (eigene Abschätzung). LLM-Koordinaten mit einigen Pixeln Fehler sind dafür ungeeignet.
- **Einmal pro Aufnahme oder pro Tracklet-Sammlung: ja, mit klarem Nutzen und Kosten im Cent- bis Dollarbereich.** Das betrifft vor allem die *semantische Benennung* von Clustern: welches Cluster Team A oder B ist, wer Torwart ist und wer zu „Sonstige“ gehört (Schiri, Linienrichter). Dazu kommen die Grobbeschreibung der sichtbaren Platzregion als Startwert für den Kalibrierlöser und ein visuelles Urteil über Overlay-Bilder als Qualitätsprüfung.
- **Stichproben (1 Bild/10 s bis 1 Bild/s) für die Qualitätssicherung: möglich, aber nur als optionales Werkzeug für die Entwicklung und Diagnose, nicht als Pflichtstufe.** Kosten pro Kamera und Spiel: 0,22 $ (Haiku, Batch, 1/10 s) bis 177 $ (Opus, 1/s, ohne Batch).
- **Architektur:** Das LLM wird ein *optionaler Berater hinter einer Schnittstelle (Seam)*. Die Pipeline muss ohne ihn laufen. Ergebnisse werden pro Aufnahme als JSON gespeichert, damit Wiederholungsläufe deterministisch bleiben. Tests nutzen aufgezeichnete Antworten (Fakes). Offline-Betrieb erlaubt die Batch API (−50 %).

## Was die Plattform heute bietet (Fakten aus der Doku)

### Modelle und Preise (Claude API, USD pro Million Token) [Pricing]

| Modell | Model-ID | Input | Output | Batch Input / Output | Cache-Read |
|---|---|---|---|---|---|
| Claude Opus 5.5 (Standard-Empfehlung) | `claude-opus-5-5` | 4,00 | 20,00 | 2,00 / 10,00 | 0,20 |
| Claude Sonnet 5.5 | `claude-sonnet-5-5` | 2,00 | 10,00 | 1,00 / 5,00 | 0,10 |
| Claude Haiku 5.5 (Prompts ≤ 100k Token) | `claude-haiku-5-5` | 0,10 | 0,50 | 0,05 / 0,25 | 0,01 |
| Claude Fable 5.2 (stärkstes Modell) | `claude-fable-5-2` | 8,00 | 40,00 | 4,00 / 20,00 | 0,20 |

Alle Modelle nehmen Text und Bilder entgegen und geben Text aus [Haiku 5.5, Capabilities]. Bei Opus 5.5 ist Thinking immer an, und das Standard-Effort ist `medium`. Thinking-Token werden als Output abgerechnet (claude-api-Skill, Abschnitt Thinking & Effort).

### Bilder: Auflösung, Token-Kosten, Koordinaten [Vision], [Coordinates]

- **Eingabe:** JPEG, PNG, GIF, WebP. Animationen werden nicht unterstützt, nur der erste Frame zählt. **Es gibt keine Videoeingabe**, Frames müssen also als Einzelbilder geschickt werden.
- **Token pro Bild:** `⌈B/28⌉ × ⌈H/28⌉` (ein Token pro 28×28-Patch).
- **Hochauflösende Stufe** (Claude 4.7 und neuer, also auch Opus/Sonnet/Haiku 5.5): Die lange Kante ist auf 2.576 px begrenzt, die Bildgröße auf 4.784 visuelle Token. Größere Bilder werden serverseitig verkleinert, außer man setzt `"transformations": {"oversized_image": "error"}`.
- **Limits:** bis 600 Bilder pro Request, max. 8000×8000 px, 10 MB pro Bild (base64), 128 MB pro Request. Ab mehr als 20 Bildern pro Request gilt eine strengere Grenze pro Bild (sicher: ≤ 3000 px pro Seite).
- **Koordinaten:** Claude gibt absolute Pixelkoordinaten im *verarbeiteten* (ggf. verkleinerten) Bild zurück. Normierte Koordinaten (0–1000) funktionieren schlecht. Die Doku nennt die räumlichen Ausgaben ausdrücklich „approximate“ und empfiehlt Stichproben-Kontrollen. Kleine Elemente verlieren durch Verkleinerung an Präzision; als Abhilfe nennt sie Zuschneiden. Bilder unter 200 px sowie gedrehte oder unscharfe Bilder erhöhen das Halluzinationsrisiko. Zählen ist ebenfalls nur „approximate“, vor allem bei vielen kleinen Objekten.

Berechnet mit der Referenz-Resize-Funktion aus [Coordinates] für die hochauflösende Stufe:

| Bild | verarbeitet als | Token |
|---|---|---|
| 1280×720 (eine Hälfte von `abstoss_k06_beide_4m80.mp4`) | unverändert | 1.196 |
| 2560×720 (Testvideo, beide Hälften nebeneinander) | unverändert | 2.392 |
| 1920×1080 (Full HD) | unverändert | 2.691 |
| 3840×2160 (4K) | 2576×1449 | 4.784 |
| 2880×2880 (quadratisches Fisheye) | 1932×1932 | 4.761 |
| Kontaktbogen 8×6 Spieler-Crops à 168 px (1344×1008) | unverändert | 1.728 |

### Batch API und Rate Limits [Batch], [RateLimits]

- **Batch:** −50 % auf Input und Output. Bis 100.000 Requests oder 256 MB pro Batch. Die meisten Batches sind in unter einer Stunde fertig, spätestens nach 24 h laufen sie ab. Ergebnisse bleiben 29 Tage abrufbar, Bilder funktionieren im Batch. Batch-Daten werden bis zu 29 Tage gespeichert und sind nicht ZDR-fähig.
- **Warteschlangen-Limit Batch:** 200.000 (Start), 300.000 (Build) bzw. 500.000 (Scale) Requests gleichzeitig in der Queue, für alle Modelle gemeinsam.
- **Messages API, Start-Tier:** Opus/Sonnet/Haiku 5.5 je 4.000 RPM, 2 Mio. Input-Token/min, 400.000 Output-Token/min. Gecachte Input-Token zählen nicht.
- **Monatliches Ausgabenlimit:** 500 $ (Start), 1.000 $ (Build), 200.000 $ (Scale).

## Kosten für realistische Einsatzmuster (eigene Rechnung)

Annahmen: Full-HD-Frame (2.691 Bild-Token) + 500 Token Prompt + **1.000 Output-Token** pro Aufruf (inkl. Thinking bei niedrigem Effort; der echte Wert muss über `usage` gemessen werden). 90 Minuten bei 30 fps = 162.000 Frames **pro Kamera**. Preise wie oben.

| Muster (pro Kamera, 90 min) | Aufrufe | Opus 5.5 | Sonnet 5.5 | Haiku 5.5 |
|---|---|---|---|---|
| jeder Frame | 162.000 | 5.308 $ (Batch 2.654 $) | 2.654 $ (1.327 $) | 133 $ (66 $) |
| 1 Bild/s | 5.400 | 177 $ (88 $) | 88 $ (44 $) | 4,42 $ (2,21 $) |
| 1 Bild/10 s | 540 | 17,69 $ (8,85 $) | 8,85 $ (4,42 $) | 0,44 $ (0,22 $) |
| einmal pro Aufnahme (~10 Bilder) | 10 | 0,33 $ (0,16 $) | 0,16 $ | ~0,01 $ |

Für die 6 Kameras der Testszene sind die Werte mit 6 zu multiplizieren. Jeder Frame auf Opus 5.5 kostet dann rund 32.000 $ pro Spiel und liegt damit weit über dem Start- und dem Build-Monatslimit.

**Durchsatz bei jedem Frame (Start-Tier, Haiku 5.5):** 162.000 × 3.191 Input-Token ≈ 517 Mio. Token. Bei 2 Mio. ITPM sind das etwa 4,3 h pro Kamera, und das Output-Limit (400k OTPM) ergibt sogar etwa 6,8 h. Über die Batch API passen 162.000 Requests nicht in einen Batch (max. 100.000). Bei 6 Kameras (972.000 Requests) überschreitet die Menge auch die Queue-Limits aller Standard-Tiers.

**Fazit der Kostenrechnung:** Bei Mustern „einmal pro Aufnahme“ oder „pro Tracklet-Sammlung“ spielen die Kosten keine Rolle, und das Modell kann man nach Qualität wählen (Opus 5.5 als Standard). Bei 1 Bild/s ist Opus spürbar teuer (~90–180 $ pro Kamera und Spiel), Haiku 5.5 dagegen billig. Ob Haiku dabei qualitativ reicht, muss gemessen werden. Pro Frame lohnt sich keines der Modelle.

## Bewertung je Teilaufgabe

### 1. Detektion und Tracking von Spielern pro Frame: **nein**

Kosten, Rate Limits und fehlende Videoeingabe (siehe oben) schließen das aus. Hinzu kommen die nur approximativen Koordinaten: Für die Platzposition zählt der Fußpunkt auf wenige Pixel genau. Dafür sind spezialisierte Detektoren und Tracker vorgesehen (Ticket #2).

### 2. Ballerkennung: **nein**

Der Ball ist wenige Pixel groß und oft bewegungsunscharf. Die Doku warnt ausdrücklich vor sehr kleinen Objekten und Elementen, die durch die Verkleinerung an Präzision verlieren [Coordinates]. Dazu kommt, dass der Ball pro Frame gebraucht wird.

### 3. Kalibrierung (Extrinsics aus Spielfeldlinien): **nur als Hilfe, nicht als Messung**

- **Ungeeignet für die eigentliche Messung**, also Linien-Keypoints in Pixeln. Eigene Abschätzung für eine equidistante Fisheye-Kamera mit 180° auf 1920 px (≈ 0,094°/px) in 4,80 m Höhe: Am Boden entspricht 1 px Winkelfehler etwa 0,04 m in 10 m Entfernung, 0,14 m in 20 m, 0,55 m in 40 m, **1,2 m in 60 m** und 2,2 m in 80 m. Ein LLM-Keypoint mit wenigen Pixeln Fehler bringt also am fernen Ende Meterfehler. Die Messung gehört in den geometrischen Löser (Ticket #3).
- **Sinnvoll als Startwert:** ein Aufruf pro Kamera und Aufnahme mit der Frage, welche Platzelemente sichtbar sind (z. B. „linker Strafraum vollständig, Mittellinie teilweise, Mittelkreis nicht sichtbar“), als strukturierte Ausgabe. Das kann die Hypothesensuche des Lösers einschränken. Die Spiegelsymmetrie des Platzes kann das LLM allerdings *nicht* auflösen, denn sie ist aus Linien allein prinzipiell mehrdeutig. Bei mehreren Kameras muss sie geometrisch über gemeinsame Spieler bzw. Überlappung konsistent gemacht werden.
- **Sinnvoll als Plausibilitäts-Urteil:** Man rendert die projizierten Soll-Linien des Platzmodells über einen Frame und fragt, ob sie auf den gemalten Linien liegen und wo sie abweichen. Das ist eine Ja/Nein-Prüfung, bei der keine Koordinaten zurückkommen, und passt damit zu den Stärken des Modells. Wiederholt (z. B. alle 5 Minuten) kann sie auch einen Hinweis auf Kameraverschiebung geben. Primär sollte die Verschiebung aber geometrisch erkannt werden (Linien-Residuen).
- Kosten: Cent-Bereich pro Aufnahme.

### 4. Team-Clustering: **ja, als Benenner nach dem Clustering, nicht als Clusterer**

- Das Clustering selbst (Farbhistogramme oder Embeddings pro Tracklet, k-Means o. ä.) muss lokal laufen, da es jede Detektion betrifft.
- **Den Nutzen bringt das LLM bei der semantischen Zuordnung:** Man schickt einen Kontaktbogen mit Crops je Cluster bzw. Tracklet (z. B. 48 Crops à ≥ 168 px in einem 1344×1008-Bild, ca. 1.700 Token). Das LLM liefert dann: „Cluster 1 = Team in Rot, Cluster 2 = Team in Weiß, Cluster 3 = Schiedsrichter (Schwarz), Tracklet 17 = Torwart (Gelb)“. Genau hier ist reines Clustering schwach: Es erkennt Torhüter in Sonderfarben, Schiri in Schwarz und Teams mit ähnlichen Farben, sieht aber nicht, welches Cluster „Sonstige“ ist.
- Die Crops müssen über 200 px groß sein (Doku-Hinweis zu kleinen Bildern). Sie sollten aus Frames stammen, in denen der Spieler groß und nah zur Kamera ist.
- Kosten: bei ~1.000 Tracklets pro Spiel und 48 Crops pro Bild ~21 Bilder ≈ 36k Bild-Token, mit Opus 5.5 also unter 1 $ pro Spiel (eigene Rechnung).
- Die Zuordnung von Torhütern zu ihrem Team geht oft auch geometrisch (vor welchem Tor er steht). Das LLM ist hier Absicherung, keine Pflicht.

### 5. Klasse „Sonstige“ (Schiri, Linienrichter, Betreuer): **ja, gleicher Mechanismus wie 4**

Derselbe Kontaktbogen-Aufruf liefert die Klasse „Sonstige“ mit. Personen außerhalb des Spielfelds filtert die Geometrie, also das Platzpolygon in Platzkoordinaten, und nicht das LLM. Die Doku sagt, dass Claude Personen nicht identifiziert. Das ist hier auch nicht nötig, gefragt sind nur Rolle und Kleidung.

### 6. Plausibilitätsprüfung und Qualitätssicherung der Rekonstruktion: **optional, für Entwicklung und Diagnose**

- **Geeignet:** Man legt dem LLM das Ausgabevideo-Bild (links Kamera, rechts Draufsicht) für *verdächtige* Zeitpunkte vor, die die Pipeline selbst markiert (ID-Wechsel-Kandidaten, Sprünge, fehlende Spieler). Gefragt wird, ob Draufsicht und Kamerabild zueinander passen, mit strukturierter Begründung. Das eignet sich als Triage-Hilfe für Menschen und als Diagnose bei realen Aufnahmen ohne Ground Truth.
- **Ungeeignet:** als Metrik. Zählen und Positionen sind laut Doku approximativ. Die Metriken (Positionsfehler, Recall, ID-Wechsel) werden gegen die Ground Truth gerechnet (Ticket #8).
- Kosten: 100–500 Prüfbilder pro Spiel × 2.700–4.800 Bild-Token, plus Prompt und 1.000 Output-Token, kosten mit Opus 5.5 etwa 3–21 $ (Standard) pro Spiel. Mit Batch halbiert sich das.

### 7. Entwicklungswerkzeuge (außerhalb der Laufzeit-Pipeline): **ja**

Szenen-Variationen für Blender skripten, Metrikberichte auswerten, Code schreiben: Das ist Arbeit mit Claude Code und keine API-Stufe der Pipeline, und dort liegt viel Nutzen. Wichtig für die Spec: Die synthetischen Szenen mit Ground Truth (Ticket #5, #9) eignen sich als **Eval-Set**, um die LLM-Stufen aus 3–5 messbar zu machen, z. B. die Team-Benennung gegen die Ground-Truth-Teams. Vor einer Festlegung auf ein Modell (Opus vs. Haiku) muss so gemessen werden.

## Empfehlungen für die v1-Spezifikation

1. **Keine LLM-Stufe im Pro-Frame-Pfad.** Detektion, Tracking, Ball, Kalibrierungs-Messung und Fusion laufen klassisch und lokal.
2. **Ein optionales Modul `Berater` (Arbeitstitel) hinter einer Schnittstelle** mit genau diesen Aufgaben:
   a. Cluster und Tracklets benennen (Team A, Team B, Torwart, Sonstige) per Kontaktbogen, einmal pro Aufnahme.
   b. Sichtbare Platzregion pro Kamera als Startwert für den Kalibrierlöser, einmal pro Aufnahme.
   c. Overlay-Urteil „Kalibrierung plausibel?“ pro Kamera, einmal pro Aufnahme und optional periodisch.
   d. Optionale QA-Triage für von der Pipeline markierte Zeitpunkte.
   Ohne API-Zugang oder bei Fehlern fällt die Pipeline auf rein geometrische und statistische Regeln zurück, z. B. „Sonstige = kleinstes Cluster“ und „Torwart = Tracklet mit Aufenthalt im Strafraum“.
3. **Determinismus für TDD:** LLM-Antworten werden pro Aufnahme als JSON-Artefakt gespeichert und bei Wiederholung wiederverwendet. Unit-Tests nutzen Fakes, LLM-Qualität wird nur in einem separaten Eval gegen die synthetische Ground Truth gemessen. Neuere Modelle akzeptieren keine Sampling-Parameter wie `temperature` mehr, Determinismus entsteht also nur durch Caching der Ergebnisse (claude-api-Skill, Thinking-Tabelle).
4. **API-Nutzung:** Python-SDK `anthropic`, Modell `claude-opus-5-5` als Standard. Strukturierte Ausgaben (`output_config.format`) mit JSON-Schema, Bilder vorab selbst auf die verarbeitete Größe skalieren und `oversized_image: "error"` setzen, damit nichts still verkleinert wird [Coordinates]. Weil die Pipeline offline läuft, sollte die Batch API genutzt werden (−50 %).
5. **Datenschutz** (Hinweis, nicht abschließend geprüft): Es werden Bilder von Personen an einen Cloud-Dienst geschickt, im Amateur- und Jugendfußball heikel. Laut Doku nutzt Anthropic hochgeladene Bilder nicht zum Training [Vision, FAQ]. Batch-Daten liegen bis zu 29 Tage beim Anbieter [Batch]. Weil die LLM-Stufe optional ist, lässt sich der Cloud-Versand abschalten.

## Offene Punkte

- Wie gut Haiku 5.5 im Vergleich zu Opus 5.5 Trikots benennt und Schiris erkennt, ist nicht dokumentiert und muss am Eval-Set gemessen werden.
- Die tatsächlichen Output-Token (inkl. Thinking) pro Aufruf sind geschätzt (1.000). Für eine echte Kostenbasis 10–20 Probeaufrufe machen und `usage` auswerten. In diesem Ticket wurden bewusst keine bezahlten API-Aufrufe gemacht.
- Ob der Startwert aus 3b den Kalibrierlöser messbar robuster macht, hängt vom Löser-Design ab (Ticket #3).

## Quellen

- [Vision] Vision-Guide: https://platform.claude.com/docs/en/build-with-claude/vision (Formate, Limits, Token-Formel, Auflösungsstufen, Limitations, FAQ)
- [Coordinates] Coordinates and bounding boxes: https://platform.claude.com/docs/en/build-with-claude/vision-coordinates (Resize-Regel, Referenzimplementierung, Pixelkoordinaten, `transformations`)
- [Pricing] Pricing: https://platform.claude.com/docs/en/about-claude/pricing (Modellpreise, Batch, Caching)
- [Batch] Batch processing: https://platform.claude.com/docs/en/build-with-claude/batch-processing (Limits, 24 h, 29 Tage, Vision im Batch)
- [RateLimits] Rate limits: https://platform.claude.com/docs/en/api/rate-limits (RPM/ITPM/OTPM je Tier, Batch-Queue, Spend-Caps)
- [Haiku 5.5] Modellübersicht Claude Haiku 5.5: https://platform.claude.com/docs/en/models/haiku-5-5/overview (Vergleichstabelle, Eingabe Text+Bild)
- claude-api-Skill (Claude Code), Abschnitte Current Models, Thinking & Effort: Modell-IDs, Effort-Standards, entfernte Sampling-Parameter
- Eigene Rechnungen: Token pro Bild mit der Referenzfunktion `resized_size` aus [Coordinates] (High-Res-Stufe 2576 px / 4784 Token), Bodenauflösung als `h / sin²(θ) · Δθ` mit h = 4,80 m, Δθ = 180°/1920 px
