# Blender- und 3D-Pipeline

## Ziel und technische Grundlage

Das Ziel ist eine reproduzierbare Blender-Produktion mit Python-API (`bpy`) und einer echten, bearbeitbaren 3D-Masterdatei. Dieselbe freigegebene Modellbasis soll fotorealistische Studio-Renderings und interaktive Webanimationen ermöglichen. Die erste Außenmodellstudie ist in [MILESTONE_1.md](MILESTONE_1.md) dokumentiert. Ihre visuelle Freigabe steht aus; die folgenden weiteren Produktionsschritte bleiben Planungsgrundlage.

Das finale Konzeptbild unter `assets/reference/danskbot_design_sheet.png` ist verfügbar und visuell geprüft. Vor dem Modellieren damit abgleichen (Merkmale: [DESIGN_SPEC.md](DESIGN_SPEC.md)). Es enthält beispielhafte Maß- und Technikangaben; bis zur Validierung nur als Konzeptwerte behandeln.

## Vorgeschlagener Produktionsablauf

1. Referenzdatei sichten, Vorgaben und offene Annahmen festhalten.
2. Silhouette und abgestimmte Blockout-Proportionen in einer editierbaren Szene erstellen.
3. Außenmodell aus sorgfältig aufgebauten Gehäuseformen, kontrollierten Übergängen, Gelenken und Fugen verfeinern.
4. Bewegliche Komponenten separieren; Objektursprünge, Benennung und Hierarchien für Animationen einrichten.
5. PBR-Materialien, Lichtsetups und Kameras in separaten Szenen abstimmen.
6. Vorschau- und finale Standbilder sowie geplante Animationen erzeugen.
7. Webvariante exportieren und Export im Zielrenderer prüfen.

Skripte sollen wiederholbar und mit verständlichen Parametern aufgebaut sein. Blender-Version, Abhängigkeiten und Renderparameter nach ihrer Auswahl dokumentieren.

## Vorgeschlagene Szenenorganisation

Dateien passen nach `blender/models/` (Mastermodell), `blender/scenes/` (Szenen), `blender/animations/` (Animationsprojekte) und in die einschlägigen Unterordner von `scripts/`. Innerhalb der Blender-Datei eine gut benannte Collection-Struktur verwenden, beispielsweise:

- `DB_Character`: Gesamtorganisation und Hauptkörper.
- `Head`, `Torso`, `Arms`, `Hands`, `Legs`, `Feet`: sichtbare Hauptkomponenten.
- `Mechanics`: Gelenke und konstruktive Übergänge.
- `Head_Internals`, `Torso_Internals`: rein konzeptionelle Innenansichten für freigegebene Enthüllungsanimationen.
- `Rig`, `Cameras`, `Lights`: Steuerung und Szene.

Dies ist ein Organisationsvorschlag, keine bereits umgesetzte Datei. Das Modell soll separat animierbare Gehäuseschalen, Kopf und Visier, Gliedmaßen, Hände und Finger sowie Schulter-, Hüft-, Knie- und Knöchelgelenke unterstützen. Sinnvolle lokale Ursprünge und nachvollziehbare Hierarchien erhalten. Auf WebGL-Tauglichkeit und saubere Geometrie achten.

## Interne Konzeptkomponenten

Für geplante Öffnungs- und Explosionsdarstellungen können ein Sensorarray und interne Sensor-/Elektronikmodule, eine Trägerstruktur, Computer-/Elektronikmodule, ein konzeptionelles Energiemodul sowie eine Rückenschale modelliert werden. Diese Einbauten sollen visuell glaubwürdig sein. Sie sind ausdrücklich **keine behauptete funktionsfähige Ingenieurskonstruktion** und begründen keine unbestätigten Produktspezifikationen.

## Materialien und Assets

Die Materialrichtung aus der [Design-Spezifikation](DESIGN_SPEC.md) umsetzen: satiniertes warmweißes Gehäuse, dunkelgraphitfarbene Gelenke, glänzend schwarzes Visier, dezente metallische Details, warmweiße Lichtakzente und rote/weiße Brustflagge. Texturen unter `assets/textures/`, wiederverwendbare Materialdateien unter `assets/materials/` organisieren. Farbwerte und PBR-Parameter nach Freigabe festlegen und dokumentieren.

