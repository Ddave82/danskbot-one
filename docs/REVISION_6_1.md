# Revision 6.1 — Design-Finishing und Qualitätsentscheidung

## Status

Fokussierte Überarbeitung des äußeren V6-Modells. **Bewertung B — gezielte manuelle Nacharbeit erforderlich.** Die Revision ist ein bearbeitbarer Kontrollstand und keine visuelle Freigabe. Die verbleibenden Abweichungen rechtfertigen noch keinen Wechsel zu Innenmechanik, Rigging, Animation oder Website.

Der bereinigte Stand wurde am **9. November 2026** vollständig in Blender erzeugt, gerendert und erneut geöffnet. Die Bewertung beruht auf den tatsächlichen Front-, Seiten-, Rück-, Dreiviertel- und Detailbildern sowie dem Vergleich mit der Masterreferenz und V6.

## Ausgangspunkt und Methode

Gelesen und geprüft wurden Projektanweisungen, Design-Spezifikation, 3D-Pipeline, V6-Bericht und Vergleichsseite. Das vollständige Master-Sheet wurde zusammen mit V6-Front-, Seiten-, Rück- und Detailbildern betrachtet. Der V6-Master wurde in Blender geöffnet. [Befund vor Änderungen](REVISION_6_1_ANALYSIS.md).

V6 verwendete geschlossene Querschnittskörper auch dort, wo eine dünne, umgreifende Gehäuseschale nötig ist. Das führte an der Schulter zum flachen oberen Abschluss und am Becken zu optisch verschmelzenden Volumen. V6.1 ändert deshalb die Topologie dieser lokalen Bauteile, statt nur Querschnittsradien zu variieren.

**Tatsächlich ausgeführt:** gezielt programmierter Aufbau komponentenspezifischer Meshes, Catmull-Clark-Unterteilung, unterstützende Rand-Loops, Solidify-Wandstärken und kleine Bevels. **Nicht ausgeführt:** manuelle Retopologie durch interaktives Platzieren und Nachführen der Vertices im Blender-Viewport. Das Skript führt explizit angegebene räumliche Kontrollpunkte aus; es rekonstruiert keine exakte CAD-Geometrie aus dem Bild.

## Geänderte Bereiche

| Bauteil | Eingriff | Ergebnis und verbleibende Grenze |
| --- | --- | --- |
| Schulterkappen L/R | Neue seitliche Flächenkäfige mit acht individuell gesetzten Rand-Landmarken, vier Stützringverläufen und vier zentralen Quads; Subdivision und 2-mm-Wand | Durchgehende gewölbte Oberfläche ohne flache obere Abschlussfläche. Die Schulter erscheint seitlich weiterhin zu oval; Referenzkontur und Umschlag zum Oberarm fehlen teilweise. |
| Schulterunterlagen L/R | Separate dunkle, etwas größere Rückenschale mit 3-mm-Wand; alte aufgelegte Trennlinien entfernt | Echte räumliche Bauteilgrenze statt gezeichneter Linie. In Dreiviertelansicht bleibt der hintere/innere Schulteranschluss zu offen. |
| Becken | Drei überlagerte V6-Volumen und ihre Linien ersetzt durch vier getrennte Front-/Seiten-/Rückenpanels auf gemeinsamen räumlichen Randvorgaben | Kontrollierter Gürtelverlauf, echte schmale Fugen und 2,5-mm-Wand. Der obere Rand sitzt näher an der Taille; untere Ausschnitte folgen der Hüfte noch nicht präzise genug. |
| Taille | Lokale Vertexkorrekturen am erhaltenen V6-Mesh, reduzierte mittlere Ausbauchung und angepasster unterer Übergang | Ruhigerer Anschluss an den Beckengürtel. Die gestalterische Segmentierung der Referenz fehlt weiterhin. |
| Becken-Träger / Hüftaußenkörper | Untere sichtbare Trägerzone zurückgesetzt, vorhandene äußere Hüftgelenkkörper um 8 % verkleinert | Weniger dominanter dunkler Block. Runde Hüftkörper bleiben sichtbar und sind noch nicht wie im Sheet von passenden Schalen eingefasst. |
| Ellenbogen / Knie | Neue äußere Drehgelenkgehäuse aus gezielt definierten axialen Abschnitten, gerundeten Rändern und zurückhaltenden Achsdeckeln | Ruhigere Reflexionen und kleinere dunkle Deckel. Keine konstruktiv ausgearbeitete Gelenkmechanik oder Bewegungsfreigabe. |
| Objektstruktur | Neue Schulter- und Gelenkobjekte an die vorhandenen V6-Transformationsgruppen gebunden; sichtbare Hüftkörper zugeordnet | Separate Bauteile bleiben erhalten; kein neues Rig angelegt. |

