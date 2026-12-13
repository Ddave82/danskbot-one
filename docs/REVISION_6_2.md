# Revision 6.2 — Reference-Matched Industrial Design

## Status und Entscheidung

**12. November 2026 · B: Kontrollstand mit erforderlicher manueller Nacharbeit. Keine visuelle Freigabe.**

V6.2 bearbeitet ausschließlich Schultergehäuse und deren sichtbare Anschlüsse, die dunkle Taille sowie Becken und äußere Hüftanschlüsse. Die Geometrie wurde tatsächlich verändert und unter [danskbot_master_v6_2.blend](../blender/models/danskbot_master_v6_2.blend) gespeichert. Das Ziel einer hochwertigen, eng an die Referenz angeglichenen Ausarbeitung ist **noch nicht vollständig erreicht**. Insbesondere die Schulterform bleibt zu rund und die Hüftkörper sind noch zu deutlich als separate Gelenkvolumen erkennbar.

[Direkter Referenz-/V6.1-/V6.2-Vergleich mit Clay-Bildern](V6_2_VISUAL_REVIEW.html). Die bestehende V6.1-Datei und ihr [identisches Archiv](../blender/models/danskbot_master_v6_1_archive.blend) bleiben erhalten. Der generische `danskbot_master.blend` bleibt auf V6.

## Referenz und tatsächlich verwendete Arbeitsweise

Projektanweisungen, Design-Spezifikation und V6.1-Bericht wurden gelesen. Front, Seite, Rücken, technische Oberkörperansicht und Details des vollständigen Design-Sheets wurden gemeinsam betrachtet. Die Referenz ist ein gestalterischer Maßstab, kein vermessener Konstruktionsplan. Die technischen Angaben bleiben konzeptionell.

Die interaktive Blender-Bedienung war nach erneutem Zugriff verfügbar. Die V6.1-Arbeitskopie wurde mit drei orthografisch ausgerichteten Bildreferenzen geöffnet. Der bestehende rechte Schulterkäfig wurde im Edit Mode selektiert und in Seiten-, Front- und Rückansicht geprüft. Ein lokaler Verschiebeversuch betraf neun obere Kontrollpunkte. Die Tastaturbelegung führte dabei zusätzlich zu einem unbeabsichtigten Y-Versatz. Dieser Arbeitsversuch wurde separat gespeichert und ausgelesen; **sein Y-Versatz wurde nicht in den V6.2-Master übernommen**.

Der finale Modellstand verwendet anschließend numerisch definierte, lokale Änderungen derselben Kontrollkäfige, gespiegelt auf beide Seiten, sowie gezielt eingefügte Stützschleifen an der bestehenden Taille. Die endgültigen Koordinaten werden durch das Revisionsskript gesetzt. **Dies war kein vollständiger manueller Retopologie-Durchgang.** Die interaktive Studie diente der Konturprüfung; die finale Geometrie ist überwiegend programmiertes Mesh-Editing. Die noch ausstehende manuelle Formarbeit wird deshalb nicht als erledigt ausgegeben.

Es wurden keine neuen generischen Schulter-, Rumpf- oder Becken-Grundkörper eingesetzt. Die bestehenden Schulter- und Becken-Käfige behalten ihre Vertex-/Flächenzuordnung. Nur die Taillenoberfläche erhielt zusätzliche lokale Schleifen, und vier äußere V-Dichtflächen wurden ergänzt. Die getrennten Bauteile bleiben erhalten.

## Tatsächliche Geometrieänderungen

