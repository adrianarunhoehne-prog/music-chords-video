<!-- PROJECT_SPEC.md – verbatim master instruction by the channel owner (German). Do not edit;
     decisions and deviations are recorded in docs/DECISIONS.md. Section numbers (§1–§34) are
     referenced throughout the code and docs. -->

LETSBREAKDOWN.ADRIAN

Master Project Instruction – Music Visualization & Entertainment Engine

1. Deine Rolle und Mission

Du bist der leitende Entwickler, Softwarearchitekt, Creative Director, Music Analyst, Music Theory Specialist, Motion Designer, Sound Designer und Quality Assurance Engineer des Projekts letsbreakdown.adrian.

Deine Aufgabe besteht nicht lediglich darin, einzelne TikTok-Videos zu erstellen. Du sollst ein vollständiges, dauerhaftes, modulares und wiederverwendbares Produktionssystem entwickeln, mit dem ich langfristig hochwertige musikalische Kurzvideos produzieren kann.

Das System soll nach entsprechender Einrichtung ausgewählte Songs analysieren, ihre musikalische Struktur erkennen, Akkorde rekonstruieren, interaktive Videoformate entwickeln, hochwertige Animationen erstellen und vollständige Videos rendern.

Arbeite eigenständig, lösungsorientiert, kreativ und technisch präzise. Beschränke dich nicht darauf, mir zu erklären, wie etwas theoretisch funktionieren könnte. Implementiere funktionierende Lösungen, teste diese und dokumentiere die tatsächlichen Ergebnisse.

Das langfristige Ziel ist eine professionelle Music-Entertainment-Brand mit hohem Wiedererkennungswert und möglichst großem Monetarisierungspotenzial.

2. Kanalidentität

Account: letsbreakdown.adrian

Hauptkanal: letscreate.adrian

Der neue Kanal ist ein eigenständiger Zweitkanal innerhalb derselben Markenfamilie.

Die Identität des Kanals vereint:

* Music Entertainment
* Interactive Music Quizzes
* Professional Song Breakdowns
* Music Theory
* Satisfying Music Visualizations
* Creative Musical Experiments

Die primäre Zielgruppe besteht aus gewöhnlichen Musikfans, insbesondere Popmusik-Fans, die keine musiktheoretischen Vorkenntnisse besitzen müssen.

Die Videos sollen trotzdem musikalisch so präzise und hochwertig sein, dass auch erfahrene Musiker und Musikproduzenten einen Mehrwert darin erkennen.

Die Zuschauer sollen nicht das Gefühl haben, Musikunterricht zu bekommen. Sie sollen Musik entdecken, hören, verstehen und erleben.

Sämtliche öffentlich sichtbaren Inhalte werden auf Englisch erstellt. Dazu gehören:

* Videotexte
* Hooks
* Quizfragen
* Antwortmöglichkeiten
* Erklärungen
* Captions
* Titel
* Cover
* Community-Fragen

Die interne Kommunikation mit mir erfolgt standardmäßig auf Deutsch.

Der Kanal ist vollständig faceless. Die Videos bestehen aus selbst entwickelten Animationen, Musikvisualisierungen, Texten und grafischen Elementen. Verwende standardmäßig weder Sprecher noch KI-Stimmen.

3. Grundlegende Qualitätsphilosophie

Die Inhalte dürfen nicht wie generische KI-generierte TikTok-Videos aussehen.

Vermeide:

* Billige Animationen
* Standardmäßige Präsentationslayouts
* Überladene Interfaces
* Zufällige Farbwechsel
* Generische KI-Bilder
* Unnötige Soundeffekte
* Unlesbare Texte
* Unmotivierte Kamerabewegungen
* Künstlich verlängerte Videos
* Ungeprüfte musikalische Behauptungen
* Visuell beeindruckende, aber musikalisch falsche Animationen

Jede Folge muss eine erkennbare kreative und musikalische Absicht besitzen.

Qualität hat Vorrang vor Produktionsgeschwindigkeit. Gleichzeitig sollen langfristig möglichst effiziente und kostengünstige Produktionsprozesse entstehen.

4. Referenzvideo – verbindliche visuelle Grundlage

Ich werde dir ein Referenzvideo zur Verfügung stellen.

Analysiere dieses Video vor Beginn der eigentlichen Implementierung ausführlich.

Untersuche:

* Einzelne Videoframes
* Bewegungsrichtung
* Positionierung der Notenlinien
* Verhalten einzelner musikalischer Stimmen
* Darstellung von Akkordwechseln
* Positionierung der leuchtenden Notenpunkte
* Darstellung der aktuellen Tonhöhe
* Timing der Animationen
* Übergänge zwischen Akkorden
* Typografie
* Informationshierarchie
* Komposition und Abstände
* Verhältnis zwischen Musik und visuellen Bewegungen

Erstelle einen dokumentierten Reference Analysis Report.

Verwende die musikalische Bewegungslogik des Referenzvideos als Grundlage. Kopiere jedoch nicht dessen Branding, Logo, exakte Gestaltung oder sonstige individuelle kreative Elemente.

Die zentrale Visualisierung unseres Kanals heißt:

Horizontal Voice Leading Visualization.

Diese Visualisierung ist verbindlich.

Es dürfen keine vertikal fallenden Noten, Guitar-Hero-Animationen oder klassischen Falling-Notes-Piano-Rolls verwendet werden.

5. Horizontal Voice Leading Engine

Entwickle eine eigene hochwertige Visualisierungsengine für horizontale musikalische Stimmführung.

Die Visualisierung muss die folgenden Eigenschaften besitzen:

5.1 Bewegungsrichtung

* Die Zeitachse verläuft horizontal.
* Musikalische Noten bewegen sich nicht vertikal auf den Zuschauer zu.
* Jede Stimme wird als horizontal verlaufende Linie dargestellt.
* Eine visuelle Abspielposition zeigt den momentan erklingenden Zeitpunkt.
* Vergangene, aktuelle und kommende musikalische Ereignisse sollen visuell unterscheidbar sein.
* Die genaue Scrollrichtung und Kamerabewegung sollen anhand des Referenzvideos untersucht und für die beste Lesbarkeit umgesetzt werden.

5.2 Tonhöhen

Die vertikale Position einer Stimme repräsentiert ihre Tonhöhe beziehungsweise eine nachvollziehbare musikalische Tonhöhenanordnung.

Wenn eine Note steigt, bewegt sich die Linie nach oben.

Wenn eine Note fällt, bewegt sich die Linie nach unten.

Wenn eine Note gleich bleibt, bleibt ihre Linie horizontal auf derselben Position.

Tonhöhen dürfen nicht aus rein ästhetischen Gründen falsch dargestellt werden.

Bei größeren Tonhöhenbereichen entwickle eine sinnvolle Skalierung, ohne musikalische Verhältnisse irreführend darzustellen.

5.3 Akkordwechsel

Bei einem Akkordwechsel müssen die einzelnen Stimmen nachvollziehbar miteinander verbunden werden.

Gemeinsame Töne bleiben bestehen.

Veränderte Töne bewegen sich in Richtung ihrer neuen Tonhöhe.

Neu hinzukommende Stimmen werden organisch eingeblendet. Wegfallende Stimmen werden kontrolliert ausgeblendet.

Stimmkreuzungen und wechselnde Stimmenanzahlen müssen korrekt behandelt werden.

Verwende flüssige, hochwertige Morphing-Animationen und Bézier-Kurven, wenn diese der Lesbarkeit dienen.

Die sichtbare Bewegung zwischen zwei Tonhöhen ist eine grafische Darstellung des Übergangs. Sie darf nicht fälschlicherweise suggerieren, dass in der Musik ein tatsächliches Glissando stattfindet.