Die axialen Abschnitte dienen ausschließlich den sichtbaren Drehgelenkgehäusen. Für Schulter und Becken wurden keine Kugel-/Zylindergrundkörper eingesetzt.

Die erste Vorschau zeigte einen zu spitzen oberen Schulterrand und einen zu weit von der Taille abstehenden Beckengürtel. Diese lokalen Randverläufe wurden nach Sichtprüfung korrigiert, bevor die hochaufgelösten Kontrollbilder erzeugt wurden.

Die Rückansicht und anschließende technische Prüfung deckten zusätzlich Durchdringungen des dunklen Unterbaus durch die neuen Beckenpanels sowie einen fehlerhaften axialen Randverlauf der dünnen Gelenkdeckel auf. Der Unterbau wurde innerhalb der Schalen zurückgesetzt; der untere Taillenbereich erhielt einen lokal begrenzten Einzug. Die Randbreite der Achsdeckel wird nun durch deren tatsächliche Dicke begrenzt. Die erneute statische Flächenprüfung findet bei den 16 gezielt geprüften Paarungen aus Beckenpanels, Taille, Träger und Hüftaußenkörpern keine Überschneidungen. Das ist keine Aussage über den gesamten Roboter oder spätere Bewegungen.

## Bewusst erhalten

Kopf, Visier, seitliche Kopfelemente, Brustwölbung, gesamte Brustschalen, separate Serviceklappe, Flagge, Hände, Ober-/Unterarmschalen, Ober-/Unterschenkelschalen, Knieabdeckungen und Füße bleiben geometrisch erhalten. Gliedmaßenlängen und Gelenkpositionen wurden nicht verändert. Das vorhandene helle Studio bleibt unverändert. Neue dunkle Materialien werden als Kopien angelegt, damit gemeinsam genutzte Kopf- und andere Materialien nicht verändert werden.

Diese Erhaltung ist keine nachträgliche Bestätigung der vollständigen Referenztreue dieser Bereiche. Insbesondere Kopf-/Körperverhältnis, Brustdifferenzierung und Handhaltung aus V6 bleiben Teil der Gesamtbeurteilung.

## Visuelle Entscheidung und notwendige Nacharbeit

**B — Gezielte manuelle Nacharbeit erforderlich.** Die neuen Schalen sind lokal besser kontrollierbar, weshalb der gesamte modulare Modellansatz nicht verworfen werden muss. Die Bilder rechtfertigen jedoch kein A. Wiederholte automatische Parameteränderungen ohne aktive Konturarbeit sind für die offenen Formen nicht sinnvoll.

