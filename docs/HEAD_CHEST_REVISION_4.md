# Revision 4 — Kopf, Brustwölbung und Serviceklappe

## Grundlage

Am 8. November 2026 konkretisierte der Nutzer die Kopfform durch eine [Nahansicht](../assets/reference/danskbot_head_detail.png) aus der bestehenden Masterreferenz. Zusätzlich wurden eine sichtbare Serviceklappe und eine stärker gewölbte Brust verlangt. Die vollständige [Masterreferenz](../assets/reference/danskbot_design_sheet.png) bleibt verbindlich; Front, Seite und Rücken werden gemeinsam berücksichtigt.

## Änderungen

- Kopf mit breiter, konvexer Visierfläche, gerundeter dunkler Schädelkappe und einer nach hinten ansteigenden Kieferunterkante neu aufgebaut. Schale, Kappe und Visier verwenden gemeinsame Randpositionen und Flächennormalen.
- Drei kleine Linsen in einem gewölbten dunklen Sensorband an der Stirn, umlaufende warme Leuchtringe und seitliche Gehäuseelemente ergänzt beziehungsweise neu geformt.
- Dunklen Hals mit Segmentfugen ausgearbeitet.
- Oberkörper mit einer deutlicher nach vorne gewölbten oberen Brust und einem weicheren Übergang zur Taille neu aufgebaut.
- Obere Brustschale als separates Bauteil `Chest_Service_Hatch` mit Wandstärke und schmaler umlaufender dunkler Trennfuge angelegt. Die Flagge folgt der gewölbten Oberfläche und ist dem Deckel untergeordnet.
- Lichtlinien und Rückenperforation auf die neue Brust-/Rückenschale gesetzt. Arme, Hände, Beine und Füße werden aus dem V3-Master übernommen.

Die Klappe wird zunächst geschlossen gezeigt. Scharnier, Innenausbau, Öffnungsbahn, Dichtungstechnik und tatsächliche Funktion sind **offen**; eine technische Funktionsfähigkeit wird nicht behauptet. Flächenmaße, Fugenbreite und Materialparameter sind Modellierungsableitungen, keine freigegebenen Fertigungsdaten. Die visuelle Freigabe der Revision steht aus.

## Dateien und Reproduktion

- [Aktueller Master](../blender/models/danskbot_master.blend)
- [Unveränderte Ausgangsbasis V3](../blender/models/danskbot_master_v3.blend)
- [Revisionsskript](../scripts/modeling/revise_head_chest_v4.py)
- [Renderprotokoll](../renders/previews/build_v4.log)

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup \
  --python-exit-code 1 --python scripts/modeling/revise_head_chest_v4.py -- \
  --views head_34,head_front,head_side,head_back,bust,chest_side \
  --resolution 1400 --samples 64
```

Das Skript startet immer von der archivierten V3-Datei und ersetzt den aktuellen Master sowie die genannten Kontrollbilder. Es verändert die archivierte Ausgangsdatei nicht. `build_danskbot_base.py` beschreibt weiterhin den historischen V3-Aufbau; für den aktuellen Stand das oben genannte Revisionsskript verwenden. Die bisherigen V3-Renderings, die Winkszene und die Produktionsstudie sind ältere Vergleichsstände und zeigen diese Änderungen noch nicht.

## Kontrollbilder

- [Kopf in Dreiviertelansicht](../renders/previews/danskbot_v4_head_34.png)
- [Kopf von vorne](../renders/previews/danskbot_v4_head_front.png)
- [Kopf von der Seite](../renders/previews/danskbot_v4_head_side.png)
- [Kopf von hinten](../renders/previews/danskbot_v4_head_back.png)
- [Oberkörper mit Serviceklappe](../renders/previews/danskbot_v4_bust.png)
- [Brustwölbung im Profil](../renders/previews/danskbot_v4_chest_side.png)

## Abschlussprüfung

Alle sechs Ansichten wurden mit Blender 4.5.2 LTS und Cycles bei 64 Samples in 1400 × 1400 Pixeln erzeugt und visuell geprüft. Der Master wurde erneut geöffnet. Die Prüfung bestätigt 74 unveränderte Gliedmaßen-Meshes, eine separate Brustklappe mit Wandstärke und zugeordneter Flagge sowie eine um etwa 0,035 m weiter nach vorne gewölbte Brustfläche im konzeptionellen Modellmaßstab. Die hintere Kieferunterkante liegt etwa 0,030 m höher als die vordere Kinnpartie.

Diese Prüfung bestätigt die ausgeführten Änderungen, keine exakte Übereinstimmung mit sämtlichen Referenzdetails und keine Produktionsfreigabe. Insbesondere die Gestaltung der seitlichen Kopfanschlüsse, die Sensorintegration und die Materialreflexionen bleiben Gegenstand des visuellen Abgleichs; die älteren Schulter- und Armschalen besitzen weiterhin sichtbare Oberflächenunregelmäßigkeiten.

[Prüfskript](../scripts/modeling/verify_revision_4.py) · [Prüfergebnis](../renders/previews/validation_v4.json)
