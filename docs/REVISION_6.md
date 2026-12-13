# Revision 6 — Full Body Industrial Design Refinement

## Auftrag und Status

Weiterentwicklung der äußeren Körpergeometrie unterhalb des Kopfes auf Basis V5. Die verbindliche Masterreferenz bleibt unverändert. Kopf, Visier und seitliche Kopfelemente wurden nicht neu modelliert. Innenmechanik, Explosionsanimationen, vollständiges Rigging und Website wurden nicht begonnen.

**Qualitätsurteil:** V6 ist ein weiterentwickelter, bearbeitbarer Kontrollstand. Der geforderte Sprung zu einem vollständig überzeugenden, originalgetreuen Industrial-Design-Modell ist noch nicht erreicht. Technische Prüfung und vorhandene Renderings ersetzen diese visuelle Bewertung nicht. V6 soll vor weiterer Produktion beurteilt werden; für die nächste Produktionsphase wird keine Freigabe empfohlen.

## Analyse vor Änderungen

Gelesen wurden AGENTS.md, Projektbrief, Design-Spezifikation, 3D-Pipeline und V5-Bericht. Das vollständige Design-Sheet, V5-Ganzkörperbilder sowie neu berechnete neutrale V5-Seiten-/Rückansichten wurden geprüft. Die [interne Abweichungsliste](REVISION_6_ANALYSIS.md) wurde vor dem Modellumbau festgehalten.

## Geänderte Bauteile und Verfahren

| Bereich | Umsetzung | Sichtbarer Effekt / Grenze |
| --- | --- | --- |
| Schultern | Neue geneigte Kontrollquerschnitte mit unterschiedlicher vorderer/hinterer Tiefe, Stützringen und Subdivision; feine seitliche Trennlinie | Umgreifendere Kappe statt seitlicher Scheibe. Die charakteristische Referenzkontur ist weiterhin angenähert. |
| Oberarme | Individuell versetzte, konische Kontrollquerschnitte mit gerundeten, definierten Abschlüssen | Schlankerer Übergang von Schulter zum Ellenbogen; noch nicht alle Referenz-Flächenwechsel. |
| Ellenbogen | Bestehende äußere Gelenkkörper erhalten, Oberflächen und umgebende Schalen angepasst | Dunklere, besser eingebundene Gelenke; keine technisch konstruierte Innenmechanik. |
| Unterarme | Asymmetrische Querschnitte mit kräftigerem oberen Volumen, schmalem Handgelenk und neu platziertem Lichtstreifen | Stärkere Verjüngung und eigenständigere Silhouette. |
| Hände | Vorhandene gegliederte Finger um den Handgelenkspunkt vergrößert; neue Handfläche und separate dunkle Manschette | Fünf Finger je Hand bleiben erhalten. Handflächen und Ansätze wirken weniger winzig; Fingerhaltung und Daumenkonstruktion bleiben vereinfacht. |
| Brust / Klappe | V5-Wölbung, eigenständige Klappe mit 2-mm-Wand und Flagge erhalten; untere Brust zur Taille hin leicht verschmälert | Harmonischerer Übergang; feine Seitenübergänge sind weiterhin zu prüfen. |
| Taille | Neu geformte dunkle Verbindung mit variierender Tiefe und klareren Abschlüssen | Weniger gleichmäßiger tonnenförmiger Übergang; Referenzsegmentierung noch unvollständig. |
| Becken / Hüfte | Zusammenhängende zentrale Außenschale, verkleinerte äußere Gelenkkörper und ergänzende seitliche Hüftschalen | Große dunkle Zwischenräume reduziert. Zentraler Schalenverlauf und seitliche Überdeckungen bleiben zu grob gegenüber der Referenz. |
| Oberschenkel | Neue, entlang der Achse versetzte Querschnitte mit unterschiedlichen Vorder-/Rückseiten und schmalerem Knieanschluss | Deutlich weniger gleichmäßig bauchige Profile; noch fehlende präzise Gehäuseaufteilung. |
| Knie | Längliche, gerundete Kappe statt rechteckigem Block | Bessere Integration in das Beinprofil; genaue Referenzform noch nicht getroffen. |
| Unterschenkel | Neue asymmetrische Wadenform, schmaler Knöchel, angepasster Lichtstreifen | Differenziertere Front-/Seitenkontur. |
| Füße | Neu geformter flacher Zehenbereich, versetzter Rist, separate Sohle und Fersenlicht | Flacheres Profil; Übergang zum Knöchel bleibt stilisiert. |

Die neuen Schalen verwenden editierbare Quad-Kontrollkäfige mit 24 Umfangspunkten, individuell festgelegten Querschnitten, Stützringen und Catmull-Clark-Unterteilung. Große Abschluss-N-Gons werden nicht unterteilt; Abschlussdreiecke liegen hinter mehreren Stützringen. Das ist ein anderer Aufbau als die dicht abgetasteten V5-Profilflächen, bleibt aber eine skriptgestützte Bildableitung. Einzelne Trennlinien sind weiterhin dünne Kurven und keine durchgängig konstruierten Fertigungsfugen.

