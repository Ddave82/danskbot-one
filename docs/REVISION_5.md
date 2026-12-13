# Revision 5 — Design Fidelity & Surface Quality

**Stand:** 8. November 2026. Kontrollstand zur visuellen Abnahme; keine vollständige Designübereinstimmung oder Produktionsfreigabe behauptet. Nach dieser Revision wird gestoppt. Innenmechanik und Explosionsanimationen wurden nicht begonnen.

## Ausgangspunkt und Referenzvergleich

Verbindlich bleiben das [vollständige Design-Sheet](../assets/reference/danskbot_design_sheet.png), die [Kopf-Nahansicht](../assets/reference/danskbot_head_detail.png), die Design-Spezifikation und die 3D-Pipeline. Die V4-Ansichten von vorne, seitlich, hinten und in Dreiviertel wurden vor der Änderung betrachtet. Auffällig waren die hohe Kopfkappe, große helle Sensorfassungen, abstehende seitliche Kopfelemente, die starke Klappenkontur und die gerillten Schulter-/Armschalen.

Der bisherige Master wurde bytegenau als [V4-Archiv](../blender/models/danskbot_master_v4.blend) gesichert. [SHA-256-Prüfsummen](revision_5_input_hashes.json) erfassen das Archiv, ältere Modellarchive, Referenzbilder und das V4-Skript. Diese Eingaben werden vom V5-Skript vor jedem Aufbau geprüft.

## Geometrie und Materialänderungen

| Bereich | Umsetzung in V5 |
| --- | --- |
| Kopf | Kappe oben um maximal 10 mm reduziert und Kopf um 12 mm abgesenkt; Breite geringfügig reduziert. Untere Visiergrenze steigt an den Ecken gerundet an. Gemeinsame Flächenbasis und Randnormalen für Visier, Kappe und Unterschale. |
| Sensoren | Fassungsradius von 7 auf 4,8 mm reduziert; dunklere Linsen und deutlich geringerer Überstand. Schmaleres, eng an der Visierfläche liegendes Sensorband. |
| Seitliche Kopfelemente | Kleinere kreisförmige Einheiten, schmalere Leuchtringe und an der Kopfoberfläche ausgerichtete Anschlussflächen statt der aufgesetzten elliptischen V4-Montagekörper. |
| Hals | Oberen Halsverlauf entsprechend der Kopfverschiebung verkürzt; dezente Segmentfugen. |
| Schultern | Neue gewölbte seitliche Schildflächen mit umgreifendem Rand, separatem Seitenfeld, Wandstärke und kontrollierter Randrundung. Gelenkhülle an die Schalenüberdeckung angepasst. Beide Seiten bleiben getrennte Objekte. |
| Weitere Gehäuse | 46 vorhandene Profilkörper neu abgetastet: darunter Ober-/Unterarme, Hand-/Fingersegmente, Hüftabdeckungen, Bein- und Fußschalen sowie dunkle Profilkörper. Grundprofile übernommen, Oberarme gezielt gestrafft. |
| Brust | V4-Wölbung grundsätzlich erhalten, vorderer Scheitel um etwa 7 mm zurückgenommen. Gleichmäßige Querschnitte ohne die scharfen Ableitungswechsel der früheren Superellipse. |
| Serviceklappe | Eigenständiges Mesh mit 2 mm nach innen gerichteter Wandstärke. Zielwert der unteren Fuge 0,7 mm; schmale seitliche Abstände. Dunkle Rücklage unter dem echten Zwischenraum ersetzt die aufliegende schwarze Kurve. Randradius 0,2 mm. |
| Flagge | Neu auf die tatsächliche gekrümmte Oberfläche gelegt und an der Klappe befestigt. Kreuzgrenzen ausdrücklich im Mesh angelegt; satteres Rot und geringere weiße Glanzanteile. Der Farbwert ist eine visuelle Abstimmung, kein verbindlicher Farbstandard. |
| Lichtlinien | Schmale, nahezu bündige Bruststreifen entlang der Oberfläche; Rückenlicht und Perforation auf die neue Rückenschale angepasst. |

Alle Maße sind Modellierungsparameter im konzeptionellen Maßstab, keine validierten Fertigungsdaten.

## Oberflächenverfahren und technische Grenzen

Die ursprünglichen Profilkörper hatten wenige axiale Ringe, große Abschluss-N-Gons und einen Subdivision-Modifier. In den Renderings entstanden an den Übergängen fächerförmige Rillen. V5 ersetzt diese Kombination durch längs interpolierte kubische Splines mit stetiger erster und zweiter Ableitung, dichte Quad-Seitenflächen, separat abgetastete Randradien und ebene radiale Abschlussflächen. Die feinen Abschlussdreiecke liegen in ebenen Bereichen und werden nicht mehr gemeinsam mit der Seitenfläche unterteilt.

Für die Schultern wurde die einfache Profilkörper-Konstruktion verworfen und stattdessen eine geformte Flächenpatch-Konstruktion mit Solidify und begrenztem Bevel eingesetzt. Damit wurde eine alternative Blender-Modellierungstechnik tatsächlich verwendet. Material, Licht oder zusätzliche Samples allein beheben die ursprünglichen Geometrieprobleme nicht.

Die Kopf- und Schulterflächen bleiben prozedurale Bildableitungen. Das Sheet enthält keine vermessenen Flächen oder konsistenten CAD-Schnitte. Für einen noch engeren Abgleich wären gezielt manuell gesetzte Subdivision-Kontrollkäfige mit Support-Loops und orthografischer Bildüberlagerung sinnvoll. Ein solcher nächster Schritt ist **offen** und wird vor der visuellen Abnahme nicht begonnen. V5 enthält keine fertige Bewegungsriggierung und keinen geprüften Scharnierablauf.