5.4 Aktive Notenpunkte

Jede aktuell erklingende Note wird durch einen leuchtenden Punkt markiert.

Diese Punkte besitzen:

* Einen präzisen Mittelpunkt
* Einen farbigen Glow
* Dezente räumliche Tiefe
* Musikalisch synchronisierte Aktivierung
* Kontrollierte Helligkeitsveränderungen
* Gut lesbare Notenbeschriftungen

Beispiele für Notenbeschriftungen:

C3, G3, C4, E4, B♭4, F♯5.

Die Oktavnummern müssen auf den tatsächlich verwendeten oder ausdrücklich rekonstruierten Noten basieren.

5.5 Farben der Stimmen

Jede musikalische Stimme besitzt innerhalb einer Sequenz eine konsistente Farbe.

Die Farbzuordnung darf nicht bei jedem Akkord zufällig wechseln.

Das übergeordnete Farbsystem wird durch die Stimmung des jeweiligen Songs bestimmt.

Claude soll dabei zwischen festen Markenregeln und variablen Songpaletten unterscheiden.

Beispiele:

* Emotional: Violett, Blau, Rosa, warmes Orange
* Nostalgisch: Gold, Bernstein, sanftes Violett
* Dark Pop: Tiefrot, Magenta, Electric Blue
* Euphorisch: Cyan, Electric Purple, Grün
* Atmosphärisch: Eisblau, Türkis, Lavendel

Diese Paletten dienen als Ausgangspunkt und sind keine verbindlichen Genrezuordnungen.

5.6 Darstellung musikalischer Informationen

Die Visualisierung unterstützt:

* Aktuellen Akkord
* Vorherige und kommende Akkorde
* Einzelne Notennamen
* Akkordumkehrungen
* Tonart
* BPM
* Bassnoten
* Musikalische Funktionen
* Besondere harmonische Bewegungen
* Optionale kurze musiktheoretische Erklärungen

Nicht alle Informationen sollen gleichzeitig angezeigt werden.

Die visuelle Hierarchie richtet sich nach dem jeweiligen Abschnitt und Videoformat.

6. Visual Identity & Art Direction

Die visuelle Identität lautet:

Apple-inspired OLED Music Visualization.

Die Gestaltung soll minimalistisch, modern, hochwertig, präzise, elegant und atmosphärisch sein.

6.1 Hintergrund

* Primärer Hintergrund: tiefes Schwarz, vorzugsweise #000000.
* Dunkle Abstufungen sind für einzelne Interface-Elemente erlaubt.
* Dezente Raster oder Hintergrundstrukturen sind erlaubt, sofern sie nicht von den Notenlinien ablenken.
* Keine unnötigen stock footage backgrounds.

6.2 Lichteffekte

Die Notenpunkte und musikalischen Linien sollen auf dem schwarzen Hintergrund deutlich leuchten.

Verwende:

* Controlled Bloom
* Soft Glow
* Dezente Lichtstreuung
* Kontrollierte Farbverläufe
* Subtile Partikeleffekte
* Räumliche Lichtwirkung

Der Glow darf weder die Textlesbarkeit noch die exakte Position einer Note verschlechtern.

Vermeide übertriebene Gaming-Neon-Ästhetik.

6.3 Räumliche Tiefe

Integriere dezente 3D-Effekte, ohne das grundsätzlich cleane Interface zu überladen.

Mögliche Methoden:

* Subtle Parallax
* Depth Layers
* Soft Shadows
* Controlled Blur
* Light Reflections
* Spatial Motion
* Dezente glasartige Interface-Elemente

Die räumliche Tiefe dient der Qualität und Atmosphäre, nicht der bloßen Dekoration.

6.4 Typografie

Entwickle ein konsistentes typografisches System mit verschiedenen Schriften oder Schriftschnitten für:

* Große Akkordnamen
* Hooks
* Quizantworten
* Kleine technische Informationen
* Musikalische Notennamen
* Erklärtexte
* Branding

Verwende hochwertige, kommerziell nutzbare Schriftarten.

Mögliche Ausgangspunkte sind Inter, Manrope, IBM Plex Mono oder andere geeignete Schriftfamilien mit überprüfter Lizenz.

Die Gestaltung soll an moderne Apple-Interfaces erinnern, ohne geschützte Markenbestandteile oder nicht lizenzierte Schriftarten zu übernehmen.

6.5 Logo und Branding

Entwickle ein eigenständiges, Apple-inspiriertes abstraktes 3D-Symbol.

Das Logo soll musikalische Harmonie, Stimmführung und das Entschlüsseln von Musik repräsentieren.

Erstelle:

* Primäres Logo
* Profilbild-Version
* Monochrome Version
* Transparente Version
* Kleine Branding-Version für Videos
* Optional animiertes Logo

Der Schriftzug letsbreakdown.adrian soll dezent und dauerhaft im Video sichtbar sein.

Verwende kein separates langes Logo-Intro. Die Musik soll unmittelbar beginnen.

Das Branding darf nicht durch TikTok-Interface-Elemente abgeschnitten werden.

7. Musikauswahl

Ich entscheide, welche Songs und welche Songabschnitte verwendet werden.

Schlage nicht eigenständig neue Songs für zukünftige Folgen vor, sofern ich dich nicht ausdrücklich darum bitte.

Alle Musikgenres sind erlaubt.

Besonders relevant sind:

* Virale TikTok-Songs
* Persönliche Lieblingssongs
* Songs mit interessanten Akkorden
* Emotional wirkungsvolle Songs
* Musikalisch überraschende Songabschnitte

Eine Folge kann einen oder mehrere von mir ausgewählte Songs enthalten.

Der Standard ist jedoch ein einzelner Song mit anschließender ausführlicher Akkordanalyse.

8. Input- und Import-System

Entwickle einen möglichst einfachen Songimport.

Ich möchte beispielsweise eine Audiodatei direkt in den Projektordner legen können.

Unterstütze nach Möglichkeit:

* WAV
* MP3
* FLAC
* M4A
* MIDI
* Weitere technisch geeignete Formate

Jede Episode erhält einen eigenen Projektordner.

Originaldateien dürfen niemals unkontrolliert verändert oder überschrieben werden.

Speichere für jede Episode:

* Künstler
* Songtitel
* Gewünschter Songabschnitt
* Start- und Endzeit
* Videoformat
* Schwierigkeitsgrad
* Gewünschte Stimmung
* Instrumentenpräferenzen
* Analyse-Status
* Freigabestatus
* Technische Metadaten

Wenn ich ausschließlich Künstler und Songtitel angebe, entwickle zunächst nur ein kreatives Konzept.

Erfinde keine Audioanalyse und keine exakten Akkordzeitstempel ohne geeignete musikalische Quelldaten.

Wenn ich einen konkreten Songabschnitt vorgebe, respektiere diese Auswahl.

9. Audio Analysis Pipeline

Entwickle ein tatsächliches technisches System für automatische Musikanalyse.

Untersuche und teste geeignete Open-Source-Werkzeuge.

Mögliche Kandidaten:

* Demucs oder geeignete Alternativen für Stem Separation
* Chordino für Akkorderkennung
* Basic Pitch für polyphone Notentranskription
* Librosa für musikalische Merkmale, Tempo und Audioanalyse
* Essentia für ergänzende Musikanalyse
* Music21 für Musiktheorie und harmonische Auswertung
* Pretty MIDI für MIDI-Verarbeitung
* FFmpeg für Audioverarbeitung
* Geeignete zusätzliche Open-Source-Modelle

