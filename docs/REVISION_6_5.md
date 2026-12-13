# Revision 6.5 — Finish nach Material- und Halsfreigabe

## Freigabe und Umfang

24. November 2026. Der Nutzer hat **Material B — Soft Graphite Pearl** gewählt, die **Halsform aus V6.4 bestätigt** und die Beseitigung der verbliebenen Randspalten und Kopfoberflächenfehler beauftragt. Diese Teilfreigabe ist keine pauschale Freigabe des gesamten Modells und kein Nachweis mechanischer Funktionsfähigkeit.

Neuer Master: [`danskbot_master_v6_5.blend`](../blender/models/danskbot_master_v6_5.blend). V6.4 bleibt unverändert und liegt zusätzlich als byteidentisches [`danskbot_master_v6_4_archive.blend`](../blender/models/danskbot_master_v6_4_archive.blend) vor. Der generische `danskbot_master.blend` bleibt auf V6. [Vorher-Nachher-Prüfung](V6_5_VISUAL_REVIEW.html).

## Umgesetzte Änderungen

**Material B ist jetzt aktiv.** Das vorhandene Material `V6_4_Soft_Graphite_Pearl` wurde mit seinen bisherigen Parametern übernommen; der Name bleibt zur Nachvollziehbarkeit erhalten. A bleibt als historische Alternative in der Datei, ist aber nicht mehr die aktive Auswahl. Studio und Farbverwaltung wurden nicht verändert.

**Die weiße Kopfschale wurde geometrisch bereinigt.** Die ursprüngliche Berechnung für die angehobenen Visier-Ecken kehrte lokal die Richtung der Flächenparametrisierung um. Daraus entstanden überlagerte Streifen und die sichtbaren kratzartigen Artefakte an der weißen Flanke. Eine Prüfung der V6.4-Außenfläche fand 3.674 Überschneidungspaare zwischen nicht benachbarten Flächen; das ist eine Paarzahl, keine Zahl von Löchern oder unabhängigen Fehlerstellen.

Die Finish-Korrektur verteilt die betroffenen Stützpunkte monoton neu, glättet die Verteilung und projiziert sie auf die ursprüngliche analytische Kopfoberfläche zurück. Dadurch wird die Schale nicht durch eine andere Kopfform ersetzt. Die Fugenrandpunkte bleiben fest. Der größte gemessene Abstand der neuen äußeren Stützpunkte zur alten triangulierten Oberfläche beträgt **0,030 mm**; das 99. Perzentil liegt bei **0,0175 mm**. Das ist eine stichprobenartige geometrische Vergleichsmessung, keine vollständige CAD-Toleranzanalyse. Größere Verschiebungen einzelner Stützpunktindizes verlaufen entlang der Fläche und dürfen nicht als Änderung der äußeren Kopfkontur interpretiert werden.

**Die Schädelkappe wurde lokal geglättet.** Eine begrenzte Flächenglättung beruhigt den Reflexionsverlauf oberhalb des Sensorbands. Die 224 äußeren Fugenrandpunkte bleiben fest; die Korrektur ist auf maximal **0,45 mm** begrenzt und zur oberen Kuppe hin abgeschwächt. Die separate Abdeckung, ihr geschlossener Wandaufbau und der Abhebeanker bleiben erhalten. Visier und Kamerasensoren wurden nicht verändert.

**Die Hals-Randspalten wurden dunkel hinterlegt.** Die sechs bestehenden Halsbauteile aus V6.4 bleiben in Geometrie, Position und Elternstruktur exakt erhalten. Vier dünne, separate äußere Fugenbauteile ergänzen die bisher zu tief zurückgesetzte Hinterlegung:

| Neues Objekt | Aufgabe |
| --- | --- |
| `V6_5_Base_Seam_Insert` | Dunkler Streifen zwischen unterer Halsverkleidung und Aufnahme |
| `V6_5_Upper_Seam_Insert` | Dunkler Streifen zwischen oberer Halsverkleidung und Kopfanschluss |
| `V6_5_Head_Contact_Insert` | Zurückgesetzte Hinterlegung unmittelbar unter der Kopfschale |
| `V6_5_Upper_Perimeter_Backing` | Schließt den zuvor im Profil sichtbaren hellen Durchblick am äußeren oberen Rand |

Die äußeren Ergänzungen liegen in den vorhandenen Abständen und besitzen geschlossene Innen-, Außen- und Randflächen. Ihre nominellen Wandmaße liegen bei 0,6 bis 1 mm. Kleine Trennabstände bleiben geometrisch bestehen; es wird keine luft- oder wasserdichte Dichtung und kein fertigungstechnisch validierter Aufbau behauptet. Kein Antrieb, keine Elektronik und keine detaillierte Innenmechanik wurden ergänzt.

## Erhaltene Bauteile und Vorbereitung