## Dateien und Wiederholung

- [Versionierter V5-Master](../blender/models/danskbot_master_v5.blend)
- [Aktueller Master](../blender/models/danskbot_master.blend)
- [Revisionsskript](../scripts/modeling/revise_design_v5.py)
- [Geometriehilfen](../scripts/modeling/surface_geometry_v5.py)
- [Renderprotokoll](../renders/previews/build_v5.log)
- [Protokoll aller sieben Ausgangsansichten](../renders/previews/build_v5_all_views.log); die beiden Ganzkörperansichten wurden anschließend wegen einer korrigierten Beckenüberschneidung neu berechnet.
- [Prüfskript](../scripts/modeling/verify_revision_5.py)

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup \
  --python-exit-code 1 --python scripts/modeling/revise_design_v5.py

/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup \
  --python-exit-code 1 --python scripts/modeling/verify_revision_5.py
```

Das Skript lädt stets das V4-Archiv. Ein vollständiger Lauf ersetzt ausschließlich V5-Ausgaben und den aktuellen Master. `--draft --views bust,hero_34` schreibt kleinere Vorschauen nach `renders/previews/v5_draft/` und verändert keinen Master. Blender benötigt in dieser Umgebung einen Start außerhalb der Sandbox. Ältere Renderings, Winkszene und Produktionsstudie bleiben historische Vergleichsstände.

## Kontrollrenderings

Cycles, 64 Samples mit adaptivem Sampling und Denoising, AgX, RGB-PNG mit 16 Bit. Detailbilder: 1500 × 1500 Pixel; Ganzkörper: 1125 × 1500 Pixel. Der helle Studioaufbau verwendet weiche Flächenlichter, indirekte Beleuchtung, Boden und Kontaktschatten; für den Hintergrund wurde eine zusätzliche große Lichtquelle ergänzt.

| Ansicht | Datei |
| --- | --- |
| Kopf Dreiviertel | [Öffnen](../renders/previews/danskbot_v5_head_34.png) |
| Kopf Front | [Öffnen](../renders/previews/danskbot_v5_head_front.png) |
| Kopf Seite | [Öffnen](../renders/previews/danskbot_v5_head_side.png) |
| Oberkörper Dreiviertel | [Öffnen](../renders/previews/danskbot_v5_bust.png) |
| Brust Seite | [Öffnen](../renders/previews/danskbot_v5_chest_side.png) |
| Gesamt Front | [Öffnen](../renders/previews/danskbot_v5_front.png) |
| Gesamt Dreiviertel | [Öffnen](../renders/previews/danskbot_v5_hero_34.png) |

## Noch sichtbare Abweichungen und Abnahmepunkte

- Visierbreite, Kinnrahmen und Sensorband sind weiterhin angenäherte Flächen; die Referenz wirkt in den Übergängen feiner. Die unteren seitlichen Visierübergänge benötigen besonders genaue visuelle Beurteilung.
- Die seitlichen Kopfanschlüsse sind noch stärker als eigenständige Flansche lesbar. Ihre Einbindung und die Größe der Leuchteinheiten müssen abgenommen werden.
- Die neuen Schulterfelder sind glatter und präziser, aber ihre Kontur und Gelenküberdeckung entsprechen noch nicht nachweislich exakt dem Design-Sheet.
- Brust-/Taillenverhältnis, Klappenverlauf und reduzierte Halslänge sind in den Ganzkörperbildern zu beurteilen. Die sehr schmale Fuge ist dort bewusst weniger dominant.
- Hüftabdeckungen, Hände, Knie und Füße bleiben in der Form vereinfacht. Oberflächenglättung stellt die noch fehlenden Referenzdetails nicht her.
- Die Ganzkörperkontrolle zeigte zunächst eine Überschneidung des neu interpolierten dunklen Beckenrahmens mit der bestehenden weißen Frontabdeckung. Die Rahmentiefe wurde daraufhin reduziert und beide Ganzkörperbilder erneuert.
- Helligkeit und Reflexe lassen die dunkle Kopfkappe teils heller als im Sheet erscheinen. Warmweiß, Glanzgrad, Flaggenrot und Lichtintensität bleiben visuell abzustimmen.

**Abnahme erforderlich:** Kopfproportionen und Übergänge, Schulterkontur, Brustwölbung/Fuge, Gesamtproportionen sowie Material- und Lichtwirkung. Keine anschließende Detailmechanik oder weitere Revision ohne neue Beauftragung.

## Ausführung und Abschlussprüfung

Blender 4.5.2 LTS hat den V5-Master und alle sieben Kontrollbilder erfolgreich erstellt. Alle Ansichten wurden visuell betrachtet; Front und Dreiviertel zeigen den vollständigen Roboter. Die erneuerten Ganzkörperbilder bestätigen, dass die weiße Beckenfront nicht mehr vom inneren Rahmen verdeckt wird.

Der gespeicherte V5-Master wurde erneut geöffnet. Die technische Prüfung bestätigt 46 geschlossene, nach außen orientierte neu aufgebaute Profilkörper, die eigenständige Klappe mit 2 mm Wandstärke, die untergeordnete Flagge sowie alle sieben PNG-Dateien mit den angegebenen Abmessungen und 16 Bit Farbtiefe. Sämtliche erfassten Archiv- und Referenzprüfsummen sind unverändert. Die Geometrieprüfung ist keine vollständige Kollisionsanalyse aller Bauteile und keine Bestätigung exakter Designübereinstimmung.

[Maschinenlesbares Prüfergebnis](../renders/previews/validation_v5.json) · [Prüfprotokoll](../renders/previews/validation_v5.log)

**Arbeitsstatus: Revision 5 abgeschlossen und zur visuellen Abnahme gestoppt.**
