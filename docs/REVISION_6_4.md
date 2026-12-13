# Revision 6.4 — Kappenmaterial und Halsgestaltung

## Stand und Umfang

14.–15. November 2026. Kontrollstand auf Basis von V6.3, **keine visuelle Freigabe**. Die Revision betrifft ausschließlich das Material der Schädelabdeckung, die äußere Halsstruktur und ihre unmittelbaren Anschlüsse. Das Design-Sheet und die ergänzende Kopf-Nahansicht bleiben verbindlich; sie sind keine maßhaltigen Konstruktionszeichnungen.

- Neuer Modellstand: [`blender/models/danskbot_master_v6_4.blend`](../blender/models/danskbot_master_v6_4.blend).
- Unverändertes, byteidentisches Archiv: [`danskbot_master_v6_3_archive.blend`](../blender/models/danskbot_master_v6_3_archive.blend).
- [Material- und Revisionsvergleich](V6_4_VISUAL_REVIEW.html).
- Der generische `danskbot_master.blend` bleibt auf V6.

## Zwei Materialvorschläge

Beide Materialien sind in der Blender-Datei gespeichert und durch Fake User vor dem Entfernen unbenutzter Daten geschützt. **A ist ausschließlich für die Dateivorschau aktiv; keine endgültige Materialwahl wurde getroffen.** Die übrigen Kontrollansichten verwenden ebenfalls A. B wird mit exakt derselben Dreiviertelkamera, Beleuchtung und Farbverwaltung wie A gezeigt.

| Parameter | A — Warm Titanium Grey | B — Soft Graphite Pearl |
| --- | --- | --- |
| Blender-Material | `V6_4_Warm_Titanium_Grey` | `V6_4_Soft_Graphite_Pearl` |
| Base Color, lineares RGB | 0,055 / 0,049 / 0,040 | 0,014 / 0,014 / 0,012 |
| Roughness | 0,46 | 0,44 |
| Metallic | 0,04 | 0,06 |
| IOR / Specular IOR Level | 1,45 / 0,22 | 1,45 / 0,22 |
| Coat Weight / Coat Roughness | 0,025 / 0,42 | 0,06 / 0,42 |

A ist ein wärmeres, helleres, satiniertes Grau. B ist dunkler mit einer sehr zurückhaltenden zusätzlichen Beschichtung. „Pearl“ bezeichnet hier die vorgeschlagene visuelle Wirkung, keinen physikalisch validierten Perlmuttlack oder Interferenzaufbau. Keine sichtbaren Metallflocken, keine zufällige Fleckentextur oder geometrieverändernde Displacement-Textur. Der gegenüber V6.3 geringere Metallanteil, die höhere Rauheit und die gedämpfte Spiegelkomponente verringern den silbermetallischen Eindruck. Die separate Kappenkontur und Gehäusefuge bleiben geometrisch unverändert.

## Hals und Anschlüsse

Der bisherige zusammenhängende Halskörper und zwei aufliegende Fugen-Kurven wurden durch sechs geschlossene äußere Bauteile ersetzt. Die gemeinsame, interpolierte Querschnittsform verbreitert sich zum Oberkörper, verjüngt sich im mittleren Bereich und weitet sich kontrolliert zum Kopfanschluss. Die geschwungene Segmentgrenze steigt seitlich an, anstatt mehrere gleichmäßige Zylinderringe zu stapeln.

| Objekt | Aufgabe im äußeren Konzept |
| --- | --- |
| `V6_4_Neck_Base_Socket` | Niedrige Halsaufnahme, an die vorhandene obere Rückenschale angepasst |
| `V6_4_Neck_Lower_Shroud` | Breitere untere Verkleidung mit seitlich ansteigender Oberkante |
| `V6_4_Neck_Upper_Front` | Separates vorderes Halssegment |
| `V6_4_Neck_Upper_Rear` | Zusammenhängende seitliche/hintere obere Verkleidung |
| `V6_4_Neck_Recessed_Seam_Back` | Zurückgesetzte äußere Fugenabdeckung gegen Durchsicht; keine Innenmechanik |
| `V6_4_Head_Seat` | Schmaler, zurückgesetzter Anschluss unter der weißen Kopfschale |

