# Meilenstein 1 — Außenmodellstudie

## Status und Umfang

Erste ausführbare Außenmodellstudie auf Basis der verbindlichen Referenz `assets/reference/danskbot_design_sheet.png`. Die vorhandene Masterreferenz wurde visuell betrachtet; Front, rechte Seite, Rücken und Details flossen in die Geometrie ein. Die visuelle Freigabe des erzeugten Modells steht aus. Technische Daten des Design-Sheets bleiben konzeptionell. Als Modellmaßstab wurde ungefähr 1,75 m verwendet.

## Erzeugung

Blender 4.5.2 LTS ist unter `/Applications/Blender.app/Contents/MacOS/Blender` installiert. Hintergrundbetrieb und `bpy` funktionieren außerhalb der Ausführungssandbox. Innerhalb der Sandbox stürzt diese Installation bei der Metal-Initialisierung ab, bevor Python ausgeführt wird. Cycles ist verfügbar; die Kontrollbilder werden mit CPU-Cycles und Denoising gerendert. GPU-Rendering wurde nicht als funktionierender Produktionspfad verifiziert.

Vom Projektverzeichnis aus:

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --python-exit-code 1 \
  --python scripts/modeling/build_danskbot_base.py -- \
  --render --resolution 1800 --samples 32
```

Ohne `--render` wird nur die Masterdatei erzeugt. Das Skript baut eine eigenständige Szene auf und setzt die aktive Blender-Szene zurück; daher im separaten Hintergrundprozess verwenden. Es ersetzt die generierte Masterdatei und bei `--render` die vier Kontrollbilder. Manuelle Änderungen an einer Kopie sichern, bevor erneut generiert wird. Es gibt keine zusätzlichen Python-Abhängigkeiten außerhalb von Blender.

## Modell und Szene

- Individuelle Mesh-Querschnitte für Gehäuse, Torso, Kopf, Gliedmaßen und Füße; gekrümmte separate Visier- und Brustflächen. Subdivision, Solidify, Bevels und geglättete Normalen werden je nach Bauteil eingesetzt.
- Getrennte Collections für Kopf, Visier, Kopfelemente, Torso, Brust, Arme, Hände, Beine, Füße, Gelenke, Lichtakzente und Studio.
- Pro Hand vier segmentierte Finger und ein separat segmentierter Daumen; separate mechanische Verbindungen.
- Drei Frontlinsen, seitliche Kopfringe, Brustflagge mit versetztem nordischem Kreuz, Brust-/Arm-/Bein-/Fußlicht und rückwärtiges perforiertes Feld samt Lichtleiste.
- Sieben angeforderte Hauptmaterialien einschließlich warmweißem Gehäuse, Graphit, schwarzem Visier, Metall, warmen Leuchtflächen und Flaggenfarben. Materialparameter sind vorläufige visuelle Vorschläge.
- Heller Studioboden, drei große Flächenlichter und Weltbeleuchtung, AgX und Cycles-Denoising. Keine künstliche AO-Verstärkung; Schatten entstehen aus der Lichtberechnung.
- Vier orthografische Kameras. Front, Seite und Rücken verwenden eine geringe Abwärtsneigung, um Boden und Kontaktschatten sichtbar zu machen; die Heroansicht zeigt das Produkt von schräg vorn und oben.

## Dateien

- [Archivierte M1-Masterdatei](../blender/models/danskbot_master_m1.blend)
- [Archiviertes M1-Modellierungsskript](../scripts/modeling/build_danskbot_m1_archive.py)
- [Front](../renders/previews/danskbot_front.png)
- [Seite](../renders/previews/danskbot_side.png)
- [Rücken](../renders/previews/danskbot_back.png)
- [Dreiviertelansicht](../renders/previews/danskbot_hero_34.png)
- [Renderprotokoll](../renders/previews/build_m1.log)

## Grenzen und weitere Arbeit

Dies ist eine erste editierbare Annäherung, keine bereits abgenommene Reproduktion. Verdeckte Flächen und mechanische Verbindungen sind Modellierungsvorschläge. Ein Rig, definierte Gelenkgrenzen, detaillierte Innenmechanik, Öffnungsanimationen, Explosionsansichten und Webexporte sind nicht Teil dieses Meilensteins. Die Einzelobjekte besitzen geometrisch zentrierte Ursprünge; für spätere Animationen müssen Gelenkpivots und Bewegungshierarchien gezielt eingerichtet werden.

Nach der visuellen Prüfung und Rückmeldung folgt eine gezielte Formüberarbeitung. Die Website bleibt außerhalb dieses Meilensteins.

## Visuelle Prüfung und Abnahmestatus

Alle vier Kontrollbilder wurden tatsächlich gerendert und visuell mit der Masterreferenz verglichen. In der ersten Prüfung wurden die teilweise verdeckte Visierfläche, die harte Bodenkante sowie fehlende Rückdetails erkannt und korrigiert.

**Noch nicht erfüllt:** Eine vollständig originalgetreue, freigabereife Premiumausarbeitung ist noch nicht erreicht. Hals und Kopfanbindung wirken länger und einfacher als im Sheet. Schulter-, Brust- und Hüftschalen sowie ihre Fugen benötigen präzisere Konturen. Hände und Finger sind vereinfacht und noch nicht so natürlich gebogen wie die Referenz. Die seitlichen Kopfelemente und Sensorfassungen sind stärker als separate Scheiben ausgeprägt. Materialfeinstruktur, Visierreflexionen und Detailübergänge benötigen weitere Abstimmung.

Die Datei und Bilder dienen deshalb der ersten Formprüfung; Meilenstein 1 wird nicht als visuell abgenommen ausgegeben. Vor weiteren Produktionsphasen ist eine gezielte Korrekturrunde auf Basis der Rückmeldung nötig.

## Technische Prüfung

Die erzeugte Masterdatei wurde in einem separaten Blender-Hintergrundprozess erfolgreich wieder geöffnet. Collections für alle geforderten Bauteilgruppen, vier Kameras, Cycles und die sieben geforderten Hauptmaterialien wurden überprüft. Die Renderauflösung beträgt 1350 × 1800 Pixel. Das Prüfprotokoll liegt unter [validation_m1.log](../renders/previews/validation_m1.log).

Abschlussprüfung: Alle vier PNG-Dateien sind vorhanden und besitzen 1350 × 1800 Pixel. Der abschließende Renderlauf endete erfolgreich. Die finale Masterdatei wurde erneut erfolgreich geöffnet. Der helle Studiohintergrund bleibt grauer und die Material-/Lichtwirkung flacher als die Zielreferenz; auch dieses Qualitätskriterium ist noch nicht vollständig erfüllt.
