# Revision 6.3 — Kopfgehäuse und Vorbereitung der Öffnung

## Stand

14. November 2026. Kopfstudie auf Basis von V6.2; keine visuelle Freigabe. Körper und Studio bleiben erhalten. Die neue Datei liegt unter `blender/models/danskbot_master_v6_3.blend`, das byteidentische V6.2-Archiv unter `blender/models/danskbot_master_v6_2_archive.blend`.

## Befund und Korrekturen

V6.2 verwendete für Schädelkappe, Visier und weißes Gehäuse offene Flächen ohne Wandstärke. Die Kappe hatte 224 offene Randkanten, das Visier 372, die weiße Schale 404. Diese Flächen waren aus einer gemeinsamen Oberfläche getrennt worden; offene Randkanten allein belegen daher noch kein sichtbares Loch. Zusätzlich endete die dunkle Kappe seitlich zu hoch und wirkte gegenüber der Referenz wie ein aufgesetzter Deckel.

V6.3 führt die seitliche Kappenkontur weiter zu den runden Kopfelementen herunter. Dafür wird die bestehende gemeinsame Kopffläche neu abgetastet; Kopfgröße, Kinnkontur und grundlegende Visierwölbung werden beibehalten. Alle drei äußeren Schalen erhalten explizit modellierte Innenflächen und geschlossene Randflächen. Der nominelle Versatz von 1,5 mm zeigt zum Kopfinneren; er ist keine überall exakt normale oder fertigungstechnisch validierte Wandstärke. Das Sensorband erhält eine 0,05-mm-Rückseite (nur geometrischer Abschluss des Inlays). Die drei Kameras und seitlichen Kopfelemente bleiben erhalten. Ein eigenes dunkelgraphitfarbenes, leicht metallisches Material wird ausschließlich der Kappe zugewiesen.

Bei der ersten Vorschau erzeugte der gleichmäßige Wandstärkenausgleich an engen Winkeln überlange Versätze. Diese Option wurde zunächst deaktiviert. Die vergrößerte Frontansicht zeigte anschließend dennoch Spitzen an den unteren Visier-Ecken. Der endgültige Stand ersetzt die automatische Wandextrusion deshalb durch explizite, begrenzt nach innen versetzte Innenflächen und verbundene Randflächen. Die erneute Frontvorschau zeigt diese Spitzen nicht mehr. Eine fehlerhafte Transformationszuordnung des neuen Abdeckungsankers wurde ebenfalls vor den regulären Renderings korrigiert. Die reine Topologieprüfung hätte beide visuellen Fehler nicht zuverlässig erkannt.

## Modulare Struktur

- `Head_Crown`: eigenständige obere Abdeckung, 1,5-mm-Wand, lokaler Ursprung am Öffnungsanker.
- `Head_Cover_Lift_Anchor`: separater Transformationsanker bei (0, 0,025, 1,67) m im Modellkoordinatensystem.
- `Black_Visor`: separates gewölbtes Visier mit geschlossener Rückseite.
- `Head_Ceramic_Shell`: separate weiße Gehäuseschale mit geschlossener Rückseite.
- `Sensor_Brow_Inlay` sowie die bestehenden drei Kamera-Linsen-/Blendenobjekte.
- Vorhandene linke/rechte Kopfelemente mit warmen Leuchtringen; nicht mit der Kappe verschmolzen.
- `Head_Internal_Keepout_Concept`: nicht renderndes Empty als vorläufige Einbauzone. Keine Elektronik oder erfundene Innenmechanik.

## Geplantes Öffnungskonzept

**Vorschlag, nicht freigegebene Mechanik:** zunächst kontrolliertes vertikales Abheben um etwa 80 mm, anschließend Bewegung nach hinten (+Y). Eine Schwenkbewegung wird zunächst nicht verwendet, da dafür eine konkrete Lagerung und seitliche Kollisionsfreiheit geklärt werden müssten. Es gibt keine Scharniere, Antriebe, Keyframes oder fertige Öffnungsanimation.

Das nicht rendernde Platzhaltervolumen misst nominell 130 × 130 × 90 mm und liegt im Kopfinneren. Es ist lediglich eine Planungsmarkierung, kein Nachweis, dass spätere Kameramodule, Platinen, Kabel und Befestigungen darin kollisionsfrei Platz finden. Die real nutzbare Zone muss nach Festlegung von Wandaufbau, Sensorhaltern und Öffnungsbahn geprüft werden.

## Qualität und verbleibende Grenzen