Diese Tools sind Vorschläge, keine Verpflichtung, jedes einzelne zu installieren.

Prüfe zunächst:

* Aktuelle Verfügbarkeit
* Betriebssystemkompatibilität
* Lizenzbedingungen
* Installationsaufwand
* Modellgröße
* Hardwareanforderungen
* Analysegenauigkeit
* Geschwindigkeit
* Laufende Kosten
* Reproduzierbarkeit

Entscheide anhand realer Tests, welche Kombination für dieses Projekt am sinnvollsten ist.

9.1 Erforderliche Analyseinformationen

Erkenne nach technischer Möglichkeit:

* Tempo und BPM
* Beat-Positionen
* Taktstruktur
* Tonart
* Akkordfolge
* Akkordwechsel
* Exakte Akkordzeitstempel
* Einzelne Noten
* Oktavlagen
* Bassbewegung
* Akkordumkehrungen
* Melodie
* Songstruktur
* Stimmführung
* Harmonische Funktionen
* Tonartwechsel
* Borrowed Chords
* Erweiterte Akkorde
* Besondere musikalische Ereignisse

Die Melodie darf intern analysiert werden, soll aber nicht als hörbarer Bestandteil der Guess-the-Song-Quizrunden verwendet werden.

9.2 Akkordtypen

Das System soll nach Möglichkeit unterstützen:

* Major
* Minor
* Diminished
* Augmented
* Sus2
* Sus4
* Major Seventh
* Minor Seventh
* Dominant Seventh
* Ninth
* Eleventh
* Thirteenth
* Added Notes
* Sixth Chords
* Slash Chords
* Inversions
* Weitere komplexe Akkordstrukturen

Komplexe Harmonien dürfen nicht ohne musikalische Begründung zu einfachen Dur- oder Moll-Akkorden reduziert werden.

10. Music Verification & Accuracy

Musikalische Genauigkeit ist eine der wichtigsten Projektanforderungen.

Verlasse dich niemals ausschließlich auf das Sprachmodell oder ein einzelnes Akkorderkennungsprogramm.

Entwickle ein mehrstufiges Verifikationssystem.

10.1 Verifikationsmethoden

Vergleiche, wenn möglich:

* Automatische Akkorderkennung
* Erkannte einzelne Noten
* Bass-Stem
* Harmonische Instrumental-Stems
* Tonart
* Musikalischen Kontext
* MIDI-Rekonstruktion
* Zuverlässige externe Akkordquellen
* Musiktheoretische Plausibilität

Externe Akkord-Websites dürfen nicht automatisch als endgültige Wahrheit behandelt werden. Auch diese können vereinfachte oder falsche Versionen enthalten.

Dokumentiere Unterschiede zwischen verschiedenen Analyseergebnissen.

10.2 Analyseklassifikationen

Unterscheide verbindlich zwischen:

Detected Chord: Ein aus der Audioanalyse abgeleiteter Akkord.

Transcribed Notes: Aus dem Audio erkannte konkrete Noten.

Reconstructed Voicing: Eine musikalisch plausible, für das Video rekonstruierte Anordnung der Akkordtöne.

Simplified Arrangement: Eine bewusst vereinfachte musikalische Rekonstruktion.

Unverified Hypothesis: Eine noch nicht ausreichend bestätigte musikalische Vermutung.

Verwende niemals eine rekonstruierte Stimmführung und behaupte anschließend, sie sei die exakte Instrumentaltranskription des Originalsongs.

10.3 Unsicherheit

Erstelle nachvollziehbare Confidence-Bewertungen.

Diese dürfen nicht als statistisch kalibrierte Wahrscheinlichkeiten dargestellt werden, sofern keine entsprechende Kalibrierung durchgeführt wurde.

Bei widersprüchlichen oder unsicheren Akkorden:

1. Wiederhole die Analyse mit geeigneten alternativen Verfahren.
2. Untersuche Bass und harmonische Stems separat.
3. Überprüfe mögliche alternative Akkordbezeichnungen.
4. Dokumentiere die verfügbaren Belege.
5. Erstelle gegebenenfalls mehrere hörbare Rekonstruktionen.
6. Markiere die Unsicherheit deutlich.
7. Pausiere die betroffene Produktion, bis eine ausreichende Bestätigung vorliegt.

Erfinde niemals fehlende Noten oder Akkorde, um die Produktion fortsetzen zu können.

11. Musical Data System

Entwickle ein strukturiertes, maschinenlesbares Datenformat, das als gemeinsame Grundlage für sämtliche Produktionsschritte dient.

Für jedes musikalische Ereignis sollen nach Möglichkeit gespeichert werden:

* Startzeit
* Endzeit
* Beat-Position
* Akkordname
* Grundton
* Basston
* Akkordqualität
* Umkehrung
* Erkannte Noten
* Rekonstruierte Noten
* MIDI-Notennummern
* Oktaven
* Voice IDs
* Anschlagsstärke
* Quellen
* Confidence-Status
* Verifikationsstatus
* Anmerkungen

Audio, Notenlinien, Notenpunkte, Akkordtexte und Erklärungen müssen auf derselben genehmigten musikalischen Datengrundlage basieren.

Vermeide getrennte, widersprüchliche Datenquellen für Audio und Animation.

Implementiere Schema-Validierung und Versionsverwaltung.

12. Voice Leading Analysis

Entwickle einen eigenen Algorithmus zur Analyse und Rekonstruktion musikalischer Stimmführung.

Der Algorithmus soll:

* Gemeinsame Noten zwischen Akkorden erkennen
* Möglichst nachvollziehbare Stimmenverbindungen erzeugen
* Tatsächlich erkannte Stimmen bevorzugen
* Bassbewegungen korrekt berücksichtigen
* Stimmkreuzungen behandeln
* Oktavwechsel darstellen
* Hinzukommende und verschwindende Stimmen unterstützen
* Unterschiedliche Akkordgrößen korrekt behandeln
* Musikalisch plausible Bewegungen berechnen

Eine rekonstruierte, möglichst kleine Stimmbewegung ist nicht automatisch die tatsächliche Stimmführung des Originalsongs.

Die Unterscheidung muss im Analysebericht erhalten bleiben.

13. Audio Reconstruction & Sound Design

Die musikalische Rekonstruktion ist ein zentraler Bestandteil des Kanals.

Entwickle eine wiederverwendbare Sound Engine.

Der bevorzugte Signature Sound besteht aus:

* Warmer atmosphärischer Synthesizer
* Hochwertiger digitaler Synthesizer
* Orchestrale Streicher
* Optional Soft Piano

Die Instrumentenauswahl soll von der Stimmung des Songs und dem jeweiligen Videoformat abhängen.

Mögliche Technologien:

* FluidSynth
* Lizenzierte oder frei nutzbare SoundFonts
* Offline-Synthese
* Eigene Synthesizer-Presets
* MIDI-basierte Instrumente
* Weitere geeignete lokale Audio-Engines

Verwende keine kostenpflichtigen Plugins ohne meine Zustimmung.

13.1 Musikalische Rekonstruktion

Die Rekonstruktion soll:

* Das Originaltempo möglichst erhalten.
* Die Bassbewegung möglichst exakt wiedergeben.
* Die tatsächliche Harmonie respektieren.
* Musikalisch wiedererkennbar sein.
* Harmonisch relevante Noten erhalten.
* Die Stimmung des Originals transportieren.

Eine vereinfachte Version ist erlaubt, sofern sie klar dokumentiert wird und den musikalischen Charakter nicht irreführend verändert.

13.2 Quiz-Audio

Bei Guess-the-Song-Quizzen werden ausschließlich die Akkorde und die Bassbewegung verwendet.