| Bereich | Änderung | Ergebnis / Grenze |
| --- | --- | --- |
| Schulterkappen L/R | Bestehende 33-Vertex-Käfige mit gezielt verschobenen acht Rand-Landmarken und nachgeführten Stützringen; oberer Verlauf angeglichen, Front-/Rückränder weiter um den Gelenkbereich geführt, unterer Abschluss verbreitert | Weniger spitzer unterer Auslauf und größerer Umschlag. Seitliche Schale bleibt zu oval bzw. rund; die charakteristische fein differenzierte Referenzkontur ist nicht ausreichend erreicht. |
| Schulterunterlagen und sichtbare Gelenkaußenkörper | Korrespondierende Käfigkorrektur der dunklen Unterlagen; Gelenkaußenkörper oben in Tiefe/Höhe zurückgesetzt, unterer Anschluss lokal verlängert und verschmälert | Kontrollierterer dunkler Anschluss. Der offene Abstand zum Oberarm ist durch den nachgeführten dunklen Anschluss überbrückt. Die Form dieses Anschlusses benötigt weiter visuelle Feinabstimmung. |
| Taille | Bestehende Ringtopologie lokal durch zusätzliche Stützschleifen ergänzt; echte flache horizontale Vertiefung und vier schmale Längsvertiefungen; geringer Chevron-Verlauf | Segmentierung ist geometrisch vorhanden und im Clay-Bild sichtbar. Sie wirkt noch regelmäßig; das fein abgestimmte seitliche Zusammenspiel der Referenz fehlt teilweise. |
| Becken-Front-/Rückpanel | Erhaltene 7 × 9-Käfige unten stärker zur Mitte verjüngt, obere Anbindung erhalten | Die Mittelschale wirkt weniger wie ein durchgehender breiter Gürtel, bleibt jedoch im unteren Bereich zu eigenständig und spitz. |
| Becken-Seitenpanels | Untere Kontrollreihen nach innen geführt, Ausschnitt-/Randhöhen korrigiert | Deutlichere Trennung von Mittel- und Seitenschalen. Die Einfassung der Oberschenkel ist noch nicht referenzgenau. |
| Dunkle V-Übergänge | Vier separate äußere Dichtflächen zwischen Mittel- und Seitenschalen, mit Subdivision und 2-mm-Modellwand | Räumliche dunkle Übergänge statt aufgemalter Linien. Ihre Breite und Verlaufsrichtung benötigen noch visuelle Abstimmung. Kein Nachweis einer konstruktiv ausgearbeiteten Dichtung. |
| Hüftaußenkörper L/R | Bestehende Körper in Tiefe und Höhe reduziert | Weniger dominante Rundvolumen, jedoch weiterhin sichtbar kugelig; kein neues Gelenksystem. |

Die Weißmaterialien, Studiolichter, Farbverwaltung und Kameras wurden nicht verändert. Kopf, Visier, Sensoren, Hals, Brustwölbung, Serviceklappe, Flagge, Arme außerhalb der Schultern, Hände, Knie, Beinschalen und Füße bleiben erhalten. Die unveränderten Bereiche sind damit nicht automatisch als referenztreu freigegeben.

## Clay-Prüfung und Korrekturschleife

Zuerst wurden neutrale Clay-Vorschauen erzeugt und die Schulter-/Beckendetails sowie Front-, Seiten- und Rückkontur betrachtet. Dabei fielen eine zu hohe Schulterspitze und zu offene Hüftausschnitte auf. Die obere Schulterkontur wurde abgesenkt; die unteren Becken-Seitenränder und Hüftaußenkörper wurden erneut lokal korrigiert.

Die erweiterte Flächenprüfung fand anschließend vier lokale Überschneidungen zwischen den neuen V-Dichtflächen und den angrenzenden Seitenschalen. Die Dichtflächen wurden innerhalb ihrer Zwischenräume verkürzt und etwas zurückgesetzt. Der erneute Test findet in den **68 gezielt geprüften Paarungen keine Flächenschnitte**. Diese Aussage gilt nur für die geprüfte statische Pose, nicht für den ganzen Roboter oder spätere Bewegung.

