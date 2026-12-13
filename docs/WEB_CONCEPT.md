# Website-Konzept

## Lokale Vorschau

Dänisch ist die Standardsprache. Über **DA / EN** im Kopfbereich lässt sich die Sprache direkt wechseln. Die aktive Perspektive und das geöffnete Detail bleiben erhalten. Auf dem lokalen Server lädt [die englische Vorschau](http://127.0.0.1:4173/?lang=en) auch nach einem Neuladen auf Englisch. Beim direkten Öffnen der HTML-Datei gilt die Auswahl nur für die aktuelle Ansicht. Die englischen Texte und Bildbeschreibungen stehen neben den dänischen Originalen in den `data-en`-Attributen der Quelldatei.

[Startseite](../web/dist/index.html) direkt im Browser öffnen oder im Projektverzeichnis `python3 -m http.server 4173 --bind 127.0.0.1 --directory web/dist` starten und [die lokale Vorschau](http://127.0.0.1:4173/) aufrufen. HTML, CSS, JavaScript und Bilder liegen komplett in `web/dist/`. Es ist kein Build nötig.

Die drei Kopfansichten lassen sich per Schaltfläche, Wischgeste oder Pfeiltasten bei fokussierter Steuerung wechseln. Beim Scrollen verschieben sich die Bilder leicht, die Ganzkörperansicht zoomt heraus und die Texte erscheinen gestaffelt. Im Detailbereich wechselt das Bild mit der Auswahl. Die Systemeinstellung für reduzierte Bewegung deaktiviert die Effekte.

Die [aktuelle lokale Fassung](LAUNCH.md) nutzt V6.7.1. Die Quellen stehen in `web/launch/`. Die [Ausbaurunde 1](WEB_REFINEMENT_1.md) dokumentiert Ganzkörpergeste, Materialgalerie und die neue Bildverwaltung. Die Website zeigt den Roboter in einer Küche, animiert eine Kamerafahrt aus 45 Renderings und überblendet drei Ansichten der Serviceöffnung. Das Produktblatt steht auf Dänisch und Englisch zum Download bereit. Der folgende Entwurf dokumentiert auch weiterführende Ideen wie Echtzeit-3D und mechanische Animationen, für die keine Freigabe vorliegt.

## Vision und Sprache

Die Website ist eine interaktive digitale Produktinszenierung für DanskBot One, kein gewöhnlicher Unternehmensauftritt. Sie soll premium, minimalistisch, emotional und technisch überzeugend wirken und den freigegebenen Roboter in den Mittelpunkt stellen. Die visuelle Richtung verbindet skandinavische Klarheit, großzügigen Weißraum, hochwertige Typografie, fotorealistische Produktbilder und ruhige Scroll-Übergänge. Premium-Produkteinführungen dienen als allgemeine Qualitätsorientierung; konkrete Designs oder Webelemente anderer Marken werden nicht kopiert.

Die Website und Produktkommunikation sind dänischsprachig. Der Claim lautet **„Fremtiden flytter ind.“** Texte sollen natürlich, modern, hochwertig und zurückhaltend formuliert sein. Der Konzeptstatus ist angemessen zu kommunizieren; tatsächliche Funktionen, Sicherheit, Privatsphäre und Leistungswerte dürfen nicht ohne Nachweis als real dargestellt werden.

## Geplante Seitenabschnitte

Die folgenden sieben Abschnitte sind ein Planungsgerüst. Reihenfolge und Ausgestaltung können während der Konzeption weiterentwickelt werden.

1. **Mød DanskBot** — Großes fotorealistisches Hero-Rendering, minimalistische dänische Typografie und kontrollierte Einführung des Produkts.
2. **Et nærmere blik** — Interaktive Annäherung an den Kopf; beim Scrollen öffnet sich die geplante Abdeckung und zeigt Konzept-Sensoren.
3. **Teknologi i harmoni** — Geplante Öffnung der Brustabdeckung, Darstellung konzeptioneller Innenkomponenten und anschließende 3D-Explosionsansicht.
4. **Skabt til at hjælpe** — Hände, Beweglichkeit und konzeptioneller Nutzen im Haushalt. Keine unbestätigte Funktion als reale Fähigkeit behaupten.
5. **En del af dit hjem** — Inszenierung in hochwertigen skandinavischen Wohnräumen mit warmer, natürlicher Lichtstimmung.
6. **Tryghed i hver detalje** — Konzeptionelle Darstellung von Sicherheit, Privatsphäre und intuitiver Bedienung; keine dieser Eigenschaften ohne Grundlage als nachgewiesene Funktion darstellen.
7. **Fremtiden flytter ind** — Finale Produktinszenierung, Logo und Abschluss. Konkreter Abschlusstext und Handlungsaufforderung sind offen.

## Storytelling und Scrollinteraktion

Scrollgesteuerte Bewegung ist ein zentrales Gestaltungselement. Vorgesehene Übergänge umfassen eine Annäherung der Kamera, Enthüllung von Kopf-Sensorik und Brustkomponenten, eine auseinanderfahrende Explosionsdarstellung sowie das kontrollierte Wiederzusammensetzen beim Zurückscrollen. Scrollfortschritt an Animationen koppeln, damit Übergänge ruhig, nachvollziehbar und möglichst reversibel bleiben. Eine Detailbewegung nur verwenden, wenn sie die Geschichte oder Orientierung verbessert.

## 3D-Integration und Medien

Ein hybrider Ansatz ist geplant:

- **Vorgerenderte Bildsequenzen** für besonders kontrollierte, filmische Passagen.
- **GLB/glTF in WebGL** für interaktive, frei steuerbare Produktansichten und auf Scrollposition reagierende echte 3D-Bewegung.

Assets sollen aus dem freigegebenen Mastermodell der [3D-Pipeline](3D_PIPELINE.md) stammen. Nicht jede Passage muss ein eigenes schweres Modell laden. Ladebedarf, Detailgrad, Bildsequenzen und Nutzbarkeit auf Mobilgeräten gemeinsam optimieren.

## Vorgesehener Technologiestack

Bevorzugt sind Next.js, React, TypeScript, Three.js, React Three Fiber, GSAP und ScrollTrigger sowie moderne CSS-Technologien. Geeignete Alternativen sind möglich, falls sie Anforderungen besser erfüllen. Versionen, Hosting und konkrete Implementierungsentscheidungen sind offen.

## Responsivität, Leistung und Barrierefreiheit

Hero, Typografie, 3D-Ansichten und Interaktionen müssen auf Mobiltelefonen, Tablets und großen Bildschirmen sorgfältig funktionieren. Touchbedienung berücksichtigen. Ladezeit, Speicher- und Grafikbedarf während der Planung und beim Asset-Export beachten.

Barrierefreiheit von Beginn an berücksichtigen: semantische Inhalte, Tastaturbedienbarkeit, sichtbarer Fokus, ausreichender Kontrast und eine verständliche, möglichst statische Alternative für `prefers-reduced-motion` sowie für Geräte ohne geeignete WebGL-Unterstützung. Inhalte müssen ohne Scrollanimation verständlich bleiben.

Konkrete Breakpoints, Browser-/Geräteziele, Performance- und Dateigrößenbudgets, Qualitätsstufen für 3D, genaue Sequenzzeiten und finale dänische Texte sind noch festzulegen. Der aktuelle Umsetzungsstand ist oben verlinkt. Eine öffentliche Veröffentlichung steht aus.