Die Seitenprüfung zeigte zunächst helle Durchblicke durch die Segmentabstände. Eine zurückgesetzte, dunkelgraphitfarbene äußere Fugenabdeckung hinterlegt den überwiegenden Teil dieser Abstände; sie ist kein Antrieb oder mechanisches Innenleben. Ihr nomineller radialer Wandaufbau beträgt 1 mm.

Die obere Anschlusskontur wird mit Strahlabfragen aus der tatsächlichen Unterseite der vorhandenen Kopfschale abgeleitet. Die Unterkante der Halsaufnahme folgt entsprechend der vorhandenen Oberkörperfläche. Dadurch musste weder die Kopfschale noch die Brust verändert werden. Die Schalen besitzen explizite Innen-, Außen- und Randflächen; nomineller radialer Wandaufbau 2 mm, am oberen Anschluss 3 mm. Das sind Modellierungsparameter, keine nachgewiesenen Fertigungswandstärken. Kleine winkelbegrenzte 0,25-mm-Fasen beruhigen die Segmentkanten. Die geschwungene Hauptfuge hat nominell 0,8 mm Abstand; die seitlichen Trennungen ungefähr 0,6 mm. Der Anschluss zum Kopf ist leicht zurückgesetzt und besitzt einen kleinen statischen Abstand.

**Kopfhöhe und Gesamtproportionen bleiben unverändert.** Die kompaktere Wirkung entsteht aus der Silhouette, der verbreiterten Aufnahme und der Segmentierung; der Abstand zwischen Kopf und Brust wurde nicht durch Verschieben des Kopfes verkürzt. Die dunkle Verbindung bleibt sichtbar. Ob die visuelle Kompaktheit gegenüber der Referenz ausreichend ist, benötigt die Abnahme.

## Vorbereitung für Bewegung und Abdeckung

```text
V6_4_Neck_Base_Anchor
├── Halsaufnahme, untere Verkleidung und Fugenabdeckung
└── V6_4_Head_Yaw_Anchor
    ├── obere vordere/hintere Halsverkleidung
    └── V6_4_Head_Tilt_Anchor
        ├── oberer Kopfanschluss
        ├── vorhandene Kopf-, Visier-, Sensor- und Ohrbauteile
        ├── Head_Internal_Keepout_Concept
        └── Head_Cover_Lift_Anchor
            └── Head_Crown
```

Die Hierarchie wurde unter Erhalt der Weltpositionen eingerichtet. Drehung um Z und Neigung um X sind vorbereitete Transformationsrichtungen, keine freigegebenen Bewegungsbereiche. Keine Armature, Antriebe, Keyframes oder Öffnungsanimation. Die statischen Fugen sind kein Nachweis, dass ein späterer größerer Dreh-/Neigungswinkel ohne Kollision funktioniert. Die mittlere Segmentierung ist als äußere Verkleidung modelliert; konkrete Lager, Dichtungen und innere Lastpfade bleiben offen.

Die aus V6.3 übernommene Kappe bleibt ein eigenständiges Mesh mit unverändertem nominellen 1,5-mm-Wandaufbau und separatem Abhebeanker. Das in V6.3 geplante vertikale Abheben bleibt erhalten. Die neue Elternhierarchie ist in Neutralstellung identisch ausgerichtet; bei geneigtem Kopf wäre zwischen lokaler und weltweiter Hubrichtung zu unterscheiden. Die vorhandene innere Planungszone bleibt erhalten, ohne Elektronik oder neue Innenmechanik. Eine kontinuierliche Öffnungsbahn und tatsächlich nutzbarer Einbauraum sind weiterhin nicht validiert.

## Technische Prüfung

Der Master wurde in einem separaten Blender-Prozess geöffnet und gegen das V6.3-Archiv geprüft. [Maschinenlesbarer Prüfbericht](../renders/previews/validation_v6_4.json), [Prüfskript](../scripts/modeling/verify_head_neck_v6_4.py).