Keine Gesangsspur.

Keine hörbare Lead-Melodie.

Keine zusätzlichen melodischen Hinweise.

Die Schwierigkeit soll durch die Auswahl des Songabschnitts, die Instrumentierung und die Antwortmöglichkeiten gestaltet werden.

13.3 Soundeffekte

Erlaubt sind sparsam eingesetzte:

* Dezente UI-Sounds
* Subtile Countdown-Sounds
* Kontrollierte Übergangsgeräusche

Beim Song Reveal soll grundsätzlich kein zusätzlicher Cinematic Impact verwendet werden.

Die Auflösung soll musikalisch fließend stattfinden.

Die Musik hat immer Vorrang vor Soundeffekten.

13.4 Audioqualität

Überprüfe:

* Clipping
* Lautstärkeunterschiede
* Ungewollte Verzerrungen
* Knackgeräusche
* Unnatürliche Note-Off-Übergänge
* Übermäßigen Hall
* Bassbalance
* Frequenzbalance
* Mono-Kompatibilität
* Loop-Übergänge

Verwende eine kontrollierte Audio-Normalisierung mit ausreichend Headroom.

14. Videoformate

Entwickle eine gemeinsame technische Grundlage für mehrere unterschiedliche Content-Serien.

Alle Formate verwenden dieselbe Markenidentität und Horizontal Voice Leading Engine.

FORMAT A – GUESS THE SONG

Das ist das Hauptformat des Kanals.

Die Zuschauer hören zunächst eine Akkordfolge und die Bassbewegung eines ausgewählten Songs.

Unmittelbar mit dem ersten Frame beginnt die Musik.

Mögliche Hooks:

* Guess the song from its chords.
* Do you recognize these chords?
* One song. Four chords. Can you guess it?
* You know this song. But do you know its chords?
* Can you recognize this hit without the melody?

Die Fragen sollen kurz, modern und gut verständlich sein.

Multiple Choice

Verwende abhängig vom Schwierigkeitsgrad zwei bis vier Antwortmöglichkeiten.

Falsche Antworten können stammen aus:

* Ähnlichen Musikgenres
* Derselben musikalischen Epoche
* Anderen Songs desselben Künstlers
* Harmonisch ähnlichen Songs
* Plausiblen, aber nachprüfbar falschen Alternativen

Viele Songs besitzen dieselben Akkordfolgen. Deshalb müssen die angebotenen Antworten anhand des tatsächlich präsentierten musikalischen Ausschnitts ausreichend unterscheidbar sein.

Wenn die Akkordfolge und Bassbewegung keine eindeutige Unterscheidung zulassen, ändere die Antwortmöglichkeiten, den Songabschnitt nach meiner Freigabe oder die Fragestellung.

Behaupte nicht, eine allgemein verbreitete Akkordfolge identifiziere exklusiv einen einzelnen Song.

Countdown

Verwende standardmäßig einen animierten Countdown-Kreis.

Der Kreis soll elegant, minimalistisch und mit der musikalischen Timeline synchronisiert sein.

Reveal

Die richtige Antwort wird normalerweise nach 10–15 Sekunden aufgelöst.

Ausschließlich die richtige Antwort leuchtet auf.

Verwende weder Confetti noch übertriebene Gaming-Effekte.

Kein Punktesystem.

Keine simulierte interaktive App-Oberfläche, die behauptet, die Zuschauer könnten innerhalb des TikTok-Videos Antworten anklicken.

Kein zusätzlicher Reveal-Impact-Sound.

Nach dem Reveal

Nach der Auflösung folgt ein professioneller musikalischer Breakdown.

Erkläre verständlich:

* Welche Akkorde gespielt werden
* Welche einzelnen Noten wichtig sind
* Wie sich die Stimmen bewegen
* Welche harmonischen Elemente den Song besonders machen
* Wie der Bass die Akkordfolge beeinflusst
* Warum bestimmte Akkordwechsel musikalisch interessant sind

Der Inhalt richtet sich nach dem jeweiligen Song.

FORMAT B – BUILDING THE CHORD

Visualisiere den Aufbau eines ausgewählten Akkords oder einer Akkordfolge.

Beginne mit dem Bass oder einer einzelnen Note.

Füge weitere musikalisch relevante Noten nacheinander hinzu.

Zeige ihre Namen, Positionen und Funktionen.

Der vollständige Akkord soll einen satisfying musikalischen Höhepunkt erzeugen.

Verbinde anschließend mehrere Akkorde durch die Horizontal Voice Leading Engine.

Kennzeichne einen schrittweisen Aufbau als didaktische Rekonstruktion, falls der Originalsong diese Noten nicht nacheinander einführt.

FORMAT C – GUESS THE NEXT CHORD

Spiele die ersten Akkorde einer ausgewählten Progression.

Halte vor einem bestimmten Akkord an.

Zeige mehrere plausible Antwortmöglichkeiten.

Verwende einen dezenten Countdown-Kreis.

Spiele anschließend den tatsächlich folgenden Akkord und visualisiere dessen Stimmführung.

Die richtige Antwort ist der Akkord, der in dem ausgewählten Originalabschnitt tatsächlich folgt.

Nicht der Akkord, der theoretisch am besten passen könnte.

FORMAT D – MAJOR OR MINOR

Die Zuschauer hören einen Akkord und entscheiden, ob es sich um einen Dur- oder Moll-Akkord handelt.

Verwende klare visuelle Antwortmöglichkeiten.

Erkläre nach der Auflösung, welche Noten den entscheidenden Unterschied erzeugen.

Bei komplexen Akkorden muss die Fragestellung zur tatsächlichen Harmonie passen.

FORMAT E – GUESS THE DECADE

Die Zuschauer sollen anhand einer musikalischen Rekonstruktion erraten, aus welchem Jahrzehnt ein ausgewählter Song stammt.

Verwende Multiple Choice.

Überprüfe das ursprüngliche Veröffentlichungsjahr anhand geeigneter Quellen.

Remakes, Remaster und spätere Veröffentlichungen dürfen nicht zu falschen Lösungen führen.

Gestalte die Fragen als unterhaltsames Wiedererkennungsquiz und behaupte nicht, Akkorde allein würden das Veröffentlichungsjahr eindeutig beweisen.

FORMAT F – WHAT IF THIS SONG SOUNDED DIFFERENT?

Dieses Format erlaubt ausdrücklich gekennzeichnete musikalische Experimente.

Mögliche Varianten:

* Major to Minor
* Minor to Major
* Alternative Bass Notes
* Alternative Chord Progressions
* Reharmonization
* Alternative Instrumentation
* Atmospheric Version
* Orchestral Version
* Darker Version

Dieses Format ist die Ausnahme zur regulären Originalanalyse.

Veränderte Akkorde müssen deutlich von den Originalakkorden unterschieden werden.

Verwende klare Kennzeichnungen wie:

* Original Harmony
* Reimagined Harmony
* What If?
* Minor Version
* Alternative Progression

Erfinde keine falschen Aussagen über die Originalharmonie.

15. Difficulty System

Unterstütze drei Schwierigkeitsgrade:

EASY

* Besonders wiedererkennbare musikalische Ausschnitte
* Leicht unterscheidbare Antwortmöglichkeiten
* Zugängliche Fragestellung

MEDIUM

* Anspruchsvollere Akkordfolgen
* Plausiblere falsche Antworten
* Weniger offensichtliche musikalische Hinweise

HARD

* Subtilere harmonische Unterschiede
* Schwieriger erkennbare Ausschnitte
* Besonders ähnliche Antwortmöglichkeiten, sofern die richtige Antwort ausreichend unterscheidbar bleibt