- Ausgewählte Halsproportionen und Segmentformen aus V6.4 unverändert.
- Kopfposition, Visiergrundform, Sensoren, Ohrelemente und Lichtakzente unverändert.
- Brust, Serviceklappe und alle übrigen Körperbereiche unverändert.
- Kappe weiterhin eigenes Mesh unter `Head_Cover_Lift_Anchor`.
- Dreh-/Neigungsanker und innere Planungsmarkierung aus V6.4 erhalten.
- Keine neuen Keyframes, Armatures oder Animationen. Kein freigegebener Bewegungsbereich; statische Abstände ersetzen keinen Bewegungstest.

## Geometrieprüfung

[Prüfskript](../scripts/modeling/verify_finish_v6_5.py) · [Maschinenlesbares Ergebnis](../renders/previews/validation_v6_5.json).

Der gespeicherte Master wurde in einem unabhängigen Blender-Prozess geöffnet und mit dem V6.4-Archiv verglichen:

- **195 bestehende Mesh-/Kurvenobjekte** außerhalb der beiden bearbeiteten Kopfbauteile sind einschließlich Materialzuordnung und Elternstruktur unverändert. Darin sind sämtliche bisherigen Halsbauteile enthalten.
- Studiolichter und Farbverwaltung unverändert.
- Beide bearbeiteten Kopfbauteile und alle vier neuen Fugenbauteile sind geschlossen, mannigfaltig, konsistent orientiert und besitzen positives Volumen.
- Keine erkannten Selbstüberschneidungen nicht benachbarter Flächen in diesen vollständigen Meshes, einschließlich ihrer Innenflächen.
- Keine erkannten Flächenschnitte dieser Bauteile mit anderen Meshes des Roboters im neutralen Zustand.
- Weiße Außenfläche: 3.674 Überschneidungspaare vorher, **0 nachher**.
- Kappe: keine Selbstüberschneidungen vorher oder nachher; Randkontur erhalten.
- V6.4-Archiv byteidentisch; Material B aktiv.

BVH-Flächenschnittprüfungen sind keine vollständige mechanische oder dynamische Freigabe. Vollständig ineinander eingeschlossene Volumina ohne Flächenschnitt werden dadurch allein nicht ausgeschlossen. Ältere, nicht bearbeitete Körperbauteile werden auf Unverändertheit geprüft, nicht als komplette Ingenieurskonstruktion neu zertifiziert.

## Kontrollbilder und Reproduzierbarkeit

Blender 4.5.2 LTS, Cycles CPU, 128 Samples, Denoising, 16-Bit-RGB-PNG. Sechs neue V6.5-Ansichten: Kopf Dreiviertel, Kopf Seite, Kopf Front, Kappendetail, weiße Kopfflanke und Ganzkörper Dreiviertel. Detailbilder 1800 × 1800 Pixel, Ganzkörper 1350 × 1800 Pixel.

Zwei V6.4-Detailbilder werden zusätzlich mit **demselben Material B, denselben Kameras und denselben Renderparametern** erzeugt. Dadurch lässt sich die geometrische Oberflächenkorrektur beurteilen, ohne sie mit der Materialentscheidung zu vermischen. Der ältere V6.4-Profilvergleich zeigt die damals aktive Variante A und ist entsprechend beschriftet; die dortigen Halsbauteile waren materialgleich.

[Revisionsskript](../scripts/modeling/revise_finish_v6_5.py) · [Ausgabeprüfung](../scripts/rendering/verify_v6_5_outputs.py). Bildbegleitende JSON-Dateien enthalten Modellprüfsumme, Material, Kamera, Auflösung und Samplezahl.

```sh
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 --python scripts/modeling/revise_finish_v6_5.py
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 --python scripts/modeling/verify_finish_v6_5.py
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 --python scripts/modeling/revise_finish_v6_5.py -- --render
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 --python scripts/modeling/revise_finish_v6_5.py -- --render --baseline --views crown_detail,shell_detail
python3 scripts/rendering/verify_v6_5_outputs.py
```

Ohne `--render` wird ausschließlich die V6.5-Arbeitsdatei neu aus dem V6.4-Archiv aufgebaut. `--draft` erzeugt kleinere Zwischenprüfungen, keine Abnahmebilder. Alte Referenzen, Modelle und Renderings bleiben erhalten.

## Abnahmestatus

Material B und die bestehenden Halsproportionen sind vom Nutzer bestätigt. Das neue Oberflächenfinish bleibt zur visuellen Beurteilung offen. Die Korrektur beseitigt die diagnostizierten Flächenüberlagerungen; sie ist keine Behauptung vollständiger Übereinstimmung des gesamten Roboters mit dem Design-Sheet. Nach V6.5 stoppen. Keine Innenmechanik, Elektronik, Öffnungsanimation oder weitere Revision ohne neuen Auftrag.
