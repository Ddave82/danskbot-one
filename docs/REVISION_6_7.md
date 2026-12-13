# V6.7.1 · Form- und Farbstudie

12. Dezember 2026. **Visuelle Freigabe offen.** Ausgangspunkt ist die [V6.6-Studioszene](../blender/scenes/danskbot_studio_v6_6.blend) mit den in V6.6 angepassten Schultern und Brustlichtleisten. Verbindlich bleiben [Design-Sheet](../assets/reference/danskbot_design_sheet.png) und [Kopfausschnitt](../assets/reference/danskbot_head_detail.png).

## Arbeitsstand

- [Geschlossener Master](../blender/models/danskbot_master_v6_7_1.blend), [Studio](../blender/scenes/danskbot_studio_v6_7_1.blend), [Sicherung](../blender/archive/v6_7_1/).
- [Geöffnete Konzeptansicht](../blender/scenes/danskbot_cutaway_v6_7_1.blend). Zusätzlich zur angehobenen Serviceklappe ist ein Abschnitt der unteren Frontschale ausgespart. Die sichtbaren Module sind illustrative Platzhalter. Weder Klappenbewegung noch Einbauräume sind mechanisch validiert.
- Die ältere V6.7 ist ein Zwischenstand. Beide Knieschalen hatten an den gerundeten Rändern Selbstüberschneidungen. V6.7.1 verwendet eine gleichmäßig nach innen versetzte Rückwand. Der generische Master bleibt unverändert.

## Gestaltung und Grenzen

Die neue gemeinsame B-Spline-Fläche führt von der schmaleren Kinnpartie über das gewölbte Visier bis zur separaten Kappe. Die untere Visierkante läuft gerundet in die Flanken. Das Sensorband folgt der Stirnkurve. Die drei Optiken haben eigene Fassungen, Irisringe und gewölbte Deckflächen. Die Ohrflansche folgen der neu berechneten Außenhaut.

Das Gehäuse ist als sehr helles warmes Grau angelegt. Der lineare Grundfarbwert beträgt (0,445 / 0,426 / 0,407). Die satinierte Oberfläche variiert leicht in der Rauheit. Material B „Soft Graphite Pearl“ und die Halsgeometrie blieben erhalten. Reflexionsflächen und Lichtführung ändern den wahrgenommenen Kontrast.

Schulterlager, Übergänge zum Oberarm, Armwinkel und Handstellung wurden angepasst. Die Knieachse liegt im Modell 34 mm höher. Oberschenkel und Schienbeine folgen dem neuen Verlauf. Die Knieschale zieht sich zum Schienbein, seitlich bleibt die dunkle Achse mit Metallring sichtbar. Der Stand ist breiter, die Füße drehen leicht auswärts. Im Hero dreht sich der Kopf zusätzlich um 9 Grad, der rechte Ellenbogen ist etwas stärker gebeugt.

Gegenüber dem Sheet bleiben insbesondere der schmale Hals, die Schulterkontur, der Hüftbereich, Handformen und die seitliche Knieabdeckung zu beurteilen. Die Studioreflexe und der Kontrast der Kappe hängen vom Blickwinkel ab. Die [Geometrieprüfung](../renders/previews/validation_v6_7_1.json) vergleicht 200 Kontrollnetze in Master und Studio und prüft 16 ausgewählte Bauteile auf fehlerhafte Kanten, Volumen und Selbstüberschneidungen. Sie ersetzt keine Kollisionsprüfung zwischen allen Bauteilen oder in Bewegung.

## Reproduktion mit Blender 4.5.2

Vor erneuter Ausgabe vorhandene Ergebnisse sichern. Aus dem Projektverzeichnis ausführen.

```sh
blender -b --factory-startup --python-exit-code 1 -P scripts/modeling/refine_v6_7.py -- --save --views knee,knee_side,knee_back,front,side,back,face,profile,portrait --size 960 --samples 24 --folder v6_7_1
blender -b --factory-startup --python-exit-code 1 -P scripts/modeling/refine_v6_7.py -- --saved --views hero --size 1680 --samples 96 --folder v6_7_1
blender -b --factory-startup --python-exit-code 1 -P scripts/modeling/refine_v6_7.py -- --saved --views head --size 1680 --samples 112 --folder v6_7
blender -b --factory-startup --python-exit-code 1 -P scripts/modeling/verify_v6_7.py
blender -b --factory-startup --python-exit-code 1 -P scripts/rendering/open_study_v6_7.py -- --final
python3 scripts/export/publish_preview_v6_7.py
```

[Die Kopfaufnahme](../renders/previews/v6_7/danskbot_v6_7_head.png) stammt aus V6.7 vor der Änderung an den Knien. [Ganzkörper, Kontrollansichten und Schnittbild](../renders/previews/v6_7_1/) stammen aus V6.7.1. Die Angabe der Samples ist der Höchstwert bei adaptiver Abtastung. Der lokale Webexport setzt macOS mit sips und Node.js voraus.
