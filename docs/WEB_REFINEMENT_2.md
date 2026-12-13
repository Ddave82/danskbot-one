# Ausbaurunde 2 · Hände, Groove und kompakte Details

13. Dezember 2026. Der Nutzer beauftragt eine textile Handvariante, eine kleine Tanzbewegung mit tiefen Armen und eine weniger klobige Detailpräsentation. Die bestehende Inszenierung des Innenlebens soll erhalten bleiben. Das Kontingentbudget für diese Runde beträgt höchstens 20 Prozentpunkte.

## Handvariante

`scripts/modeling/hands_textile.py` erzeugt eine separate Studie mit schmaleren, unterschiedlich langen Fingern, einem gegenübergestellten Daumen, einer gewebten Graphitoberfläche, Silikonflächen und kleinen metallischen Verstärkungen auf den Fingerrücken. Nähte und fein dosiertes Bump-Shading machen das Gewebe sichtbar. Finger und Daumen bleiben separate Bauteile.

Die Variante ist in der neuen Tanzszene und der neuen Hand-Nahaufnahme aktiv. Ältere Außenansichten, Archivdateien und die Referenz bleiben unverändert. Eine generelle Umstellung aller früheren Renderings ist damit noch nicht erfolgt. Die textile Gestaltung ist ein vom Nutzer gewünschter Vorschlag und benötigt visuelle Abnahme. Das feinmotorische Erscheinungsbild belegt keine tatsächliche Greifpräzision. Eine mechanische Konstruktion oder Fingersteuerung ist nicht validiert.

## Bewegung

`scripts/rendering/dance_textile.py` erzeugt 49 Bilder einer geschlossenen Bewegungsfolge. Der Oberkörper dreht leicht im Rhythmus, der Kopf nickt und die tief gehaltenen Arme schwingen mit. Fußsohlen und Knieschalen werden auf feste Transformationsmatrizen geprüft. Der Tanz ersetzt das Winken im Design-Kapitel und im Produktfilm. Die zuvor gelieferte Winke-Studie bleibt archiviert.

- Blender-Animation unter `blender/animations/danskbot_dance_textile.blend`
- Handstudie unter `blender/scenes/danskbot_textile_hand_study.blend`
- Bildfolge unter `renders/final/dance_textile/dance-01.webp` bis `dance-49.webp`
- Hand-Nahaufnahme unter `renders/final/dance_textile/hand.png`

Die Bildfolge nutzt Cycles mit maximal 16 Samples und 960 × 1200 Pixeln. Die Hand-Nahaufnahme hat 1500 × 1200 Pixel, 16 Bit und maximal 64 Samples. Die Originalszene wird vor und nach dem Rendern per SHA-256 auf Unverändertheit geprüft.

## Website

Die breite horizontale Kartenleiste wird durch eine kompakte Bildansicht mit drei auswählbaren Beschreibungen ersetzt. Auf dem Smartphone stehen Bild und Auswahl untereinander. Die Bilder bleiben vergrößerbar. „Under skallen / Beneath the shell“, Hero-Begrüßung und Sprachwahl bleiben erhalten.

Die neue Handvariante und die Tanzbewegung sind illustrative Studien. Die visuelle Wirkung und die gewünschten Proportionen müssen noch abgenommen werden.

## Neu erzeugen

```sh
blender -b --factory-startup --python-exit-code 1 --python scripts/rendering/dance_textile.py --
blender -b --factory-startup --python-exit-code 1 --python scripts/rendering/dance_textile.py -- --detail
PYTHON=.venv/bin/python npm run build
npm test
npm run package
```