## Rendering-Standards und Studios

### Primär: Clean White Premium Studio (freigegebene Richtung)

Weißer bis warmweißer Hintergrund mit nahtloser Studiofläche, großen weichen Lichtquellen, ruhiger minimalistischer Komposition, sanften Verläufen auf Gehäuseflächen und hochwertigen Reflexen auf dem Visier. Bevorzugter Renderer ist Blender Cycles. Physikalisch plausible Reflexionen und Global Illumination bilden die Grundlage; Ambient Occlusion bleibt subtil, Kontaktschatten realistisch und weich.

### Sekundär: Dark Cinematic Technology Studio (geplant)

Kontrollierter dunkler Hintergrund mit zurückhaltenden Lichtakzenten für freigegebene technische Detail- und Explosionsbilder. Dasselbe verbindliche Mastermodell und dieselben Designmerkmale verwenden.

Vorgesehene Standbilder: Front-, Seiten- und Rückansicht; Dreiviertel-Hero; Kopfdetaillierung; geöffnete Kopfabdeckung; geöffneter Oberkörper; technische Explosionsansicht; Produktansichten mit transparentem Hintergrund. Renderauflösung und Bildfreigabe pro Anwendungsfall bestimmen. 4K-Qualität ist für finale Marketingbilder angestrebt, soweit Hardware und Renderzeit dies erlauben. Vorschauen unter `renders/previews/`, freigegebene finale Renderings unter `renders/final/` speichern.

## Animationen und Explosionsansichten

Geplante Sequenzen:

1. **Product Reveal:** elegante Kamerafahrt und Rotation um das Gesamtprodukt.
2. **Head Sensor Reveal:** Kopfabdeckung öffnen und Sensoren sowie Innenaufbau zeigen.
3. **Chest Technology Reveal:** Brustabdeckung öffnen und konzeptionelle Komponenten zeigen.
4. **Exploded View:** mehrere Gehäuse- und Technikkomponenten kontrolliert auseinanderfahren.
5. **Mechanical Details:** Hände, Gelenke und einzelne mechanische Details animieren.

Animationen sollen soweit möglich reversibel und mit einem normalisierten Fortschrittswert steuerbar sein, damit ihre Progression an den Scrollverlauf gebunden werden kann. Transformationen, Zeitabschnitte, Ausgangspositionen und Grenzen konsistent anlegen. Reihenfolge, Dauer, Rigging-Ansatz und konkrete Interaktion sind noch offen. Keine Animation darf nicht verifizierte Fähigkeiten als echte Produktfunktion ausgeben.

## Export für WebGL

- `.blend` als bearbeitbare Masterdatei.
- `.glb` oder `.gltf` als interaktives Webformat, vorgesehenes Zielverzeichnis `exports/glb/`.
- `.png` für Renderings sowie optimierte Bildsequenzen oder moderne Bildformate, wenn eine Passage vorgerendert ausgegeben wird.

Geometrie, Materialanzahl, Texturauflösung und Animationsdaten für den Einsatzzweck prüfen und reduzieren, ohne die freigegebene Gestaltung zu verändern. Auf korrekte Skala und Ausrichtung, Ursprünge, Normals, Materialdarstellung, Transparenz und benötigte Animationen prüfen. Datei in der tatsächlichen Webumgebung laden und Interaktion testen. Dateigrößen-, Polygon-, Textur- und Laufzeitbudgets, Kompression und genaue Exportparameter sind offen.

## Qualitätssicherung

- Silhouette, Flagge und charakteristische Merkmale mit der freigegebenen Referenz vergleichen.
- Objektstruktur, Benennung, Hierarchien und Einzelbewegungen überprüfen.
- Material- und Lichtdarstellung in Vorschauen kontrollieren.
- Öffnen/Schließen und Explosionssequenzen vorwärts und rückwärts prüfen.
- Export auf Materialtreue, Maßstab, Fehlerbilder, Laufzeit und brauchbare Dateigröße prüfen.
- Render- und Exportprotokolle sowie wichtige Produktionsentscheidungen dokumentieren.