- 191 bestehende Mesh-/Kurvenobjekte außerhalb des alten Halses geprüft. Topologie und Materialzuordnungen bleiben erhalten, ausgenommen das ausdrücklich geänderte Kappenmaterial. Größte Weltkoordinatenabweichung durch die neue Elternhierarchie: rund 0,000015 mm, also numerische Rundung.
- Visier, Kameras, Ohrbauteile und Leuchtringe sowie Brust/Serviceklappe und sämtliche übrigen Körperbereiche unverändert.
- Studiolichter und Farbverwaltung im Vergleich unverändert.
- Alle sechs neuen Halsbauteile und die Kappe: keine offenen oder nicht-mannigfaltigen Kanten, konsistente Flächenorientierung, positives geschlossenes Volumen nach Auswertung der Modifikatoren.
- Keine Flächenschnitte der neuen Halsbauteile untereinander oder mit den übrigen Meshes des Roboters im neutralen Zustand. Der erste Entwurf hatte Überschneidungen an Kopf und Halsaufnahme; die anschließende Flächenanpassung beseitigt diese im geprüften Stand.
- Kappenanker und neue Elternhierarchie geprüft; beide Materialvorschläge vorhanden, A aktiv.
- V6.3-Archiv byteidentisch. Die 67 bereits im V6.2-Eingangsmanifest erfassten älteren Dateien sind unverändert.

Die Prüfung ist keine fertigungstechnische oder dynamische Kollisionsfreigabe. BVH-Flächenschnitte erfassen keine vollständig eingeschlossenen Volumina ohne Flächenschnitt; die Halsbauteile wurden zusätzlich visuell in den Detailansichten kontrolliert. Eine vollständige CAD-Toleranzanalyse oder Selbstschnittprüfung sämtlicher alter Körperbauteile ist nicht Bestandteil dieser Revision.

## Renderings und Reproduzierbarkeit

Blender 4.5.2 LTS, Cycles auf CPU, 128 Samples mit Denoising, 16-Bit-RGB-PNG. Detailansichten 1800 × 1800 Pixel; Ganzkörper 1350 × 1800 Pixel. Das vorhandene helle Studio und seine Lichtpositionen bleiben erhalten. Der Boden ist wie in V6.3 nur in der Ganzkörperansicht sichtbar. Es handelt sich um hochauflösende Kontrollbilder, keine freigegebenen Marketingbilder.

Kontrollsatz: sieben V6.4-Bilder (A/B Kopf-Dreiviertel, Kopf Seite, Kopf Front, Kopf-Hals-Detail, Hals-Brust-Detail, Ganzkörper-Dreiviertel) und drei neu gerenderte V6.3-Vergleichsbilder (Kopf-Dreiviertel, Kopf Seite, Hals-Brust-Detail) mit jeweils identischen Kameras und Lichteinstellungen. Für jedes endgültige V6.4-Bild wird eine JSON-Datei mit Modellprüfsumme, Materialvariante, Kamera, Auflösung und Samplezahl gespeichert. Die Ausgabeprüfung verhindert dadurch die versehentliche Auslieferung eines älteren Zwischenstands. Der Bildausschnitt zeigt mehr Hals als die früheren V6.3-Kopfaufnahmen; deshalb werden die Vergleichsbilder neu erzeugt.

[Revisions- und Rendering-Skript](../scripts/modeling/revise_head_neck_v6_4.py), [Ausgabeprüfung](../scripts/rendering/verify_v6_4_outputs.py).

```sh
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 --python scripts/modeling/revise_head_neck_v6_4.py
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 --python scripts/modeling/revise_head_neck_v6_4.py -- --render --variant A
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 --python scripts/modeling/revise_head_neck_v6_4.py -- --render --variant B --views head_34
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 --python scripts/modeling/revise_head_neck_v6_4.py -- --render --baseline --views head_34,head_side,neck_chest_detail
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 --python scripts/modeling/verify_head_neck_v6_4.py
python3 scripts/rendering/verify_v6_4_outputs.py
```

Ohne `--render` baut das Skript V6.4 aus dem unveränderten V6.3-Archiv neu auf und ersetzt ausschließlich die V6.4-Arbeitsdatei. `--draft` erzeugt kleinere Vorprüfungen; diese sind keine Abnahmebilder. Archivdateien werden niemals ersetzt, ein abweichendes V6.3-Archiv führt zum Abbruch.

## Visuelle Bewertung und offene Entscheidungen