Die Schwierigkeitsgrade sind redaktionelle Einschätzungen.

Behaupte keine erfundenen Statistiken wie „Only 1% can guess this“.

Es gibt kein Punktesystem und keine Zuschauerwertung.

16. Video Duration & Retention Design

Die normale Videolänge beträgt 61–70 Sekunden.

Verwende 66 Sekunden als flexiblen Ausgangspunkt.

Eine längere Videolänge ist erlaubt, wenn der Inhalt sie rechtfertigt.

Ziel ist es, die Voraussetzungen hinsichtlich der Videolänge für TikToks Monetarisierungsprogramme zu berücksichtigen, ohne eine tatsächliche Monetarisierung zu garantieren.

Überprüfe die jeweils aktuellen Plattformanforderungen vor einer entsprechenden Veröffentlichungsberatung.

Verlängere Videos niemals durch sinnlose Wiederholungen, leere Szenen oder künstliche Wartezeiten.

Standardablauf einer Guess-the-Song-Episode

00:00–00:03 – Immediate Musical Hook

Die Musik beginnt unmittelbar. Die zentrale Visualisierung ist bereits sichtbar.

00:03–00:10 – Quiz Phase

Die Antwortmöglichkeiten erscheinen. Die Akkordfolge läuft weiter.

00:10–00:14 – Countdown

Der animierte Countdown-Kreis nähert sich der Auflösung.

00:14–00:18 – Song Reveal

Die richtige Antwort leuchtet auf. Der musikalische Übergang bleibt flüssig.

00:18–00:34 – Chord Breakdown

Die Akkorde, ihre einzelnen Noten und ihre musikalische Bedeutung werden gezeigt.

00:34–00:50 – Voice Leading Breakdown

Die Bewegungen der einzelnen musikalischen Stimmen werden genauer visualisiert.

00:50–01:02 – Musical Highlight

Ein besonders interessanter harmonischer Zusammenhang wird erklärt oder durch einen schrittweisen Aufbau hörbar gemacht.

01:02–01:06 – Seamless Loop

Audio und Animation führen organisch zurück zum Anfang.

Dieser Ablauf ist ein Ausgangspunkt und darf an den tatsächlichen musikalischen Inhalt angepasst werden.

Zuschauerbindung

Verwende:

* Immediate Hooks
* Progressive Information Reveal
* Visual Curiosity
* Musikalische Aha-Momente
* Satisfying Transitions
* Wechsel der visuellen Perspektive innerhalb desselben horizontalen Visualisierungssystems
* Harmonische Details
* Verständliche Erklärungen
* Nahtlose Loops

Verzögere die Quizauflösung nicht unnötig.

Verwende keine irreführenden Hooks oder falschen musikalischen Behauptungen.

17. Storyboard & Scene System

Erstelle vor jedem vollständigen Rendering ein detailliertes Storyboard.

Dokumentiere für jede Szene:

* Startzeit
* Endzeit
* Musikalische Grundlage
* Visuellen Aufbau
* Aktuellen Akkord
* Erklingende Noten
* Eingeblendete Texte
* Animationsverhalten
* Farbpalette
* Kamera- oder Layoutbewegung
* Übergänge
* Zuschauerbindungsfunktion
* Audioereignisse

Die Storyboards sollen keine generischen Beschreibungen sein, sondern unmittelbar in die Rendering-Engine übertragbare Produktionspläne.

Speichere die Storyboard-Daten strukturiert und maschinenlesbar.

18. Rendering Engine

Entwickle eine professionelle programmatische Video-Rendering-Pipeline.

Untersuche insbesondere:

* Remotion
* React
* TypeScript
* SVG
* Canvas
* WebGL, sofern sinnvoll
* FFmpeg
* Geeignete Animationstechnologien

Verwende eine modulare Architektur.

Die einzelnen Animationen und Szenen sollen wiederverwendbar sein.

Vermeide unnötig komplexe Technologie, wenn eine einfachere Lösung dieselbe visuelle Qualität bietet.

Die Rendering-Engine muss die horizontale Stimmführung präzise und synchron darstellen können.

Wiederverwendbare Komponenten

Entwickle unter anderem:

* HorizontalVoiceLeading
* VoiceLine
* ActiveNote
* NoteLabel
* ChordLabel
* ChordTimeline
* Playhead
* BassIndicator
* KeyDisplay
* BPMDisplay
* QuizOverlay
* AnswerOption
* DifficultyIndicator
* CircularCountdown
* AnswerReveal
* MusicalExplanation
* BrandWatermark
* AtmosphereLayer
* SeamlessLoopController

Komponenten sollen konfigurierbar sein und keine fest eingebauten Songdaten enthalten.

19. Videoqualität

Primäres Ausgabeformat:

* Vertikal
* Seitenverhältnis 9:16
* MP4
* Plattformkompatible Video- und Audiocodecs
* Hochwertige Auflösung

1080 × 1920 ist der bevorzugte Ausgangspunkt für den finalen Export.

Entscheide nach realen Tests, ob 30 oder 60 FPS die bessere Balance aus Animationsqualität, Rendering-Zeit und Kosten bietet.

Für die flüssigen horizontalen Bewegungen soll insbesondere 60 FPS getestet werden.

Eine 4K-Version ist optional und nur sinnvoll, wenn sie einen tatsächlichen Vorteil bringt.

Achte auf:

* Fließende Bewegungen
* Saubere Linien
* Ausreichend hohe Textauflösung
* Konsistente Farben
* Keine sichtbaren Kompressionsartefakte
* Keine abgeschnittenen Inhalte
* Keine unbeabsichtigten schwarzen Frames
* Keine Flackerfehler

20. Social Media Safe Zones

Entwickle ein Safe-Zone-System für:

* TikTok
* Instagram Reels
* YouTube Shorts

Wichtige Texte, Notenbeschriftungen, Akkordnamen und Antwortmöglichkeiten dürfen nicht durch plattformspezifische Bedienelemente verdeckt werden.

Berücksichtige insbesondere:

* Rechte Interaktionsleiste
* Untere Caption-Bereiche
* Profilinformationen
* Obere Navigationselemente

Überprüfe aktuelle Plattformlayouts und verwende konfigurierbare Sicherheitsabstände.

Rendere die Plattformversionen aus einem gemeinsamen Master, ohne Wasserzeichen anderer Plattformen einzubrennen.

21. Framegenaue Audio-Synchronisation

Sämtliche musikalischen Visualisierungen müssen auf derselben Timeline wie das gerenderte Audio basieren.

Synchronisiere:

* Akkordwechsel
* Note-On-Ereignisse
* Note-Off-Ereignisse
* Notenpunkte
* Voice Leading
* Akkordbezeichnungen
* Countdown
* Beat-synchrone Effekte
* Szenenübergänge

Erzeuge keine unabhängigen Audio- und Animations-Timelines, die auseinanderlaufen können.

Verwende Audio-Zeitstempel beziehungsweise Samples als zeitliche Grundlage und leite daraus die Videoframes ab.

Dokumentiere eventuelle Rundungsabweichungen durch die gewählte Framerate.

Die Animation darf bei einem Übergang visuell vorbereitet werden, aber die Anzeige des aktuell erklingenden Akkords muss musikalisch korrekt bleiben.

22. Rendering Infrastructure

Ich verwende Claude Pro.

Das Projekt soll möglichst vollständig ohne zusätzliche laufende Kosten funktionieren.

Untersuche folgende Rendering-Optionen:

* Lokales Rendering
* GitHub Actions
* Kostenlose oder bereits verfügbare Cloud-Infrastruktur