Ein erstes Materialbild zeigte außerdem einen offenen Abstand zwischen Schulter und Oberarm. Der vorhandene dunkle Schulteranschluss wurde lokal nach unten geführt und unter der Schalenunterlage verschmälert. Auch diese endgültige Form wurde erneut mit allen 68 Bauteilpaarungen geprüft; keine Flächenschnitte in diesem Testumfang.

Die finalen Kontrollbilder verwenden dieselbe gespeicherte V6.2-Geometrie. Clay benutzt ein einheitliches neutrales Material; die anschließenden Materialbilder verwenden die vorhandenen Premium-Materialien. Keine veränderte Beleuchtung oder verdeckende Kamerawahl zur Kaschierung der Formabweichungen.

## Bewertung der drei Musterbereiche

1. **Sind die Schultern deutlich näher an der Referenz?** Nur teilweise. Umschlag und unterer Abschluss sind gezielter ausgearbeitet. Eine deutlich überzeugendere Gesamtform lässt sich anhand der Bilder noch nicht bestätigen: Die Schale bleibt zu rund, die Innenanbindung und der Oberarmabschluss stimmen nicht ausreichend überein.
2. **Ist die Taille glaubwürdig und hochwertig integriert?** Die echte Segmentierung verbessert die Lesbarkeit gegenüber der glatten V6.1-Verbindung. Für eine hochwertige Freigabe fehlen noch präzisere seitliche Segmentverläufe und die abgestimmte Anbindung unter der Brust. Der Gesamteindruck bleibt etwas gürtelartig.
3. **Entsprechen Becken und Hüfte besser dem Sheet?** Die stärker zulaufende Mittelschale und dunklen V-Übergänge gehen in die gewünschte Richtung. Die separaten runden Hüftkörper und die untere Schalenform unterscheiden sich weiterhin deutlich vom Vorbild. Keine vollständige Designübereinstimmung.
4. **Ist der Workflow für die restlichen Details geeignet?** Die vorhandenen niedrigen Käfige, getrennten Bauteile und Render-/Prüfwerkzeuge sind weiter nutzbar. Weitere rein numerische Randkorrekturen allein sind für die benötigte Flächenqualität nicht ausreichend. Ein vollständiger interaktiver Kontur- und Retopologie-Durchgang bleibt erforderlich.
5. **Welche manuelle Arbeit bleibt?** Die folgenden Schritte sind nicht ausgeführt und benötigen einen neuen Auftrag nach der visuellen Beurteilung.

| Priorität | Konkrete manuelle Blender-Arbeit |
| --- | --- |
| Schulter | Die acht Richtungssegmente des seitlichen Käfigs lokal erweitern, statt nur die äußeren acht Punkte weiter zu verschieben. Im Edit Mode vorderen und hinteren Schalenumschlag getrennt nachführen; obere Innenkante abrunden und unteren Anschluss an die Oberarmschale anhand Front/Seite/Rücken zusammen formen. Innere Flächenrichtung und Randabstand kontrollieren. |
| Hüfte / Becken | Die unteren seitlichen Ausschnitte direkt an der erhaltenen Oberschenkelform ausarbeiten. Die freiliegenden runden Hüftaußenkörper durch eine zusammenhängend geformte äußere Anschlusskontur einfassen; Mittelschalenende verbreitern/beruhigen, ohne die zentrale V-Sprache zu verlieren. |
| Taille | Längssegmente und Chevron-Fuge in Seiten- und Rückansicht nachführen. Engere, formgerechte lokale Edge-Loops setzen und mit streifenden Reflexionen prüfen. Keine zusätzliche Innenmechanik dafür erforderlich. |
| Gemeinsame Abnahme | Orthografische Clay- und Materialbilder aller drei Bereiche zusammen beurteilen. Das Design-Sheet enthält perspektivische Unterschiede; keine exakten CAD-Maße daraus behaupten. |

## Dateien und Wiederholung