Die geschwungene Segmentierung und abgestufte Aufnahme greifen die äußere Halsgestaltung der Kopf-Nahansicht auf. Der Hals ist deutlich differenzierter als das bisherige Rohr. Die untere Aufnahme wirkt stärker aufgeweitet als die schmale Verbindung in der Nahreferenz und benötigt deshalb eine eigene Proportionsbeurteilung. Die genaue Segmentform und ihre unsichtbare Rückseite sind aus dem Bild abgeleitete Modellierungsannahmen und keine belegte mechanische Konstruktion.

Im strengen Seitenprofil bleiben an den Silhouettenenden der zurückgesetzten Fugen kleine helle Randspalten sichtbar. Die Hauptfugen sind dunkel hinterlegt; die äußeren Freistellungen sind jedoch keine vollständig geschlossene Dichtungskonstruktion. Ihre Breite und Wirkung bleiben ein ausdrücklicher visueller Abnahmepunkt.

Die Kopfform wurde absichtlich nicht neu gestaltet. Die aus V6.3 bekannten kleinen Unruhen oberhalb des Sensorbands und an der weißen Visierflanke bleiben geometrisch vorhanden; weichere Reflexe können sie dämpfen, beheben aber keine Topologieabweichung. Auch die seitlichen Kopfelemente und die Visierkontur entsprechen weiterhin dem bestehenden Kontrollstand. **Keine vollständige Designübereinstimmung behauptet.**

Die Frontansicht zeigt A unter dem unveränderten Studiolicht sehr hell, stellenweise nahe am Weiß der Kopfschale und am Hintergrund. Die dunkle Trennfuge bleibt erkennbar; ob die Materialunterscheidung insgesamt ausreichend ist, muss visuell entschieden werden. Die Dreiviertelansicht trennt A und B deutlicher.

Zur visuellen Entscheidung stehen Material A oder B, ausreichende Erkennbarkeit der Kappenfuge, Halsbreite und Kompaktheit, geschwungene Segmentgrenzen sowie oberer und unterer Anschluss. Nach V6.4 stoppen. Keine Innenmechanik, Brustelektronik, Explosionsanimation oder weitere Revision ohne neuen Auftrag.

## Abschlussprüfung am 24. November 2026

Das zuletzt unterbrochene Ganzkörper-Rendering wurde aus dem unveränderten, bereits geprüften V6.4-Master fertiggestellt. Alle sieben V6.4-Kontrollbilder und drei V6.3-Vergleichsbilder sind tatsächlich vorhanden. Die Ausgabeprüfung bestätigt vollständige 16-Bit-RGB-PNGs einschließlich Chunk-Prüfsummen und Bilddaten, korrekte Auflösungen, übereinstimmende Kamera-/Sampleparameter der Materialpaarung und die Zuordnung sämtlicher V6.4-Bilder zur aktuellen Modellprüfsumme. 84 Einträge der beiden Eingangsmanifeste, das byteidentische V6.3-Archiv und die lokalen Links der Vergleichsseite wurden geprüft. Ergebnis: [Ausgabeprüfung](../renders/previews/validation_v6_4_outputs.json).

Kopf-, Seiten-, Front- und Anschlussbilder sowie die abschließende Ganzkörperansicht wurden visuell kontrolliert. Die Gesamtansicht zeigt keine unerwartete Verschiebung des Kopfes oder der geschützten Körperbereiche; die breitere Halsaufnahme bleibt auch im Gesamtbild erkennbar. Kleine helle Randspalten im strengen Profil, die sehr helle Frontwirkung von Material A und die bestehenden Formunruhen am Kopf bleiben ausdrücklich offen. Verkleinerte QA-Kopien dienen nur der Sichtprüfung; die Vergleichsseite verwendet die originalen Cycles-Dateien. Die lokalen HTML-Verweise wurden geprüft, eine Browser-Layoutprüfung wurde nicht durchgeführt.

**V6.4 ist als Kontrollstand abgeschlossen, nicht visuell freigegeben.** Keine endgültige Materialwahl; A bleibt ausschließlich Vorschau. Keine Innenmechanik, Elektronik oder Animation ergänzt. Weitere Arbeit erst nach visueller Beurteilung und neuem Auftrag.