Die Vorschau zeigt eine zusammenhängend geschlossene obere Kontur. Oberhalb des Sensorbands bleibt jedoch ein unruhiger Reflexionsverlauf sichtbar. Die hochaufgelöste Seitenansicht zeigt außerdem eine kleine Oberflächenunruhe an der weißen Seitenfläche hinter dem unteren Visierübergang. Auch die schmale Verbindung zu Visier und weißer Schale benötigt weitere visuelle Beurteilung; eine überall gleich breite, fertigungsgerechte Fuge ist noch nicht nachgewiesen. Die seitlichen Kopfelemente wurden nicht neu gestaltet.

**Bewertung B: noch keine vollständige Erfüllung der visuellen Abnahmekriterien.** Die Öffnungsvorbereitung ist eine modulare Struktur, keine technisch validierte Konstruktion. Die sechs Paarungen aus Kappe, Visier, weißer Schale und Sensorband wurden statisch geprüft: keine Flächenschnitte. Drei Stichproben bei 5, 20 und 80 mm vertikalem Hub sind gegenüber diesen drei angrenzenden Bauteilen ebenfalls frei. Das ist kein kontinuierlicher Kollisionsnachweis und keine technische Bewegungsfreigabe. Keine uneingeschränkte Behauptung kollisionsfreier Geometrie.

Die Randkonturen wurden um nominell jeweils 0,3 mm entlang der Oberfläche zurückgesetzt; auch Eckpunkte werden berücksichtigt. Dies beseitigt die beim ersten Wandaufbau gefundenen Randüberschneidungen. Die nominell etwa 0,6 mm breite Fuge ist ein Modellierungsparameter, keine Fertigungstoleranz.

Die separate Blender-Prüfung vergleicht alle nicht bearbeiteten Meshes mit V6.2 und prüft ausgewertete Kopfbauteile auf offene Kanten, Mannigfaltigkeit, konsistente Flächenorientierung und Volumen. Ergebnisse: [Prüfdatei](../renders/previews/validation_v6_3.json).

## Renderings und Reproduzierbarkeit

[Visueller Vergleich](V6_3_VISUAL_REVIEW.html). Sieben V6.3-Ansichten und sieben V6.2-Vergleichsbilder: Front, Seite, Dreiviertel, Rücken, Visierdetail, Ganzkörper-Dreiviertel und zusätzliche Fugen-Nahaufnahme. Gleiche Kameras, Studio, 96 Cycles-Samples und 16-Bit-PNG; Kopfdetails 1500 × 1500 Pixel, Ganzkörper 1125 × 1500 Pixel. Die Referenz ist kein maßhaltiger CAD-Plan.

Skripte: [Modell und Renderings](../scripts/modeling/revise_head_v6_3.py), [Geometrieprüfung](../scripts/modeling/verify_head_v6_3.py). Ohne Optionen wird der Master aus V6.2 aufgebaut; `--render` rendert V6.3, `--render --baseline` rendert den unveränderten V6.2-Stand. `--draft` erzeugt kleinere Vorschauen, `--views` begrenzt die Ansichten.

Keine Innenmechanik, Elektronik, endgültigen Öffnungsanimationen oder Website erstellt. Nach der Revision zur visuellen Beurteilung stoppen.

## Abschließender technischer Befund

179 nicht bearbeitete Mesh-Objekte sowie Studiolichter und Farbverwaltung stimmen mit V6.2 überein. Die vier geprüften Kopfbauteile haben keine offenen oder nicht-mannigfaltigen Kanten, konsistente Orientierung und positives Volumen. Alle sechs gegenseitigen Paarungen sind ohne Flächenschnitte. Auch die Abdeckung gegen acht seitliche Ohr-/Flanschbauteile ist im geschlossenen Zustand ohne Flächenschnitte. Die Abhebestichproben bei 5, 20 und 80 mm prüfen nur Visier, weiße Schale und Sensorband; seitliche Kopfelemente und die gesamte kontinuierliche Bahn sind dabei nicht vollständig erfasst.

## Abschluss am 14. November 2026

Alle sieben V6.3-Kontrollrenderings und sieben V6.2-Vergleichsbilder wurden tatsächlich erzeugt und anhand Auflösung, 16-Bit-PNG-Format und SHA-256-Prüfsummen geprüft. Die lokalen Vergleichslinks sind gültig; eine Browser-Layoutprüfung wurde nicht durchgeführt. Die endgültige Fugen-Nahaufnahme bestätigt eine durchgehende Trennung ohne die zuvor offenen Übergänge, zeigt aber weiterhin kleine Wellen im Streiflicht. Die übrigen Körperbereiche sind geometrisch unverändert. Die Datei wurde im separaten Blender-Prüfprozess geöffnet.

Revisionsarbeit endet als dokumentierter Kontrollstand **B**, nicht als vollständige visuelle Freigabe. Weitere Oberflächenkorrekturen und eine belastbare mechanische Auslegung bleiben offen.