| Priorität / Bauteil | Konkrete erforderliche Modellierungsarbeit |
| --- | --- |
| 1 — Schulterkappen und innere Schulteranschlüsse | Im Blender-Viewport Front-, Seiten- und Rückkontur gleichzeitig an Referenzebenen anpassen. Vorderen und hinteren Schalenumschlag um den Gelenkbereich ausarbeiten; die seitliche Kontur von der ovalen Kappe zur charakteristischen Referenzform führen. Lokale Edge-Loops entlang der Panelgrenzen setzen und den Abstand zum Oberarm kontrollieren. |
| 2 — Becken-Seitenpanels und Hüftanschluss | Untere Ausschnitte um die Oberschenkel/Hüftkörper anhand aller drei Ansichten nachführen. Träger und Schale so verzahnen, dass keine kugeligen freien Zwischenstücke dominieren. Front-/Rückpanel-Wölbung und reale Fugenbreite mit einer gemeinsamen Kontrollfläche abstimmen. |
| 3 — Taille / unterer Brustanschluss | Dunkle Taillensegmentierung aus der Referenz als getrennte äußere Flächen ausarbeiten, ohne die Brustwölbung zu verändern. Vorder-, Seiten- und Rückübergang mit Reflexionsstreifen kontrollieren. |
| 4 — Ellenbogen-/Knieanschlüsse | Form der Anschlussausschnitte in den erhaltenen Arm-/Beinschalen präzisieren. Deckel, Außenkörper und Knieabdeckung als zusammenhängendes äußeres Gelenkpaket beurteilen; erst in einer später freigegebenen Phase Bewegung/Kollision prüfen. |

Dafür wird ein gezielter interaktiver Blender-Modellierungsdurchgang empfohlen: ausgerichtete Bildreferenzen, gemeinsame Landmarken, Bearbeitung der vorhandenen niedrigen Kontrollkäfige im Edit Mode, anschließend neutrale Clay-/Reflexionskontrolle und Abnahme der drei Musterbereiche Schulter, Taille und Hüfte. Die vorhandenen Szenen, Materialien, modulare Struktur und Renderautomatisierung können weiterverwendet werden. Dieses Vorgehen ist der nächste Produktionsschritt; es wird hier nicht als bereits erledigt ausgegeben.

Das Design-Sheet ist kein vermessener Konstruktionsplan. Sichtbare Unterschiede zwischen seinen Ansichten, verdeckte Flächen und reale Gelenkfunktion bleiben offen. Alle Wandstärken und Abstände dieser Revision sind konzeptionelle Modellierungsparameter.

## Dateien und Vergleich

- [V6.1 Blender-Datei](../blender/models/danskbot_master_v6_1.blend)
- [Unverändertes V6-Archiv](../blender/models/danskbot_master_v6_archive.blend)
- [Reproduzierbares Revisionsskript](../scripts/modeling/revise_finishing_v6_1.py)
- [Prüfskript](../scripts/modeling/verify_revision_6_1.py)
- [Gezielter Becken-Flächentest](../scripts/modeling/check_v6_1_intersections.py)
- [Eingangsprüfsummen](revision_6_1_input_hashes.json)
- [Vergleichsseite: Masterreferenz, V6, V6.1](V6_1_VISUAL_REVIEW.html)

`danskbot_master.blend` bleibt unverändert auf V6. Der neue, noch nicht freigegebene Stand liegt ausschließlich unter dem eindeutigen V6.1-Dateinamen. Ältere Modelle, Referenzen und Renderings werden nicht ersetzt.

| Ansicht | V6.1 |
| --- | --- |
| Front | [danskbot_v6_1_front.png](../renders/previews/danskbot_v6_1_front.png) |
| Seite | [danskbot_v6_1_side.png](../renders/previews/danskbot_v6_1_side.png) |
| Rücken | [danskbot_v6_1_back.png](../renders/previews/danskbot_v6_1_back.png) |
| Dreiviertel | [danskbot_v6_1_hero_34.png](../renders/previews/danskbot_v6_1_hero_34.png) |
| Schulterdetail | [danskbot_v6_1_shoulder_detail.png](../renders/previews/danskbot_v6_1_shoulder_detail.png) |
| Taille / Becken | [danskbot_v6_1_waist_pelvis.png](../renders/previews/danskbot_v6_1_waist_pelvis.png) |

Für alle sechs Ansichten liegen zusätzliche Bilder aus dem unveränderten V6-Archiv mit dem Präfix `danskbot_v6_matched_6_1_` vor. Kameras, Licht, Farbmanagement, Auflösung und Samplezahl sind bei beiden Modellständen identisch. Front, Seite und Rücken sind orthografisch mit identischem Maßstab. Die Referenzausschnitte der Vergleichsseite sind nur annähernd auf gleiche Figurenhöhe ausgerichtet; sie sind keine maßhaltige Pixelmessung.

