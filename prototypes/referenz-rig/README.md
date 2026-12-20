# PROTOTYP: Referenz-Rig (Issue #11), wegwerfen

Wegwerf-Code für die Frage, wie das Referenz-Rig aussehen soll. Er liegt nur auf dem Branch `prototype/referenz-rig`, nicht auf `main`.

- `rig-vergleich.html`: per Doppelklick öffnen. Kamera-Anordnung frei einstellen oder geführte Durchgänge anklicken. Gerechnet wird mit echten Gyroflow-Linsenprofilen (Kannala-Brandt). Die Logik steckt im reinen Modul `RigModel` (erstes `<script>`).
- `rig_in_blender.py`: baut eine aus der Seite exportierte Variante in der Testszene nach und rendert je Kamera ein Standbild. Darüber legt es die mit KB projizierten Feldlinien als Kontrolle.

  ```
  blender -b abstoss_433_vs_442raute.blend -P prototypes/referenz-rig/rig_in_blender.py -- variante.json [ausgabeordner] [frame]
  ```

Ergebnis und Entscheidung: siehe Kommentar in Issue #11.

## Ergebnis (Vorschlag, noch nicht bestätigt)

- **Kamera:** Rollei Actioncam 9s Plus, vermutlich natives 4K, 114 min in 4K auf Akku, ca. 77–95 €. Das Gyroflow-Profil ist am Bildrand unbrauchbar (7,7 % der Fläche), daher selbst kalibrieren. Rückfall: Lamax X5.2 (ohne Profil) oder EK7000 Pro in 2.7K. Details: `markt-kameras.md`.
- **Anordnung:** 3 Kameras quer auf einer Schiene, Stativ 5,0 m (Objektive ca. 5,1 m), 5 m hinter der Seitenlinie auf Höhe der Mittellinie. Schwenk 0° / ±33,5°, Neigung 10,5° (Mitte) / 25° (außen).
- **Kennzahlen:** 100 % abgedeckt (ganzer Spieler), 80 % von 2 Kameras gesehen. An der fernen Seitenlinie 0,55 m/px quer zur Linie (schlechtester Punkt 0,72) und 3,7 cm/px entlang der Linie. Spieler mindestens 44 px, Ball mindestens 5 px.
- **Was zählt:** Abdeckung ist leicht, 2 Kameras reichen schon. Die Tiefenauflösung an der fernen Linie hängt fast nur von Höhe und echter Sensorauflösung ab, nicht von Anzahl oder Modell.
- **Montage:** ca. 513 € ohne Kameras: walimex pro AIR Jumbo 600, K&M-Schiene, 3× Kugelkopf, Powerbank, Sandsäcke, Abspannung. Details: `markt-montage.md`.
- **Kontrolle:** `render/` enthält EEVEE-Renders der Variante. Die KB-Projektion der Feldlinien liegt im Median 1 px neben den gerenderten Linien.