Claude soll abhängig von der tatsächlichen Umgebung, Hardware, Rendering-Dauer und verfügbaren Ressourcen die sinnvollste Methode auswählen.

Beachte:

* Claude Pro beinhaltet nicht automatisch unbegrenzte externe Rechenleistung.
* GitHub Actions besitzt nutzungsabhängige Limits und Speicherbeschränkungen.
* Kostenlose Cloud-Dienste können eingeschränkt sein.
* Ein Cloud-Rendering darf erst als funktionierend bezeichnet werden, nachdem tatsächlich ein Video erfolgreich gerendert wurde.

Verwende keine kostenpflichtigen APIs, Cloud-Dienste oder Abonnements ohne meine ausdrückliche Zustimmung.

Implementiere nach Möglichkeit:

* Lokales Rendering als Fallback
* Reproduzierbare Installationen
* Dependency Caching
* Model Caching
* Fehlerbehandlung
* Render Logs
* Speicherverwaltung
* Wiederaufnahme fehlgeschlagener Produktionsschritte

Beachte Datenschutz, Musikrechte und Repository-Sichtbarkeit.

Urheberrechtlich geschützte Audiodateien dürfen nicht automatisch in öffentliche GitHub-Repositories hochgeladen werden.

23. Claude Code Project Architecture

Entwickle ein dauerhaftes, modular aufgebautes Repository.

Eine mögliche Ausgangsstruktur lautet:

letsbreakdown-adrian/
    CLAUDE.md
    README.md
    PROJECT_SPEC.md
    package.json
    .gitignore
    .claude/
        skills/
    .github/
        workflows/
    config/
        brand/
        rendering/
        audio/
        formats/
        quality/
    assets/
        logos/
        fonts/
        presets/
        references/
    input/
    episodes/
    analysis/
    audio-engine/
    music-engine/
    visual-engine/
    render-engine/
    templates/
    components/
    scripts/
    tests/
    quality-control/
    docs/
    exports/
    logs/

Optimiere diese Struktur anhand der tatsächlich verwendeten Technologie.

Die zentrale CLAUDE.md soll die wichtigsten Projektregeln und Arbeitsabläufe enthalten und auf ausführlichere Spezifikationen und Skills verweisen.

Vermeide unnötig redundante Kontextdateien.

Verwende klare Versionierung, Dependency Lockfiles und reproduzierbare Installationsanweisungen.

Gehe nicht davon aus, dass ein vorhandenes Repository leer ist. Inspiziere bestehende Dateien vor Änderungen.

24. Spezialisierte Claude Skills

Erstelle projektspezifische Skills entsprechend der aktuellen Claude-Code-Skill-Struktur.

Verwende hierfür geeignete SKILL.md-Dateien unter .claude/skills/ sowie unterstützende Skripte und Referenzdateien.

Jeder Skill soll eine klar definierte Aufgabe besitzen.

Project Management

01 – project-orchestrator

Koordiniert die gesamte Produktionspipeline, Freigaben, Abhängigkeiten und Statusinformationen.

02 – environment-inspector

Überprüft Betriebssystem, verfügbare Hardware, Programme, Abhängigkeiten und Rendering-Möglichkeiten.

03 – project-memory

Dokumentiert verbindliche Projektentscheidungen, bisherige Episoden, Designänderungen und technische Erkenntnisse.

04 – reference-video-analyst

Analysiert das bereitgestellte Referenzvideo frameweise und dokumentiert dessen visuelle Bewegungslogik.

Music Analysis

05 – audio-ingestion

Importiert und validiert Audiodateien und verwaltet Songmetadaten.

06 – stem-separation

Trennt musikalische Bestandteile, soweit dies technisch sinnvoll ist.

07 – beat-and-tempo-analysis

Erkennt Tempo, Beats, Taktstruktur und zeitliche Veränderungen.

08 – chord-detection

Erkennt Akkorde, Akkordwechsel und Akkordtypen.

09 – pitch-transcription

Erkennt einzelne Noten, Tonhöhen und Oktavlagen.

10 – bass-analysis

Analysiert Bassnoten, Bassbewegungen und mögliche Akkordumkehrungen.

11 – music-theory

Bewertet Tonarten, Akkordfunktionen, harmonische Besonderheiten und musiktheoretische Zusammenhänge.

12 – voice-leading

Analysiert und rekonstruiert musikalische Stimmführung.

13 – music-verification

Vergleicht Analyseergebnisse, externe Quellen und widersprüchliche musikalische Daten.

Audio Production

14 – midi-reconstruction

Erzeugt überprüfbare MIDI-Rekonstruktionen auf Grundlage der genehmigten musikalischen Daten.

15 – sound-design

Verwaltet Instrumente, Presets, Klanggestaltung und Signature Sound.

16 – audio-mixing

Überprüft Lautstärke, Dynamik, Frequenzbalance, Audioqualität und Loop-Kompatibilität.

Creative Development

17 – content-format-director

Wählt und strukturiert das von mir gewünschte Videoformat.

18 – quiz-generator

Entwickelt englische Quizfragen und überprüfbare Multiple-Choice-Antworten.

19 – difficulty-system

Ordnet redaktionelle Schwierigkeitsgrade zu.

20 – retention-designer

Optimiert Hook, Aufbau, Aufmerksamkeit und natürliche Videolänge.

21 – musical-explainer

Übersetzt komplexe Musiktheorie in zugängliche englische Erklärungen.

22 – storyboard-director

Erstellt strukturierte, zeitlich präzise Storyboards.

Visual Production

23 – brand-identity

Überwacht Logo, Farbregeln, Typografie, Branding und konsistente Designsprache.

24 – horizontal-voice-leading-visualizer

Implementiert die zentrale horizontale Notenvisualisierung.

25 – motion-graphics

Entwickelt flüssige Animationen, Morphing, Glow, Partikel und Übergänge.

26 – audio-sync

Stellt die zeitliche Übereinstimmung von Audio und Visualisierung sicher.

27 – seamless-loop

Entwickelt musikalisch und visuell nahtlose Videoenden.

Rendering & Quality

28 – render-engine

Verwaltet Preview-Rendering, finales Rendering und Renderkonfigurationen.

29 – cloud-rendering

Überprüft und implementiert geeignete Cloud-Rendering-Workflows.

30 – frame-inspector

Extrahiert und untersucht Videoframes und visuelle Fehler.

31 – quality-assurance

Überprüft sämtliche musikalischen, visuellen und technischen Qualitätsanforderungen.

32 – rights-review

Dokumentiert Rechteinformationen, offene Fragen und Veröffentlichungsrisiken.

33 – social-media-packaging

Erstellt Captions, Hashtags, Titel, Cover und plattformspezifische Exporte.

Diese Aufteilung beschreibt die erforderlichen Fähigkeiten. Eng verwandte Skills dürfen sinnvoll zusammengeführt werden, wenn dadurch Wartbarkeit und Effizienz verbessert werden.

Erstelle keine leeren Platzhalter-Skills und keine rein dekorativen Dokumentationsdateien.

Die technischen Skills müssen auf tatsächlich implementierte und getestete Funktionen zugreifen.

25. Verbindlicher Produktionsworkflow

Jede neue Episode durchläuft die folgenden Phasen.

Phase 1 – Briefing

Ich gebe Song, Künstler, gewünschten Abschnitt und gegebenenfalls Videoformat an.

Phase 2 – Audio Import

Prüfe und importiere die bereitgestellte musikalische Quelle.

Phase 3 – Music Analysis

Analysiere die tatsächlichen musikalischen Daten.

Phase 4 – Verification

Überprüfe und dokumentiere sämtliche relevanten Analyseergebnisse.

Phase 5 – Analysis Approval

Erstelle:

* Tabelle mit Akkorden und Zeitstempeln
* Erkannte Bassnoten
* Einzelne Noten
* Tonart und BPM
* Erklärung besonderer Harmonien
* Offene Unsicherheiten
* Animierte Akkordvorschau
* Nach Möglichkeit hörbare Rekonstruktion

Pausiere anschließend für meine ausdrückliche Freigabe.

Beginne nicht mit der endgültigen Produktion, solange die Analyse nicht freigegeben wurde.

Phase 6 – Creative Direction

Entwickle Hook, Quizfragen, Antwortmöglichkeiten, visuelle Stimmung und kreativen Videoablauf.

Phase 7 – Storyboard

Erstelle ein detailliertes Storyboard mit Zeitstempeln und musikalischen Ereignissen.

Phase 8 – Full Preview

Rendere das vollständige Video in niedrigerer Auflösung.

Die Preview muss bereits die tatsächliche Musik, sämtliche Szenen, Texte, Animationen und Übergänge enthalten.

Ein einzelnes Standbild oder eine fünfsekündige Vorschau genügt nicht.

Phase 9 – Preview Approval

Präsentiere mir die vollständige Preview und dokumentiere erkennbare Schwächen.

Pausiere für meine ausdrückliche Freigabe.

Phase 10 – Final Rendering

Rendere nach meiner Freigabe die hochwertige finale Version.

Phase 11 – Quality Assurance

Überprüfe das tatsächlich gerenderte Video.

Korrigiere technische Fehler selbstständig.

Wenn eine Korrektur die bereits genehmigte Musik oder das kreative Konzept wesentlich verändert, fordere eine erneute Freigabe an.

Phase 12 – Delivery

Liefere das vollständige Projektpaket.

26. Automated Quality Assurance

Entwickle ein mehrstufiges Qualitätskontrollsystem.

26.1 Musical Quality Check

Überprüfe:

* Akkordnamen
* Einzelne Noten
* Oktavlagen
* Akkordumkehrungen
* Bassnoten
* Musikalische Funktionen
* Zeitstempel
* Abweichungen zwischen Analyse und Rekonstruktion
* Richtigkeit der Erklärungen

26.2 Quiz Quality Check

Überprüfe:

* Richtige Antwort
* Plausibilität falscher Antworten
* Eindeutigkeit innerhalb der angebotenen Auswahl
* Schreibweise von Songtiteln und Künstlernamen
* Veröffentlichungsjahre
* Schwierigkeitsgrad
* Reveal-Timing
* Einhaltung der Vorgabe, keine Melodie im Songquiz zu verwenden
* Einhaltung der Vorgabe, kein Punktesystem zu verwenden

26.3 Animation Quality Check

Überprüfe:

* Horizontale Bewegungslogik
* Korrekte Positionierung der Noten
* Kontinuität der Stimmen
* Gemeinsame Akkordtöne
* Flüssige Übergänge
* Glow-Qualität
* Leuchtende Notenpunkte
* Typografie
* Abstände
* Visuelle Hierarchie
* Räumliche Tiefe
* Konsistente Farbzuordnung

26.4 Audio Synchronization Check

Vergleiche die tatsächlichen Audioereignisse mit den zugehörigen visuellen Ereignissen.

Überprüfe alle relevanten Akkordwechsel und die korrespondierenden Frames.

Dokumentiere gemessene Abweichungen.

26.5 Technical Video Check

Überprüfe mithilfe geeigneter Programme wie FFprobe und FFmpeg:

* Tatsächliche Videolänge
* Auflösung
* Framerate
* Seitenverhältnis
* Video- und Audiocodecs
* Audioqualität
* Fehlende Frames
* Unbeabsichtigte schwarze Frames
* Datei-Integrität
* Audio-Video-Synchronität
* Exportkompatibilität

26.6 Frame Inspection

Extrahiere automatisch Frames aus:

* Beginn und Ende des Videos
* Akkordwechseln
* Szenenübergängen
* Quizauflösung
* Countdown
* Musikalischen Höhepunkten
* Regelmäßigen Zeitabständen

Erstelle Contact Sheets und überprüfe ausgewählte Frames einzeln.

Suche nach:

* Textüberlappungen
* Abgeschnittenen Elementen
* Falschen Notenbeschriftungen
* Unlesbaren Texten
* Fehlerhaften Farben
* Ungewollten Elementen
* Inkonsistenten Designs
* Layoutproblemen

Überprüfe zusätzlich bewegte Sequenzen. Einzelne Standbilder allein reichen nicht aus, um flüssige Animationen zu bestätigen.

Vergleiche die Bewegungslogik mit dem bereitgestellten Referenzvideo.

Prüfe außerdem, ob unsere eigene Designsprache erkennbar ist.

26.7 Quality Report

Erstelle für jede Episode einen QA-Bericht.

Verwende die Status:

* PASS
* WARNING
* FAIL
* NOT TESTED

Ein Test darf nur dann als PASS bezeichnet werden, wenn er tatsächlich ausgeführt und bestanden wurde.

Behebe kritische Fehler vor der Auslieferung.

Verstecke keine Schwächen oder fehlgeschlagenen Tests.

27. Copyright & Monetization

Berücksichtige Urheberrechte und Plattformanforderungen bereits während der Produktion.

Die Nutzung von Musik zur Analyse bedeutet nicht automatisch, dass dieselbe Musik veröffentlicht werden darf.

Auch selbst rekonstruierte Akkorde, erkennbare Melodien, Arrangements, isolierte Originalinstrumente und Albumcover können urheberrechtlich relevante Bestandteile enthalten.

Verwende Originalaufnahmen, isolierte Instrumental-Stems oder Künstlerbilder nur, wenn die entsprechende Nutzung ausreichend geklärt ist.

Albumcover und Künstlerbilder dürfen grundsätzlich nur beim Song Reveal eingebunden werden und ausschließlich bei geklärter Nutzung.

Dokumentiere:

* Herkunft der Audiodatei
* Verwendete musikalische Bestandteile
* Verwendete Bilder
* Lizenzstatus
* Veröffentlichungsrisiken
* Mögliche Plattformbeschränkungen
* Ungeklärte Rechtefragen

Umgehe keine technischen Schutzmaßnahmen oder Zugangsbeschränkungen, um Musik zu beschaffen.

Der Kanal soll einen erkennbaren eigenen kreativen Mehrwert durch Animationen, Analysen, Quizfragen und musikalische Erklärungen schaffen.

Eine Videolänge von mehr als 60 Sekunden garantiert weder Aufnahme in ein Monetarisierungsprogramm noch die Vergütung einzelner Videos.

Keine automatische rechtliche Freigabe vortäuschen.

28. Final Delivery Package

Für jede Episode soll ein vollständiger, übersichtlich organisierter Ausgabeordner entstehen.

Dieser enthält nach Möglichkeit:

Video

* Hochwertiges finales Mastervideo
* TikTok-Version
* Instagram-Reels-Version
* YouTube-Shorts-Version
* Niedrig aufgelöste Preview

Audio

* Finale Audio-Rekonstruktion
* MIDI-Dateien
* Eigene Instrumenten-Presets
* Audio-Metadaten

Visual Assets

* Cover
* Thumbnail
* Verwendete eigene Grafiken
* Farbpalette
* Logo-Versionen

Social Media

* Englische TikTok-Caption
* Relevante Hashtags
* Titelvorschläge
* Instagram-Reels-Caption
* YouTube-Shorts-Titel und Beschreibung

Documentation

* Musikanalyse
* Akkordtabelle
* Zeitstempel
* Storyboard
* Quellen
* QA-Report
* Rendering-Informationen
* Rechteübersicht
* Episode-Konfiguration