Cycles, 96 Samples mit adaptivem Sampling und Denoising; PNG 16 Bit. Ganzkörperansichten 1125 × 1500 Pixel, Detailbilder 1500 × 1500 Pixel. Die Vorschau verwendet 800 Pixel Höhe und 24 Samples. Keine KI-Bilder oder nachträglich veränderten Roboterbilder.

## Wiederholung

Aus dem Projektverzeichnis:

```sh
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 \
  --python scripts/modeling/revise_finishing_v6_1.py
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 \
  --python scripts/modeling/revise_finishing_v6_1.py -- --baseline
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 \
  --python scripts/modeling/check_v6_1_intersections.py
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 \
  --python scripts/modeling/verify_revision_6_1.py
```

`--draft` schreibt ausschließlich in `renders/previews/v6_1_draft/` und speichert keinen Master. `--views` begrenzt die zu rendernden Ansichten. `--build-only` speichert nur die Geometrie zur Zwischenprüfung; danach müssen die Kontrollbilder erneut regulär erzeugt werden. Blender wird hier wegen der Sandbox-Grafikinitialisierung außerhalb der Sandbox gestartet.


## Abschließendes Prüfergebnis

Ausgeführt mit **Blender 4.5.2 LTS**, Cycles auf der CPU. Render- und Prüfläufe wurden erfolgreich beendet.

- **20 ausgewertete Komponenten** geprüft: 16 neue Schalen/Gelenkgehäuse und vier lokal veränderte vorhandene Körper. Geschlossene Mannigfaltigkeit, konsistente Flächenorientierung, positives Volumen und endliche Koordinaten bestätigt.
- **98 erhaltene Objekte** anhand ausgewerteter Weltgeometrie, Flächen und Materialzuordnung mit dem V6-Archiv verglichen; unverändert. Dazu gehören die geschützten Kopf-/Brustbereiche und die erhaltenen Gliedmaßenschalen.
- **16 gezielte Paarungen am Becken** mit einem statischen Dreiecksflächen-Test geprüft: keine Überschneidung der vier Panels mit Taille, Träger oder Hüftaußenkörpern. Das Ergebnis ist über die Prüfsumme an die gespeicherte V6.1-Datei gebunden.
- Elternzuordnungen der neuen Schulter-/Gelenkbauteile geprüft; keine Zyklen. Keine Aussage über kollisionsfreie Gelenkbewegung und kein vollständiges Rig.
- **12 PNG-Dateien** geprüft: sechs V6.1-Ansichten und sechs V6-Vergleichsbilder, jeweils in der vorgesehenen Auflösung mit 16 Bit.
- Kamera-, Licht- und Farbmanagement-Einstellungen beider Vergleichsstände stimmen überein.
- **53 geschützte Eingangsdateien** per SHA-256 unverändert, darunter ältere Modelle, Referenzen, bisherige Renderings und der generische V6-Master.
- V6.1-Datei erfolgreich in einem getrennten Blender-Prozess geöffnet.

Nachweise: [Prüfergebnis](../renders/previews/validation_v6_1.json), [Becken-Flächentest](../renders/previews/intersections_v6_1.json), [Prüflog](../renders/previews/verify_v6_1.log), [Renderlog](../renders/previews/build_v6_1.log), [V6-Vergleichslauf](../renders/previews/v6_1_baseline.log).

Die sechs V6.1-Ansichten wurden direkt als Bilddateien betrachtet. Die lokalen Bild-/Dateiverweise und Sprungmarken der HTML-Vergleichsseite wurden statisch geprüft. Die Browser-Vorschau war durch die `file:`-Sperre des Browserwerkzeugs blockiert; eine gerenderte Browser-Layoutprüfung wurde daher nicht durchgeführt.

**Abschlussentscheidung: B.** Keine visuelle Freigabe für die nächste Entwicklungsphase. Weitere Arbeit erfordert die oben konkret beschriebene Kontur- und Anschlussbearbeitung. V6.1 endet hier zur visuellen Beurteilung; Innenmechanik, Rigging, Explosionsanimationen und Website wurden nicht begonnen.