- [Neue V6.2-Datei](../blender/models/danskbot_master_v6_2.blend)
- [Unverändertes V6.1-Archiv](../blender/models/danskbot_master_v6_1_archive.blend)
- [Reproduzierbares lokales Revisionsskript](../scripts/modeling/revise_reference_v6_2.py)
- [Endgültige Kontrollkäfige als JSON](v6_2_control_meshes.json)
- [Statisches Geometrie-/Erhaltungsprüfskript](../scripts/modeling/verify_revision_6_2.py)
- [Eingangsprüfsummen](revision_6_2_input_hashes.json)
- [Prüfergebnis](../renders/previews/validation_v6_2.json)
- [Vergleichsseite](V6_2_VISUAL_REVIEW.html)

Die Arbeitsszene `blender/scenes/danskbot_v6_2_edit_session.blend` und `v6_2_mesh_inspection.json` dokumentieren den interaktiven Versuch, nicht den finalen V6.2-Master. Sie dürfen nicht als freigegebene Produktionsgeometrie verwendet werden.

```sh
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 --python scripts/modeling/revise_reference_v6_2.py
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 --python scripts/modeling/revise_reference_v6_2.py -- --render clay
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 --python scripts/modeling/revise_reference_v6_2.py -- --render material
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 --python scripts/modeling/revise_reference_v6_2.py -- --render material --baseline
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 --python scripts/modeling/verify_revision_6_2.py
python3 scripts/rendering/build_v6_2_review.py
```

`--draft` rendert mit 800 Pixel Höhe / 24 Samples in ein separates Vorschauverzeichnis. `--views` begrenzt Ansichten. Die regulären Ausgaben liegen in `renders/previews/v6_2/`: jeweils sechs Clay-, V6.2-Material- und unveränderte V6.1-Materialbilder. Alle sechs Kameras sind orthografisch. Materialbilder: Ganzkörper 1125 × 1500, Details 1500 × 1500, PNG RGB mit 16 Bit, Cycles CPU, 96 Samples und Denoising. Die finalen neutralen Clay-Prüfbilder verwenden 600 × 800 bzw. 800 × 800 Pixel, 8 Bit und 24 Samples. Referenzausschnitte auf der Vergleichsseite verwenden das unveränderte Originalbild über SVG-Bildfenster.

## Prüfumfang und Freigabe

Die separat erneut geöffnete Blender-Datei wurde auf geschlossene ausgewertete Meshes, konsistente Flächenorientierung, positives Volumen und endliche Koordinaten geprüft. **17 bearbeitete/ergänzte Komponenten**, **166 unveränderte übrige Mesh-Objekte**, **67 geschützte Eingangsdateien** und identische Kamera-/Licht-/Farbeinstellungen sind im Prüfbericht dokumentiert. Die modulare Objektstruktur bleibt erhalten; kein vollständiges Rig und keine Bewegungsfreigabe.

Die Vergleichsseite wird statisch auf gültige lokale Bild-/Dateiverweise geprüft. Eine gerenderte Browser-Layoutprüfung ist nicht erfolgt. Das technische Ergebnis ist kein Beleg für Designgenauigkeit oder reale Funktionsfähigkeit.

**Stop zur visuellen Beurteilung von V6.2.** Keine Innenmechanik, kein Rigging, keine Animationen und keine Produktwebsite begonnen. Eine weitere Formrevision oder nachfolgende Entwicklungsphase benötigt einen neuen Auftrag.

Abschlussprüfung am 12. November 2026: 18 PNG-Dateien (sechs V6.2-Clay-, sechs V6.2-Material- und sechs V6.1-Vergleichsbilder) samt Auflösung, Bittiefe und Prüfsummen kontrolliert; alle lokalen Verweise der Vergleichsseite geprüft. Die finale Datei wurde im getrennten Blender-Prüfprozess geöffnet. Ein zusätzlicher interaktiver Öffnungsversuch war wegen des gesperrten Macs nicht möglich.
