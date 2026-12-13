# Kopfrevision 3 — Ableitung aus drei Ansichten

## Verbindliche Formgrundlage

[Das freigegebene Design-Sheet](../assets/reference/danskbot_design_sheet.png) wird gemeinsam in Front-, rechter Seiten- und Rückansicht ausgewertet. Die technische Dreivierteldarstellung dient als zusätzliche räumliche Kontrolle. Die Körpergestaltung bleibt als bisherige Grundlage bestehen; überarbeitet wird der Kopf.

| Ansicht | Abgeleitete Formvorgabe | Umsetzung |
| --- | --- | --- |
| Front | Unteres Gesicht und Kinn werden schmaler; runde Schädeldecke; kleine Sensoren oben im Visier | Veränderliche Querschnittsbreiten, nach unten verjüngter Kiefer, drei kleine eingebettete Linsen |
| Seite | Tief sitzendes vorderes Kinn; nach hinten aufsteigende Unterkante; gerundeter Hinterkopf; hinten angeordnete seitliche Kopfelemente | Asymmetrische Querschnitte mit separat festgelegtem vorderem und hinterem Verlauf |
| Rücken | Geschlossene gerundete Schale, seitliche Elemente und Ausschnitt am Hals | Durchgehende hintere Flächen, keine Übernahme einer flachen Frontmaske als Rückseite |
| Dreiviertel und Detail | Konvexes schwarzes Visier liegt in einer geformten Schale; schmale warme Ringe | Gemeinsame zusammenhängende Geometriegrundlage und gemeinsame Randnormalen für getrennte Bauteile |

Die Parameter sind eine Modellierungsableitung aus der Bildreferenz und keine nachgewiesenen Produktmaße. Die Kopfform wird anhand neutraler Kameras beurteilt, nicht nur anhand einer vorteilhaften Hero-Perspektive.

## Modellaufbau

Die vorherige Konstruktion aus annähernd rechteckigen, konzentrischen Flächen wurde ersetzt. Die neue Grundform besitzt längs interpolierte, dichte Querschnitte mit variabler Breite und Tiefe. Die vordere Kinnpartie reicht tiefer und weiter nach vorne als der hintere Unterkiefer. Die Visierunterkante ist gekrümmt, die obere Kuppel abgerundet.

Visier, Keramikschale und dunklere Kopfkappe bleiben getrennte Objekte, verwenden aber dieselben geometrischen Randpositionen und Flächennormalen. Die Sensoren folgen der lokalen Neigung der Stirnfläche. Leuchtringe und seitliche Kopfelemente folgen der Kopfbewegung in der Winkpose.

## Dateien

- [Aktuelle Masterdatei](../blender/models/danskbot_master.blend)
- [Aktuelle Winkpose](../blender/scenes/danskbot_wave.blend)
- [Sicherung der Version 2](../blender/models/danskbot_master_v2.blend)
- [Aktuelles Modellierungsskript](../scripts/modeling/build_danskbot_base.py)
- [Sicherung des V2-Skripts](../scripts/modeling/build_danskbot_v2_archive.py)

## Kontrollbilder

- [Kopf — Front](../renders/previews/danskbot_v3_head_front.png)
- [Kopf — rechte Seite](../renders/previews/danskbot_v3_head_side.png)
- [Kopf — Rücken](../renders/previews/danskbot_v3_head_back.png)
- [Kopf — Dreiviertel](../renders/previews/danskbot_v3_head_34.png)
- [Gesamtmodell — Dreiviertel](../renders/previews/danskbot_v3_hero_34.png)
- [Winkpose](../renders/previews/danskbot_v3_wave.png)

## Reproduktion

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup \
  --python-exit-code 1 --python scripts/modeling/build_danskbot_base.py -- \
  --render --views head_front,head_side,head_back,head_34,hero_34,wave \
  --resolution 1800 --samples 40
```

Wie zuvor setzt das Skript die aktive Szene zurück und ersetzt die generierten Ausgaben. Im separaten Hintergrundprozess starten. Die aktuelle Umgebung benötigt wegen der Metal-Initialisierung einen Blender-Start außerhalb der Sandbox. Finale visuelle Freigabe ausstehend; keine exakte Übereinstimmung allein aus der technischen Ausführung behaupten.

## Abschlussprüfung

Alle sechs Kontrollbilder wurden mit Cycles in 1350 × 1800 Pixeln erzeugt und visuell betrachtet. Die Blender-Dateien konnten erneut geöffnet werden. Der Vergleich zur M1-Grundlage bestätigt 151 unveränderte Körper-Meshes. Die gespeicherte Geometrie besitzt die schmalere untere Kieferpartie und die nach hinten ansteigende Unterkante. Die Kopfringe folgen der Winkpose. Dies bestätigt die Umsetzung der Formkorrekturen, nicht eine exakte Reproduktion aller Bilddetails.

[Prüfskript](../scripts/modeling/verify_revision_3.py) · [Prüfergebnis](../renders/previews/validation_v3.json)