Bei der Kontrolle der hochaufgelösten Bilder lagen Schulterlinien zunächst stellenweise vor der Schale. Schulter- und Hüftlinien werden deshalb mit dicht abgetasteten Punkten auf die tatsächlich unterteilte Oberfläche projiziert und an ihr jeweiliges Schalenobjekt gebunden. Die betroffenen Kontrollbilder wurden anschließend neu berechnet. Das beseitigt die abstehenden Linien; es ersetzt keine echte konstruktive Panelteilung.

Für Schulter, Ellenbogen, Handgelenk, Hüfte, Knie und Knöchel wurden Transformationsgruppen mit lokalen Drehpunkten angelegt. Schalen, Finger und Sohlen bleiben getrennte Objekte. Diese Hierarchie ist eine Vorbereitung auf Animation, kein vollständiges Rig und keine Bestätigung kollisionsfreier Gelenkbewegungen.

## Proportionen und Referenztreue

Der Kopf bleibt geometrisch V5. Beinlängen, Kniepositionen und Körperhöhe wurden nicht grundsätzlich verschoben. Die Änderungen betreffen vor allem Schalenbreiten, Vorder-/Rückseitentiefe, Verjüngung, Überdeckung und Handgröße. Alle Maße sind konzeptionelle Modellierungsparameter.

Gegenüber dem Sheet bleiben sichtbar: abweichendes Kopf-Körper-Verhältnis aus der übernommenen V5-Basis; vereinfachte Schulter-/Brustübergänge; zu glatte oder unvollständig segmentierte Taille; vereinfachte Beckenplatten; noch nicht ausreichend fein geformte Hände, Knie und Füße. Licht und Materialreflexe wirken heller als in Teilen der Referenz. Die Silhouette ist in einzelnen Bereichen näher, aber eine insgesamt ausreichende Formtreue wird nicht bestätigt.

Die Ansichten zeigen weiterhin konkrete Qualitätsgrenzen: Die Brust wirkt frontal großflächig und wenig differenziert, die Schulterkappen besitzen oben abgeflachte Abschlüsse, und die Hüftüberdeckungen verschmelzen optisch teilweise mit der zentralen Schale. An Ellenbogen und Knie bleiben rundliche Gelenkkörper mit unruhigen Reflexen sichtbar. Rückensegmentierung und Übergänge zu den Gelenken entsprechen noch nicht dem Sheet. Der helle Studioaufbau lässt Weißflächen und Lichtstreifen stellenweise schwach voneinander abheben. Das sind offene visuelle Mängel, keine freigegebenen Designänderungen. Verdeckte Überschneidungen und Bewegungsfreiheit sind durch die neutralen Renderings nicht vollständig prüfbar.

## Konkrete Alternative für einen nächsten Auftrag

Weitere kleine Profilparameter-Änderungen allein sind kein überzeugender Weg zum geforderten Ziel. Empfohlen wird ein gezielter manueller Retopologie-/Subdivision-Workflow in Blender:

1. Front, Seite und Rücken als separat ausgerichtete Bildreferenzen anlegen; gemeinsame Landmarken für Schulter, Ellenbogen, Hüfte, Knie und Knöchel markieren und Bildabweichungen dokumentieren.
2. Pro Körperregion einen niedrig aufgelösten Kontrollkäfig mit wenigen bewusst gesetzten Flächen modellieren. Front-, Seiten- und Rückenkontur gleichzeitig korrigieren; keine universelle Profilfunktion für alle Bauteile.
3. Schulter, Becken und Fuß als priorisierte Musterteile mit echten Panelteilungen, Support-Loops und kontrollierten Bevels fertigstellen. Diese drei Teile zuerst visuell abnehmen.
4. Erst danach die Formensprache auf Arme und Beine übertragen und Hände mit plausibler Fingerbasis manuell nachformen. Reflexionsstreifen sowie neutrale Clay-Ansichten zur Flächenkontrolle verwenden.

Dieser nächste Workflow wird hier nur vorgeschlagen und nicht automatisch begonnen. Verdeckte Mechanik bleibt offen.

## Dateien und Reproduktion

- [V5 unverändert archiviert](../blender/models/danskbot_master_v5_archive.blend)
- [V6-Modell](../blender/models/danskbot_master_v6.blend)
- [Aktueller Master](../blender/models/danskbot_master.blend)
- [Reproduzierbares V6-Skript](../scripts/modeling/revise_body_v6.py)
- [Technische Prüfung](../scripts/modeling/verify_revision_6.py)
- [Eingangsprüfsummen einschließlich alter Bilder](revision_6_input_hashes.json)
- [Lokale visuelle Gegenüberstellung](V6_VISUAL_REVIEW.html)

```sh
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 \
  --python scripts/modeling/revise_body_v6.py
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 \
  --python scripts/modeling/revise_body_v6.py -- --baseline --views front,side,back,hero_34
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 \
  --python scripts/modeling/revise_body_v6.py -- --silhouette --views front --samples 16
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 \
  --python scripts/modeling/verify_revision_6.py
```

