# DanskBot One

**DanskBot One** ist ein fiktives Premium-Konzept für einen humanoiden Haushaltsroboter von **Be Here Studio**, ausgerichtet auf den dänischen Markt. Das Portfolio-Projekt zeigt die Verbindung aus Produkt- und Markendesign, 3D-Modellierung, fotorealistischer Visualisierung, Animation und interaktivem Webdesign. Der dänische Claim lautet **„Fremtiden flytter ind.“**

## Projektstatus

Die [lokale Produktseite](web/dist/index.html) bietet Dänisch und Englisch, einen Kurzfilm, die Kamerafahrt, drei Innenansichten und zwei Produktblätter. [Aufruf, Renderquellen und Build](docs/LAUNCH.md) sind dokumentiert.

Die [aktuelle Ausbaurunde](docs/WEB_REFINEMENT_2.md) zeigt eine textile Handvariante, einen kleinen Tanz und eine kompaktere Detailpräsentation. Filmkapitel und speichersparende Bildverwaltung stammen aus der [ersten Ausbaurunde](docs/WEB_REFINEMENT_1.md). Die gelieferten statischen Dateien sind direkt lauffähig.

```sh
npm run dev
```

Anschließend [die lokale Website](http://127.0.0.1:4173/) öffnen. Zum erneuten Exportieren Node.js ab 20.9 und Python ab 3.10 installieren, dann die Build-Abhängigkeiten einrichten.

```sh
npm ci
python3 -m venv .venv
.venv/bin/python -m pip install -r scripts/export/requirements.txt
PYTHON=.venv/bin/python npm run build
npm test
```

Projektstruktur, Gestaltungsgrundlagen und Blender-Workflow sind dokumentiert. Mehrere editierbare Außenmodellstudien wurden mit Blender und Cycles erzeugt. Die visuelle Freigabe steht aus. Die erste Studie ist im [Meilensteinbericht](docs/MILESTONE_1.md) archiviert. Das freigegebene Design-Sheet unter `assets/reference/danskbot_design_sheet.png` bleibt die verbindliche Masterreferenz. Technische Werte und Nutzenversprechen darin sind Konzeptangaben, keine verifizierten Produktspezifikationen.

[Aktueller Kontrollstand V6.7.1](docs/REVISION_6_7.md) mit überarbeitetem Kopf, hellgrauem Gehäuse, neuen Kniepartien und separater Schnittansicht. Visuelle Abnahme offen.

Früherer Kontrollstand: [Revision 6.5 — Oberflächenfinish](docs/REVISION_6_5.md). **Material B ist ausgewählt; die Halsform aus V6.4 ist bestätigt und erhalten.** Lokale Flächenüberlagerungen der weißen Kopfschale bereinigt, Kappe behutsam geglättet und Hals-Randspalten hinterlegt. Das neue Finish benötigt noch visuelle Abnahme. [Vorher-Nachher-Vergleich](docs/V6_5_VISUAL_REVIEW.html). Neue Datei: `blender/models/danskbot_master_v6_5.blend`; generischer Master bleibt auf V6.

Produktfoto-Studie: [Studioaufbau, Renderparameter und Qualitätsstatus](docs/PRODUCTION_RENDER_STUDY.md).

## Dokumentation

- [Projektbrief und Status der Entscheidungen](docs/PROJECT_BRIEF.md)
- [Verbindliche Designvorgaben](docs/DESIGN_SPEC.md)
- [Blender-, Rendering- und Export-Pipeline](docs/3D_PIPELINE.md)
- [Website-Konzept](docs/WEB_CONCEPT.md)
- [Arbeitsanweisungen für Codex](AGENTS.md)
- [Hinweise zum Designreferenz-Ordner](assets/reference/README.md)

## Struktur

```text
.
├── AGENTS.md
├── README.md
├── docs/                     Projekt- und Produktionsdokumentation
├── assets/
│   ├── reference/            Freigegebene Designreferenz
│   ├── textures/             Texturen
│   └── materials/            Materialressourcen
├── blender/
│   ├── models/               Bearbeitbare 3D-Mastermodelle
│   ├── scenes/               Produktions- und Renderingszenen
│   └── animations/           Animationsdateien
├── scripts/
│   ├── modeling/             Modellierungswerkzeuge
│   ├── rendering/            Renderwerkzeuge
│   └── export/               Exportwerkzeuge
├── renders/
│   ├── previews/             Vorschauen
│   └── final/                Finale Renderings
├── exports/glb/              Weboptimierte GLB-Dateien
└── web/dist/                 Lokale Website mit optimierten Renderings
```

## Vorgesehene Technologien

- **3D und Automatisierung:** Blender, Python (`bpy`), Cycles
- **Web:** bevorzugt Next.js, React und TypeScript, React Three Fiber/Three.js sowie GSAP und ScrollTrigger
- **Austausch und Medien:** GLB/glTF, PNG sowie je nach Scrollpassage optimierte Bildsequenzen oder Webformate

Der Stack ist eine technische Präferenz; Versionen, Hosting, Browserunterstützung und Budgets sind noch offen.

## Nächste Schritte

1. Bildwirkung und Text der [Produktseite](docs/LAUNCH.md) abnehmen. Die Illustration der Serviceöffnung bleibt konzeptionell.
2. Offene Form- und Materialfragen der [Revision 6.7.1](docs/REVISION_6_7.md) mit der Masterreferenz vergleichen.
3. Über weitere Modellarbeiten, einen Echtzeit-Export und öffentliches Hosting gesondert entscheiden.

Die vollständige Statuskennzeichnung (freigegeben, geplant, offen) ist im [Projektbrief](docs/PROJECT_BRIEF.md) dokumentiert.

