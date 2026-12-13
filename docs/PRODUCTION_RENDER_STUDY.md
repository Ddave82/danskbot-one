# Produktfoto-Studie des aktuellen Modellstands

## Zweck und Qualitätsstatus

**Historischer Stand V3:** Diese Szene und ihr Produktbild enthalten noch nicht die spätere [Kopf-/Brustrevision 4](HEAD_CHEST_REVISION_4.md).

Diese Szene zeigt, wie der aktuelle DanskBot-Master mit einer gezielt eingerichteten Produktbeleuchtung und differenzierterem Materialverhalten wirkt. Sie ist eine Renderstudie, keine Freigabe als finales Marketingbild. Höhere Auflösung und mehr Samples sind kein Nachweis für Originaltreue oder fertige Modellqualität. Gehäuseübergänge, mechanische Details und einige Oberflächen benötigen gegenüber dem Design-Sheet weitere Ausarbeitung.

Der direkte Bildvergleich zeigt insbesondere noch folgende Abweichungen: Die Kopfkappe und die Sensorzone gehen weniger geschlossen ineinander über als in der Referenz; Hals und Gelenke wirken stärker metallisch. Schulter-, Hüft- und Knieschalen sowie Finger sind vereinfacht. Die feinen Gehäusefugen und Lüftungsdetails der Referenz fehlen teilweise. Diese Punkte sind Modellierungsarbeit für eine weitere Revision; die vorliegende Beleuchtungsstudie löst sie nicht.

## Umsetzung

- Aktueller Master mit Kopfrevision 3 als Ausgangspunkt.
- Separate Studioszene mit durchgehender, gekrümmter Hohlkehle und automatisch am Modell ausgerichtetem Bildausschnitt.
- Große Hauptlichtquelle, dezentes Fülllicht, schmale Gegenlichtquelle, Oberlicht und eigene Hintergrundbeleuchtung.
- Niedrigere Umgebungshelligkeit für besser lesbare Materialien, weiche echte Kontaktschatten und indirekte Beleuchtung.
- Satiniertes warmweißes Gehäuse mit feiner Oberflächenstruktur, dunkleres Graphit, gebürstete Metallanmutung und kontrollierte Visierreflexionen. Parameter sind visuelle Vorschläge.
- Zusätzliche Unterteilung und milde Oberflächenglättung in der separaten Renderszene. Der neutrale Master wird vom Renderskript nicht verändert.
- Cycles auf CPU, bis zu 192 Samples, adaptives Sampling, Denoising und AgX. Ausgabe: 2400 × 3200 Pixel, RGB-PNG mit 16 Bit pro Kanal.

## Dateien

- [Produktbild](../renders/final/danskbot_production_study.png)
- [Separate Blender-Szene](../blender/scenes/danskbot_production_study.blend)
- [Reproduzierbares Renderskript](../scripts/rendering/render_production_study.py)
- [Renderprotokoll](../renders/final/production_study.log)

## Wiederholung

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup \
  --python-exit-code 1 --python scripts/rendering/render_production_study.py
```

Mit `-- --draft` entsteht ein kleiner Lichttest in `renders/previews/`. Der vollständige Lauf speichert die eigene Produktionsstudie unter `blender/scenes/` und ersetzt das oben verlinkte Produktbild. Blender muss in dieser Umgebung wegen der Metal-Initialisierung außerhalb der Sandbox starten.

## Ausführung und Prüfung

Am 8. November 2026 mit Blender 4.5.2 LTS erfolgreich gerendert; Laufzeit einschließlich Speicherung rund 14 Minuten 19 Sekunden. Die gespeicherte Szene wurde separat wieder geöffnet und auf Cycles, 192 Samples, die aktive Produktionskamera sowie 2400 × 3200 Pixel bei 16 Bit geprüft. Der PNG-Dateikopf bestätigt die Ausgabeparameter. [Prüfprotokoll der Szene](../renders/final/production_scene_validation.log).

Das fertige Bild wurde visuell kontrolliert: Der Roboter ist vollständig im Bild, der Bodenanschluss ist sichtbar, die Ausgabe ist vollständig. Die Kontrolle zeigt weiterhin wellige Highlights an mehreren Schalenabschlüssen sowie einen unzureichend ausgearbeiteten Übergang zwischen Kopfkappe und Sensorzone. Diese sichtbaren Modellprobleme verhindern die Einstufung als fertiges Premium-Produktbild. Eine weitere Geometrieüberarbeitung ist erforderlich, um die Qualität der Masterreferenz zu erreichen.