Das Skript lädt ausschließlich das V5-Archiv als Ausgangspunkt. `--draft` schreibt nach `renders/previews/v6_draft/` und verändert keinen Master. Der reguläre Lauf ersetzt nur V6-Ausgaben und den aktuellen Master; ältere Modelle und Renderings werden nicht überschrieben. Blender benötigt hier einen Start außerhalb der Sandbox.

## Kontrollbilder

Cycles im übernommenen hellen Studio, 64 Samples, Denoising, PNG mit 16 Bit; Ganzkörper 1125 × 1500, Details 1500 × 1500 Pixel. Front, Seite und Rücken verwenden orthografische Kameras mit demselben Maßstab. Keine Bloom-Nachbearbeitung.

| Ansicht | Datei |
| --- | --- |
| Front | [danskbot_v6_front.png](../renders/previews/danskbot_v6_front.png) |
| Seite | [danskbot_v6_side.png](../renders/previews/danskbot_v6_side.png) |
| Rücken | [danskbot_v6_back.png](../renders/previews/danskbot_v6_back.png) |
| Dreiviertel | [danskbot_v6_hero_34.png](../renders/previews/danskbot_v6_hero_34.png) |
| Oberkörper | [danskbot_v6_upper_body.png](../renders/previews/danskbot_v6_upper_body.png) |
| Arme und Hände | [danskbot_v6_arms_hands.png](../renders/previews/danskbot_v6_arms_hands.png) |
| Hüfte und Beine | [danskbot_v6_hips_legs.png](../renders/previews/danskbot_v6_hips_legs.png) |

Vier zusätzliche `danskbot_v5_matched_*.png` zeigen V5 in denselben Kameras und Lichtern. Die [Vergleichsübersicht](V6_VISUAL_REVIEW.html) stellt sie V6 gegenüber und bietet zusätzlich die gerenderte Frontsilhouette neben beziehungsweise transparent über einem unveränderten Frontausschnitt des Sheets. Die Höhe wird annähernd angeglichen; Unterschiede in Perspektive, Pose und Referenzdarstellung verhindern einen exakten Pixelvergleich. Die HTML-Datei ist ein lokaler Prüfbericht, keine Produktwebsite.

## Ausführung und technische Prüfung

Am 8. November 2026 mit Blender **4.5.2 LTS** und Cycles auf der CPU tatsächlich erzeugt und nach der Korrektur der Trennlinien erneut geprüft. Der Prozess endete erfolgreich mit `V6_VALIDATED 25 shells 12 images`.

- V6-Blender-Datei gespeichert und in einem neuen Blender-Prozess erfolgreich geöffnet.
- 25 neue, ausgewertete Schalen: geschlossene Mannigfaltigkeit, konsistente Flächenorientierung, positives Volumen und endliche Koordinaten geprüft.
- Kopf-Meshes in Weltkoordinaten gegenüber dem V5-Archiv unverändert; per SHA-256-Fingerabdruck geprüft.
- Fünf getrennt segmentierte Finger pro Hand, zwölf Gelenk-Transformationsgruppen und zyklusfreie Elternhierarchien geprüft. Kein vollständiges Rig oder Bewegungstest.
- Serviceklappe weiterhin separates Objekt mit 2 mm Solidify-Wand; Flagge bleibt ihr zugeordnet.
- Vier Schulter-/Hüftlinien liegen numerisch auf ihren zugehörigen ausgewerteten Schalen; Abstand der Kontrollpunkte unter 0,0001 m geprüft.
- Sieben V6-Kontrollbilder, vier neu gerenderte V5-Vergleichsbilder und eine transparente Silhouette vorhanden; PNG-Abmessungen und 16-Bit-Ausgabe geprüft. Silhouettenhintergrund transparent, Körper deckend.
- Gespeicherte Kameramatrizen, orthografische Maßstäbe und Studiolichteinstellungen des Vergleichs stimmen überein.
- Alle 14 im Eingangsmanifest erfassten Referenz-, Archiv- und älteren Renderdateien per Prüfsumme unverändert.

Ergebnisse: [validation_v6.json](../renders/previews/validation_v6.json), [Prüflog](../renders/previews/verify_v6.log), [V6-Build-/Renderlog](../renders/previews/build_v6.log), [V5-Vergleichslauf](../renders/previews/v6_matched_v5.log). Die lokalen Datei- und Bildverweise der Vergleichsübersicht wurden auf Existenz geprüft.

**Beurteilung:** Die technische Erzeugung ist abgeschlossen. Die visuellen Qualitätsziele sind nicht vollständig erfüllt; insbesondere Schulteranschlüsse, Taille, Hüftüberdeckungen, Gelenke und präzise Panelteilungen benötigen weitere Ausarbeitung. Keine Freigabe für die nächste Entwicklungsphase empfohlen. Die Arbeit stoppt nach V6; über den vorgeschlagenen anderen Modellierungsworkflow und die sichtbaren Abweichungen ist zunächst visuell zu entscheiden.
