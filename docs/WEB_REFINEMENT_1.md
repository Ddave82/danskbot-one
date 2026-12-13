# Produktseite · Ausbaurunde 1

13. Dezember 2026. Der Nutzer hat weitere Gestaltung, Renderings und Animationen beauftragt und die Begrüßung im Hero als besonders gelungen hervorgehoben. Die Modellbasis bleibt die Formstudie V6.7.1. Die ursprünglichen Szenen werden nicht überschrieben.

## Bildwirkung und Interaktionen

- Der Hero mit Kopfdrehung und Nicken bleibt der Einstieg. Die Bildverwaltung lädt den Bereich um die aktuelle Pose nach, statt sämtliche Bilder dauerhaft dekodiert zu halten.
- Im Design-Kapitel kommt „I bevægelse / In motion“ hinzu. One hebt den rechten Arm, winkt kurz und senkt ihn wieder. Beim ersten Erreichen läuft die Geste einmal. Schaltfläche und Regler erlauben Wiederholung, Pause und einzelne Posen. Die vier statischen Außenansichten bleiben wählbar.
- Der neue Abschnitt „Hver en kurve. Hver en detalje.“ zeigt drei Nahaufnahmen. Die Galerie lässt sich horizontal verschieben, per Pfeiltasten bedienen oder über die beiden Schaltflächen wechseln. Jedes Bild lässt sich vergrößern.
- Der Produktfilm umfasst 24 Sekunden und erhält fünf Kapitelknöpfe. Die Ganzkörpergeste bildet das letzte Kapitel vor dem Logo.
- Im Footer schaltet „Animationer / Animations“ die Scrollbewegungen ab. Die Auswahl wird lokal gespeichert. Eine vom Betriebssystem angeforderte reduzierte Bewegung bleibt wirksam. Bewusst gestartete Einzelanimationen und Regler bleiben bedienbar.
- Dänische und englische Texte, Bildbeschreibungen und Schaltflächen sind ergänzt.

## Neue Blender-Dateien

| Zweck | Bearbeitbare Szene | Renderausgabe |
| --- | --- | --- |
| Ganzkörpergeste | `blender/animations/danskbot_wave_v1.blend` | 61 WebP-Bilder unter `renders/final/gesture/`, 960 × 1200, maximal 20 Cycles-Samples |
| Brustoberfläche | `blender/scenes/danskbot_surface_shell.blend` | `renders/final/surfaces/shell.png` |
| Lichtkranz | `blender/scenes/danskbot_surface_light.blend` | `renders/final/surfaces/light.png` |
| Hand | `blender/scenes/danskbot_surface_hand.blend` | `renders/final/surfaces/hand.png` |

Die drei Nahaufnahmen werden mit 1700 × 1360 Pixeln, 16 Bit, maximal 88 Cycles-Samples und kontrollierter Tiefenschärfe gerendert. Die Geste nutzt die bestehenden Schulter-, Ellenbogen-, Handgelenk- und Kopfanker. Die zuvor statisch gebundenen Ellenbogenflächen folgen in dieser separaten Szene dem Ellenbogen. Fußsohlen und Brustklappe werden während aller Bilder auf unveränderte Transformationsmatrizen geprüft.

Die Bewegung ist eine illustrative Pose. Antrieb, Gelenkgrenzen, Kollisionsfreiheit und dynamisches Gleichgewicht sind nicht technisch validiert. Eine Gehbewegung ist nicht Teil dieser Ausbaurunde. Die neuen Aufnahmen benötigen eine gestalterische Abnahme.

## Reproduktion

```sh
blender -b --factory-startup --python-exit-code 1 --python scripts/rendering/gesture.py --
blender -b --factory-startup --python-exit-code 1 --python scripts/rendering/details_campaign.py --
PYTHON=.venv/bin/python npm run build
npm test
npm run package
```

Bei der Geste erlaubt `--saved --resume` das Fortsetzen aus der separat gespeicherten Szene. `--draft` erzeugt Kontrollbilder im Vorschauordner. Die Eingabeszenen sind über SHA-256 abgesichert. Der normale Website-Export akzeptiert nur vollständige Bildfolgen und prüft Bildmaße, Kameradaten und Quellen. `--proof` baut eine getrennte Layoutvorschau, die noch durch Kontrollbilder ergänzt werden darf.

## Bildverwaltung und Prüfung

`web/launch/frames.js` begrenzt dekodierte Bilder pro Bildfolge auf 16 bis 24 Einträge. Downloads werden mit drei parallelen Anfragen pro Folge auf den Bereich um die aktuelle Pose begrenzt. Bereits heruntergeladene Dateien können aus dem Browsercache erneut dekodiert werden. Beim Verlassen eines Kapitels wird dessen Bildspeicher freigegeben, sofern der Produktfilm ihn nicht nutzt. Bei verzögerten oder fehlgeschlagenen Bildern bleibt die nächste verfügbare Pose sichtbar. Das liefert keine garantierte Bildrate bei langsamen Netzen.

Fünf automatisierte Prüfungen unter `scripts/testing/frames.test.cjs` behandeln Speicherbegrenzung, schnelles Vor- und Zurückspringen, Freigabe mit laufenden Downloads, Wiederaufnahme und fehlgeschlagene Bilder. Die Oberflächen und Interaktionen werden zusätzlich in der lokalen Browserfassung geprüft.

Die Paketversionen für den Website-Export sind in `package-lock.json` und `scripts/export/requirements.txt` festgehalten. Der Build erstellt außerdem `web/dist/site-manifest.json` mit Dateigrößen und Prüfsummen. `npm run package` prüft sämtliche dort aufgeführten Dateien und erstellt daraus `exports/danskbot-one-website.zip`. Ältere, ungenutzte Bilder im Ausgabeordner gelangen dadurch nicht unbemerkt ins ZIP. Für die fertige Website sind keine Node- oder Python-Pakete nötig. Die private GitHub-Ablage ist keine öffentliche Veröffentlichung der Website.