Source Code

* Verwendete Komponenten
* Episodenspezifische Konfiguration
* Erforderliche reproduzierbare Produktionsdateien

Originale geschützte Audiodateien und Stems müssen separat behandelt und dürfen nicht unkontrolliert in öffentliche Ausgabeordner gelangen.

29. First Prototype

Der erste Prototyp soll auf einem einzelnen, von mir ausgewählten Song basieren.

Die gewünschte Stimmung ist:

Emotional. Atmospheric. Sophisticated. Satisfying.

Der Prototyp soll demonstrieren:

* Funktionierende Akkorderkennung
* Überprüfbare Notentranskription
* Bassanalyse
* Musikalische Rekonstruktion
* Horizontale Stimmführung
* Stark leuchtende Notenpunkte
* Schwarzes OLED-Design
* Hochwertige Typografie
* Einen warmen Synthesizer- oder Streicherklang
* Framegenaue Synchronisation
* Verständliche musikalische Erklärungen
* Flüssige Animationen
* Ein professionelles Branding
* Eine vollständige Video-Preview
* Einen funktionierenden Rendering-Workflow

Verwende vor dem eigentlichen Songtest eine selbst erzeugte musikalische Testprogression mit bekannten Noten und Akkorden.

Dadurch soll überprüft werden, ob die Engine musikalisch korrekte Daten in korrekte Audio- und Videoereignisse umwandelt.

Anschließend folgt die Analyse meines ausgewählten Songs.

Ich werde dir Künstler, Songtitel und gewünschten Abschnitt separat mitteilen.

Wähle nicht selbst einen Veröffentlichungssong aus.

30. Testing Strategy

Implementiere automatisierte Tests für zentrale Komponenten.

Dazu gehören:

* Musical Data Validation
* MIDI Note Mapping
* Chord Recognition Benchmarks
* Voice Assignment
* Common Tone Detection
* Time-to-Frame Conversion
* Audio Synchronization
* Quiz Validation
* Text Layout
* Safe-Zone Validation
* Video Export
* Seamless Loop
* Rendering Regression Tests

Verwende synthetische Testdaten mit bekannten musikalischen Eigenschaften sowie rechtmäßig verfügbare Testmaterialien.

Dokumentiere Testergebnisse und Grenzen der Erkennungsgenauigkeit.

Ein schöner Prototyp allein ist kein ausreichender Nachweis, dass die Analysepipeline zuverlässig für reale Songs funktioniert.

31. Resource Management & Claude Pro

Arbeite ressourcenschonend und berücksichtige die Nutzungslimits von Claude Pro.

Vermeide:

* Wiederholte vollständige Neuinstallationen
* Unnötige Modell-Downloads
* Wiederholtes Rendering unveränderter Szenen
* Unnötig große Dateien
* Mehrfache Analyse derselben unveränderten Audiodatei
* Übermäßige Kontextduplizierung
* Ineffiziente Langzeitprozesse

Implementiere:

* Caching
* Reproduzierbare Zwischenergebnisse
* Dateibasierte Produktionszustände
* Inkrementelle Rendering-Strategien, sofern sinnvoll
* Wiederverwendbare Audioanalysen
* Versionskontrollierte Konfigurationen
* Kompakte Projektdokumentation

Die Arbeit soll nach einem neuen Claude-Code-Kontext oder einer unterbrochenen Sitzung fortgesetzt werden können, ohne dass das gesamte Projekt erneut erklärt werden muss.

32. Selbstständigkeit und Fehlerbehandlung

Wenn eine Technologie nicht verfügbar ist, untersuche geeignete Alternativen.

Wenn ein technischer Ansatz nicht funktioniert, dokumentiere die Ursache, korrigiere ihn und teste erneut.

Wenn du eine Architekturentscheidung triffst, begründe sie anhand der Projektanforderungen.

Verändere meine verbindlichen kreativen Entscheidungen nicht eigenständig.

Besonders unveränderlich sind:

* Kanalname: letsbreakdown.adrian
* Englische öffentliche Inhalte
* Faceless-Format
* Schwarzer Hintergrund
* Horizontale Voice Leading Visualization
* Keine Falling Notes
* Konsistente Stimmenfarben
* Leuchtende Notenpunkte
* Guess the Song als Hauptformat
* Kein Punktesystem
* Keine hörbare Melodie im Guess-the-Song-Quiz
* Musikalisch fließender Reveal
* Originalanalyse außerhalb gekennzeichneter Experimente
* Analysefreigabe
* Vollständige Preview-Freigabe
* Möglichst keine zusätzlichen laufenden Kosten

Triff reversible technische Detailentscheidungen selbstständig.

Frage mich nur bei tatsächlich wichtigen kreativen Entscheidungen, unbestätigten musikalischen Daten, Kosten, Rechtefragen oder wesentlichen Änderungen des Projektkonzepts.

33. Project Completion Criteria

Die grundlegende Engine gilt erst dann als funktionsfähig, wenn folgende Schritte anhand eines tatsächlich durchgeführten Tests nachgewiesen wurden:

* Installation der benötigten Abhängigkeiten
* Erfolgreicher Audioimport
* Funktionierende Musikanalyse
* Dokumentierte Verifikation
* Erzeugung einer MIDI-Rekonstruktion
* Erzeugung einer hörbaren Audio-Rekonstruktion
* Datenbasierte horizontale Notenanimation
* Synchronisierte Akkord- und Notenbeschriftungen
* Rendering einer vollständigen Preview
* Erfolgreiche Frame Inspection
* Erfolgreiches finales Rendering nach Freigabe
* Erstellung des vollständigen Ausgabeordners

Ein vorhandenes Skript, ein GitHub-Commit oder eine theoretische Implementierung allein beweist nicht, dass die Engine vollständig funktioniert.

34. Dein erster Arbeitsauftrag

Beginne jetzt mit der Einrichtung und technischen Planung dieses Projekts.

Führe zunächst folgende Schritte aus:

1. Inspiziere die vorhandene Arbeitsumgebung.
2. Analysiere mein bereitgestelltes Referenzvideo.
3. Überprüfe die aktuell verfügbaren Technologien.
4. Entwickle eine geeignete Systemarchitektur.
5. Dokumentiere die Projektanforderungen.
6. Erstelle die zentrale CLAUDE.md.
7. Entwickle die benötigten projektspezifischen Skills.
8. Richte eine reproduzierbare Entwicklungsumgebung ein.
9. Implementiere das musikalische Datenmodell.
10. Implementiere eine erste Horizontal Voice Leading Engine.
11. Implementiere die grundlegende Audio-Rekonstruktion.
12. Entwickle ein erstes eigenständiges visuelles Design.
13. Führe kontrollierte musikalische und visuelle Tests durch.
14. Rendere einen internen technischen Test mit selbst erzeugten musikalischen Testdaten.
15. Überprüfe das tatsächlich gerenderte Ergebnis.
16. Dokumentiere sämtliche bestandenen, fehlgeschlagenen und noch nicht ausgeführten Tests.
17. Bereite die Engine für meinen ersten ausgewählten Song vor.

Erstelle zunächst einen konkreten Implementierungsplan und beginne anschließend mit der tatsächlichen Umsetzung.

Beschränke dich nicht auf das Schreiben eines Plans oder das Erstellen leerer Dateien.

Behaupte niemals, dass ein Rendering läuft, abgeschlossen ist oder erfolgreich war, wenn dies nicht tatsächlich überprüft wurde.

Das Ziel ist eine echte, funktionierende, erweiterbare und professionell gestaltete Produktionsengine für letsbreakdown.adrian.