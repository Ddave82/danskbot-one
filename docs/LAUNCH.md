# DanskBot One · Produktpräsentation

Lokale Fassung vom 13. Dezember 2026 auf Basis der [Formstudie V6.7.1](REVISION_6_7.md). Das [Design-Sheet](../assets/reference/danskbot_design_sheet.png) bleibt die gestalterische Vorgabe. Die Visualisierung ist zur Durchsicht vorgesehen. Das Studio hat damit keine Funktion oder mechanische Konstruktion bestätigt.

## Aufrufen und bedienen

Im Projektordner den lokalen Server starten, sofern er noch nicht läuft.

```sh
python3 -m http.server 4173 --bind 127.0.0.1 --directory web/dist
```

- [Dänisch](http://127.0.0.1:4173/) ist der Standard. [Englisch](http://127.0.0.1:4173/?lang=en) setzt die Sprache über die URL. Das Produktblatt wechselt mit der Sprache.
- Der Einstieg bietet drei Ansichten. Beim Scrollen oder über „Mød One“ dreht One den Kopf zur Kamera und nickt. „Se igen“ wiederholt die Bewegung. Bei reduzierter Bewegung führt der Einstieg direkt zum Wohnraum. „Se filmen“ startet eine stumme, 24 Sekunden lange Präsentation mit Pause und Zeitleiste. Sie entsteht im Browser aus denselben Bildern wie die Seite. Fünf Kapitelknöpfe erlauben direkte Sprünge. Die [Ausbaurunde 1](WEB_REFINEMENT_1.md) ergänzt die Ganzkörpergeste und drei Materialaufnahmen. Es gibt keine separate Videodatei.
- [Wohnraum](http://127.0.0.1:4173/#hjem) und [Design](http://127.0.0.1:4173/#design) verbinden ein mögliches Alltagsszenario mit vier Außenansichten. Die Ganzkörperansicht lässt sich auch per Wischgeste wechseln.
- [Kamerafahrt](http://127.0.0.1:4173/#profil) zeigt 45 gerenderte Positionen. Scrollen oder den Regler mit Maus, Touch oder Pfeiltasten bewegen.
- [Geschlossen](http://127.0.0.1:4173/#indeni), [Milchglas](http://127.0.0.1:4173/#roentgen) und [Schnitt](http://127.0.0.1:4173/#bundkort) lassen sich durch Scrollen oder über die drei Schaltflächen wählen. Das Bild lässt sich vergrößern. Ein weiterer Klick oder die Plustaste zoomt hinein. Escape schließt das Fenster.
- Bei reduzierter Bewegung oder unzureichender Fensterhöhe entfallen die feststehenden Scrollstrecken. Regler und Schaltflächen bleiben nutzbar.
- [Produktblatt](http://127.0.0.1:4173/#produktark) ist der Abschluss des Verkaufskonzepts. Preise, Vorbestellungen, Kundenkonten und Kontaktdatenerfassung sind nicht eingerichtet. Das Produkt ist fiktiv.

## Bildquellen

Die geschlossene [Studioszene](../blender/scenes/danskbot_studio_v6_7_1.blend) und die frühere Schnittstudie bleiben erhalten. Die Kameras befinden sich am Visier. Die neue [Innenszene](../blender/scenes/danskbot_inside_v6_7_1.blend) ersetzt die optischen Bauteile im Brustbereich durch ein konzeptionelles Anschlussmodul und eine Platine. Bei Frame 1 ist die Schale geschlossen. Frame 2 zeigt eine für die Illustration transparente Schale mit gestreuten Rändern, Glanzlichtern und einer blauen Lichtlinie. Frame 3 zeigt die angehobene Klappe mit zusätzlichem Schnitt in der Front und seitlich versetztem Kühlkörper. In der Innenszene wechseln die drei Zustände per Sichtbarkeit. Eine zusätzliche Sequenz bewegt die Kühlbaugruppe im geöffneten Zustand vorwärts und dann seitlich. Die Webseite legt sie mit weichen Masken übereinander. Das ist keine simulierte Scharnierbewegung und kein Röntgenmodus des Produkts.

| Szene | Ergebnis | Auflösung | Obergrenze für Cycles-Samples |
| --- | --- | --- | --- |
| [Launch](../blender/scenes/danskbot_campaign_launch.blend) | [Titelmotiv](../renders/final/campaign/launch.png) mit Alpha | 2048 × 2048 | 84 |
| [Home](../blender/scenes/danskbot_campaign_home.blend) | [Küche](../renders/final/campaign/home.png) mit Tageslicht und Tiefenschärfe | 2560 × 1440 | 100 |
| [Begrüßung](../blender/animations/danskbot_greeting.blend) | 49 Bilder mit Alpha, Drehung und Nicken bei fester Kamera | 1200 × 1200 | 16 |
| [Kühlkörper](../blender/animations/danskbot_cooling.blend) | 29 Ausschnitte der offenen Ansicht mit bewegtem Kühlkörper | 825 × 450 | 18 |
| [Orbit](../blender/scenes/danskbot_campaign_orbit.blend) | 45 WebP-Einzelbilder in `renders/final/campaign/` | 960 × 960 | 13 |
| [Inside](../blender/scenes/danskbot_inside_v6_7_1.blend) | [Schale](../renders/final/inside/danskbot_shell.png), [Milchglas](../renders/final/inside/danskbot_xray.png), [Platine](../renders/final/inside/danskbot_board.png) | 1500 × 1800 | 96 |

Die Standbilder sind 16-Bit-PNGs. Die Bildfolge nutzt adaptive Abtastung und Denoising pro Einzelbild. Auf kleinen Bildschirmen lädt die Seite eine abgeleitete 640-Pixel-Fassung. Die Küchenansicht zeigt die Figur in einem gestalteten Raum. Das Abräumen ist im Text als Beispielidee formuliert, ohne nachgewiesene Fähigkeit.

## Neu erzeugen

Aus dem Projektverzeichnis mit Blender 4.5 ausführen. Die Blender-Aufrufe sind nur für neue Renderings nötig. `--save` schreibt die separaten Studioszenen und zugehörigen Renderings erneut. Vor Änderungen einen eigenen Versionsnamen wählen. Für die Innenansicht aus der gespeicherten Szene `--saved` anstelle von `--save` verwenden. Die Skripte prüfen vor und nach dem Rendern die Prüfsummen ihrer Eingabedateien.

```sh
blender -b --factory-startup --python-exit-code 1 --python scripts/rendering/inside_v6_7_1.py -- --save
blender -b --factory-startup --python-exit-code 1 --python scripts/rendering/campaign.py -- --views orbit,launch,home --save
blender -b --factory-startup --python-exit-code 1 --python scripts/rendering/greeting.py --
blender -b --factory-startup --python-exit-code 1 --python scripts/rendering/cooling.py --
node scripts/export/build_launch.cjs
```

Für die Reproduktion aus den bereits gesicherten Szenen nur die letzten beiden Blender-Aufrufe nutzen. Die Skripte prüfen die archivierten Eingabestände per SHA-256. Eine neu gespeicherte Blender-Szene bekommt eine neue Prüfsumme und muss vor deren Übernahme visuell abgeglichen werden.

Der Export braucht Node.js mit `sharp` und Python 3 mit `reportlab`, `pypdf`, `pypdfium2` und `Pillow`. Falls nötig über `NODE_PATH` die Node-Module und über `PYTHON` den Interpreter auswählen. Er kontrolliert die SHA-256-Werte der Bilder, die Ausgabemaße, die Kameradaten der Innenansichten und die lokalen Navigationsziele. Die fertigen Bilder, PDF-Dokumente und Dateien aus [web/launch](../web/launch) werden nach lokaler Prüfung nach [web/dist](../web/dist) kopiert. Für den Betrieb genügen statische Dateien ohne externe Skripte.

`--proof` baut für die Layoutprüfung eine getrennte Ansicht unter `web/dist/review/` auf, in der unfertige Kampagnenmotive durch ihre Blender-Vorschau ersetzt werden dürfen. Die normale Ausgabe akzeptiert nur vollständige Kampagnenbilder. Zu früheren Versionen gehören `web/v6_7` und `publish_preview_v6_7.py`. Der frühere Export schreibt in dasselbe Ausgabeziel und würde die alte Website wiederherstellen.

Offen bleiben die gestalterische Abnahme, die technische Validierung der Innenaufteilung und das öffentliche Hosting.

