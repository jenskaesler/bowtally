# Changelog

Alle nennenswerten Änderungen an BowTally. Format nach
[Keep a Changelog](https://keepachangelog.com/de/1.1.0/), Versionierung nach
dem Schema `yyyy.MM.patch` (Jahr.Monat.Patch).

## [2026.12.0] – 2026-12-05

### Hinzugefügt
- **📝 Text-Formatierung** — ~~Durchgestrichen~~ wurde durch `__unterstrichen__` ersetzt; die Formatierung erscheint nun als `<u>` in PDF/HTML, in WhatsApp als plain‑text `(u)`. Die Markdown‑Toolbar‑Schaltfläche wurde von `S` (Durchgestrichen) zu `U` (Unterstrichen) umgestellt.
- **📋 Member‑Dialog** — Die beiden Rollen‑Checkboxen *Funktion* und *Helfer* steuern nun je einen eigenen Bereich im Tab „Funktionen und Helfer“. Wird keine Rolle gesetzt, werden die Bereiche und der Tab selbst ausgeblendet; setzt man eine Rolle, erscheint nur der entsprechende Bereich. Die Tab‑Schaltflächen werden jeweils aktiviert/deaktiviert und zeigen passende Tooltips.
- **📊 Inventur‑Dialog** — Das Feld „Gesamtpreis“ wird rechtsbündig formatiert.
- **📧 Mail‑ und WhatsApp‑Templates** — Das Platzhalter‑ `{logo}` wird nun im HTML‑E‑Mail‑Body unter der Signatur als Vereins‑Logo‑Abbildung dargestellt; in WhatsApp‑Nachrichten entspricht es leer, da WhatsApp keine Bilder im Textfeld zeigen kann.
- **👥 Vereinsvorstand** — In den Einstellungen steht nun ein weiteres Vorstands‑Feld für *Schriftführer/in* bereit (neben 1./2. Vorsitzender, Kassenwart, Sportleiter, Bogenreferent).
- **🧾 Mitgliedschaftsarten & Beitragsgruppen** — Mitgliedschaftsarten sind jetzt eine eigene, in den Einstellungen verwaltbare Liste (statt fest hinterlegter Werte); eine Beitragsgruppe kann optional einer Mitgliedschaftsart zugeordnet werden.
- **🔐 Passwort-Sichtbarkeit in Einstellungen** — In allen Passwort-Feldern der Einstellungen steht nun ein Auge-Icon am rechten Rand; darüber hinaus kann das Passwort per Klick ein- und ausgeblendet werden. Die separate "Anzeigen"-Check‑Box in den Backup‑Einstellungen wurde dadurch überflüssig und entfernt.
- **☑️ Mehrfachauswahl in Tabellen** — Listen und Tabellen in der ganzen App erlauben nun grundsätzlich die Auswahl mehrerer Zeilen (Strg/Shift-Klick), nicht mehr nur in Schützen und Teilnehmer.
- **📊 Turnierabschlussbericht** — Im Leitfaden der Phase *Abgeschlossen* erstellt ein neuer Knopf ein PDF mit Ergebnissen und Preisen je Klasse, Teilnehmer- und Gebührenstatistik, Helfer-Zusammenfassung und der Nachbesprechungs-Notiz. Fehlt die Notiz, fragt BowTally vor dem Export nach.
- **👥 Vereinsvorstand-Filter** — In den Einstellungen (Vereinsvorstand) zeigen die Dropdowns für 1./2. Vorsitzender, Kassenwart, Schriftführer, Sportleiter, Bogenreferent nun nur Mitglieder an, die aktuell die entsprechende Funktion im Verein innehaben.
- **🎯 Trainer-Filter** — Im Mitglied-Dialog (Tab Sport) zeigt das Feld *Trainer* nur Mitglieder mit der Funktion *Trainer*.
- **☑️ Mehrfachauswahl für Sportdaten** — Disziplinen, Sportgerät und Wettkampfklasse im Mitglied-Dialog (Tab Sport) sind nun Mehrfachauswahl-Felder (Checkbox-Liste mit „Alle auswählen“/„Alles abwählen“).
- **📦 Backup-Passwort** — Das Backup-Passwort wird nun beim Öffnen der Einstellungen aus dem Keyring (oder Base64-Fallback) vorgeladen und bleibt erhalten.
- **🍔 Burger-Menüs mit Icons** — Turniere: Preise und Helfer haben Burger-Menüs mit Icons. Kalender: ICS Import/Export unter Burger-Menü mit Download/Upload-Icons.

### Geändert
- **💾 Speichern-Verhalten vereinheitlicht** — In allen Bearbeiten-Dialogen (Schütze, Mitglied, Helfer, Inventar, Preis, Bogenklasse, Parcours, Regelwerk, Zeitplan, Wertungskarten-Vorlage) sowie in den Seitenleisten-Formularen (Startgebühren, Check-in) ist der Speichern-Knopf jetzt nur aktiv, wenn es eine ungespeicherte Änderung gibt. Speichern schließt den Dialog nicht mehr automatisch — er bleibt offen, damit weiter bearbeitet werden kann; zum Schließen gibt es den Knopf *Schließen*.

- **🪪 Profilkarte in weiteren Dialogen** — Wie bei den Mitgliedern zeigen jetzt auch die Dialoge
  für Schützen, Regelwerke, Bogenklassen und Inventar oben eine Karte mit Avatar (Initialen bzw.
  Symbol), Titel, Untertitel und Status-Chips, die beim Tippen mitläuft. Die Karte steht fest über
  den Tabs und scrollt nicht mit; die Standardhöhe der Dialoge wächst um ihre Höhe. Die Karte
  der Mitglieder zeigt rechts oben die **Helferstunden** des laufenden Jahres und des Vorjahres.
  Der Haken *Ist Helfer* heißt jetzt *Helfer*. Alle Dialoge und Ansichten mit mehreren Tabs
  (Mitglieder, Schützen, Regelwerke, Inventar sowie die Tabs im Turnier, im Parcours, in der
  Auswertung und bei Regelwerke/Turnierregeln) haben ein Symbol vor jedem Tab-Namen, das mit dem
  Farbschema wechselt; die Tab-Leiste ist etwas
  enger gesetzt, damit mehr Tabs nebeneinander passen. Behoben: Das fixbreite Feld *Beitrag*
  stand zu weit rechts (wurde neben seinem Knopf zentriert) und steht jetzt bündig.
- **🔒 Abhängige Felder bleiben sichtbar** — In der ganzen App werden Felder, die von einem Haken
  abhängen, nicht mehr ein- und ausgeblendet, sondern sind schreibgeschützt, solange der Haken
  fehlt: Datum der Einwilligung und Grund der Beitragsbefreiung (Mitglied), Einschießbereich und
  Startgruppen (Turnier-Assistent), Betrag und Datum beim Zahlungseingang, Anmeldedaten beim
  Netzwerk-Backup. Das Datumsfeld sperrt dabei auch seinen Kalender-Knopf; die Seite springt
  nicht mehr.
- **👥 Mitglieder-Dialog** — Größere Standardgröße (jeder Tab ohne Scrollen), nebeneinander
  liegende Kästen sind gleich hoch, der Haken Beitragsbefreiung steht im normalen Abstand unter
  dem Betrag (ein Pfeil-Knopf neben dem Betrag stellt den Gruppenbetrag wieder her, wenn er
  abweicht), die Tabs *Dokumente* und *Notizen* sind getauscht. „Fällige Beiträge erzeugen“
  liegt im neuen Menü (☰) oben rechts der Mitgliederliste. Der Kasten *Rollen* steht links und
  hat neben *Helfer* den Haken *Zusatzfunktion*; *Funktionen* und *Helferhistorie* sind zu
  einem Tab *Funktionen und Helfer* mit zwei Kästen (Funktionen oben, Helferhistorie unten)
  zusammengelegt. Der Tab bleibt immer sichtbar, die Knöpfe der Listen sind mit dem jeweiligen
  Haken bedienbar. Bestehende Mitglieder mit Funktionen erhalten den Haken automatisch
  (Datenbankschema 0050).
- **☑️ Turniere-Filter** — Die Checkbox *Abgeschlossene Turniere anzeigen* wanderte aus dem Footer in den Header (oben links neben der Suche).

### Hinzugefügt

- **👥 Mitgliederverwaltung ausgebaut** — Das Mitglied ist nicht mehr nur Helfer-Pool: neue Tabs
  *Mitgliedschaft* (Status aktiv/passiv/ruhend/ausgetreten/verstorben, Mitgliedsart, Abteilung,
  Verband mit Mitgliedsnummer, Doppelmitgliedschaft, Beitragsgruppe, Beitrag, Beitragsbefreiung
  mit Grund), *Sport* (Disziplinen, Sportgerät, Wettkampfklasse, Mannschaft, Leistungsniveau,
  Lizenz-/Passnummer, Trainer, Wettkampfberechtigung, sportlich aktiv, Kampfrichter- und
  Schießleiter-Qualifikation) und *Funktionen* (mehrere Ämter je Mitglied mit Zuständigkeit und
  Zeitraum). Die Bankverbindung bekommt Zahlungsart, Zahlungsintervall, letzte Beitragszahlung
  und Zahlungsstatus; Datenschutz um *Fotoveröffentlichung erlaubt* erweitert. Der Dialog hat
  oben eine Profilkarte mit Avatar, Name, Mitgliedsnummer · Ort und Status-Chips, die Tabs
  tragen Symbole. Der Mitgliedsstatus steuert das Kennzeichen *Aktiv* (ausgetreten/verstorben =
  inaktiv), bestehende Helfer-Logik bleibt unverändert. Liste mit Spalten Status und
  Mitgliedsart (weitere einblendbar); Export nur um Status, Mitgliedsart und Abteilung erweitert,
  Datenauskunft um alle neuen Bereiche. Bestehende Mitglieder erhalten ihren Status aus
  Aktiv/Austrittsdatum. Der Dialog ist zweispaltig in Kästen aufgebaut (Reihenfolge Stammdaten,
  Bankverbindung, Mitgliedschaft, Beitrag, Sport, Funktionen, …); Anschrift mit Adresszusatz,
  Abteilung als Auswahl (Bogen, Luftgewehr, Blasrohr, Freitext), Verband und Verbandsnummer
  kommen aus dem Vereinsprofil und sind dann schreibgeschützt, Doppelmitgliedschaft als
  Erst-/Zweitverein.
- **💶 Beiträge und Zahlungen** — Neuer Tab *Beitrag* im Mitglied: Beitragsgruppe aus den
  Einstellungen (neuer Bereich Vereinsverwaltung → Beitragsgruppen mit Name und Betrag; die Wahl
  übernimmt den Betrag), Beitragsbefreiung, Zahlungsart und -intervall sowie eine Liste der
  Zahlungen (Datum, Betrag, Status offen/bezahlt/Rückstand, Zeitraum, Notizen). Der Zahlungsstatus
  des Mitglieds folgt der neuesten Zahlung und steht als Chip in der Profilkarte. Bestehende
  Beitragsgruppen-Texte werden als Gruppen angelegt, ein vorhandenes Zahlungsdatum als erste
  Zahlung übernommen. Beitragsgruppen haben zusätzlich ein Zahlungsintervall; die Gruppenwahl
  übernimmt Betrag und Intervall nur, solange das Mitglied keine eigenen Werte hat, ein
  abweichender Betrag wird unter dem Feld angezeigt. Datenbankschema 0045–0049.
- **🧾 Fällige Beiträge erzeugen** — Eintrag im Menü (☰) oben rechts der Mitgliederliste: legt für jedes aktive,
  nicht befreite Mitglied mit Beitrag eine offene Zahlung für die aktuelle Periode an (Jahr,
  Halbjahr, Quartal oder Monat je nach Intervall); vorhandene Perioden werden übersprungen, der
  Knopf ist beliebig oft wiederholbar. Neuer Filter *Beitrag* (offen / bezahlt / Rückstand) im
  Footer der Liste.
- **📄 Mitgliederliste als PDF** — Der Export der Mitglieder bietet zusätzlich eine druckbare
  Liste im Querformat (Nummer, Name, Ort, Kontakt, Status, Mitgliedsart, Abteilung, Mitglied
  seit, Helfer); sie folgt dem aktiven Filter und enthält wie der Tabellen-Export keine Bank-,
  Beitrags- oder Sportdaten.

### Behoben

- **🎨 Farbwechsel konnte abstürzen** — Eine Ansicht reagierte auf einen Farbwechsel über eine
  Verbindung, die Qt nicht automatisch löst, wenn die Ansicht wieder geschlossen wird; nach
  vielen geöffneten und geschlossenen Ergebnislisten konnte das beim nächsten Farbwechsel
  abstürzen. Behoben, zusammen mit den neuen Tab-Symbolen auf dieselbe, bereits im Rest der App
  verwendete Art angebunden.
- **☑️ Multi-Select für Disziplinen/Sportgerät: Checkboxen im Dropdown sichtbar** — Die
  Mehrfachauswahl zeigte die Checkboxen im Dropdown nicht an, weil QComboBox das Standard-
  QListView nutzt, das keine Checkboxen rendert. Behoben durch QTreeView als Popup-View
  (setView(QTreeView)).
- **⚙️ Installer führte die Datenbank-Migration nicht aus** — Der Installer ermittelte den Pfad
  zur Nutzer-Datenbank falsch (ungültiger NSIS-Befehl) und übergab ihn nicht an den
  Migrationslauf; nach einem Update fehlten neue Spalten (z. B. *Mitgliedsart* im Vereinsprofil)
  und BowTally startete nicht mehr. Der Installer schreibt den Migrationsaufruf jetzt in ein
  temporäres Python-Skript und übergibt die echte Datenbank-URL.
- **🔑 Passwort-Felder konnten beim Öffnen abstürzen** — Das Augen-Symbol wurde vor der
  eigentlichen Feld-Initialisierung verwendet; betroffen waren alle Passwort-Felder (Backup-ZIP,
  Netzwerk-Anmeldung). Behoben.
- **💾 Backup/Restore erfasste Mitgliedschaftsarten nicht** — Die neue Tabelle
  *Mitgliedschaftsarten* fehlte in der Liste der gesicherten Tabellen und ging damit bei
  Sicherung und Wiederherstellung verloren. Ergänzt.
- **📇 Schriftführer-Kontakt wurde nicht gespeichert** — Eingaben im Feld *Schriftführer/in*
  (Vereinsvorstand) wurden beim Speichern verworfen und beim nächsten Öffnen waren sie leer, ohne
  Fehlermeldung. Behoben.
- **🐛 Vereinsvorstand: Daten landeten im falschen Feld** — Closure-Bug im Kontakte-Tab: Auswahl eines Mitglieds für einen Vorstands-Posten aktualisierte die Textfelder immer für den letzten Posten (Bogenreferent). Behoben durch Factory-Funktion, die die Iterationsvariablen einfängt.
- **🐛 Backup-Passwort nicht persistiert** — Das Passwort-Feld war beim Dialog-Öffnen leer, obwohl ein Passwort im Keyring/Base64 gespeichert war. Jetzt wird der gespeicherte Wert beim Aufbau des Backup-Tabs vorgeladen.
- **🐛 TypeError im Turnier-Kontextmenü** — Vergleich zwischen TournamentList und int beim Rechtsklick auf einen Turniereintrag. Behoben durch korrekte Nutzung des menu()-Helpers.
- **🐛 TypeError bei „Neue Startgebühr“** — Der Fenstertitel wurde als Positionsargument an
  `QDialog.__init__` übergeben, das nur ein Eltern-Widget erwartet. Titel wird jetzt per
  `setWindowTitle()` gesetzt.
- **🐛 Einstellungen: leeres/schwarzes Fenster** — Beim letzten Umbau landete der Teil von
  `__init__`, der Stack, Seitenleiste und das Dialog-Layout aufbaut, versehentlich als
  unerreichbarer Code nach einem `return` in einer doppelt definierten Hilfsmethode; der Dialog
  setzte dadurch nie ein Layout. Code zurück in `__init__` verschoben, Duplikate entfernt.
- **🐛 Einstellungen: NameError beim Öffnen** — `QDoubleSpinBox`, `QToolBox` und die Konstante
  `LOGO_PREVIEW` gingen beim selben Umbau als Imports/Definition verloren. Ergänzt.
- **🐛 Einstellungen: TypeError bei Button-Zeilen im Backup-Tab** — `setBuddy()` wurde auch für
  Button-Zeilen (Layouts statt Widgets) aufgerufen. Wird jetzt nur noch für echte Widgets gesetzt.
- **🐛 Einstellungen: Absturz nach WhatsApp-Status-Wechsel** — Die Verbindung auf
  `QApplication.applicationStateChanged` (für die WhatsApp-Desktop-Zuordnung) wurde beim
  Schließen des Dialogs nie gelöst und feuerte danach gegen ein bereits zerstörtes Label. Wird
  jetzt beim Schließen des Dialogs getrennt.

## [2026.11.8] – 2026-11-28

### Hinzugefügt

- **✍️ Formatierte Texte** — Mehrzeilige Felder, die ausgegeben werden, haben jetzt eine
  Formatierungsleiste über dem Feld: fett (Strg+B), kursiv (Strg+I), durchgestrichen,
  Aufzählung und Nummerierung. Betroffen sind die Ausschreibungstexte im Turnier-Assistenten
  (Einleitung, Hinweise zum Parcours, wichtige Hinweise, Abschlusstext), die Textvorlagen und die
  Parcours-Beschreibung in den Einstellungen, Turnierregeln und Teilnahmebedingungen, die
  E-Mail- und WhatsApp-Vorlagen sowie die Turnier-Notizen. Die Formatierung erscheint in
  Ausschreibungs- und Regel-PDF (dafür liegen jetzt auch die kursiven Schnitte von Open Sans
  bei), in der HTML-E-Mail, in WhatsApp (mit dessen eigenen Zeichen) und in der Notizen-Kachel
  des Dashboards. Gespeichert wird einfaches Markdown (`**fett**`, `*kursiv*`,
  `~~durchgestrichen~~`, `- `/`1. ` am Zeilenanfang); bestehende Texte bleiben unverändert.
  Platzhalter wie `{name}` werden stets als Text eingesetzt.
- **📅 Kalender: ICS-Import, Feiertage, Wochenenden** — *ICS importieren* übernimmt Termine aus
  einer Kalenderdatei (mehrtägige Termine an jedem Tag, erneuter Import aktualisiert statt zu
  verdoppeln, Löschen per Rechtsklick auf den Tag). Wochenenden sind grau, Feiertage mit Namen
  farbig abgesetzt – bundesweite Feiertage immer, die des Bundeslands nach der neuen Einstellung
  *Feiertage (Bundesland)* unter System → Allgemein, berechnet bis einschließlich 2035.
  Importierte Termine sind im Backup enthalten. Neues Datenbankschema 0044.
- **🔗 Links und Bilder in formatierten Texten** — Die Formatierungsleiste hat zwei neue
  Schaltflächen: *Link* (Strg+K) verlinkt den markierten Text, *Bild* fügt eine Bilddatei ein;
  Screenshots aus der Zwischenablage landen mit Strg+V direkt im Text. Bilder liegen als Kopie
  im Datenordner (`text_images`) und sind im Backup enthalten. Links und Bilder erscheinen im
  Ausschreibungs- und Regel-PDF (Bild als eigener Block, Link klickbar), in der HTML-E-Mail
  (Bild eingebettet) und auf dem Dashboard; WhatsApp und Exporte zeigen Links als
  „Text (Adresse)“ und lassen Bilder weg. Strg+Klick öffnet einen Link im Feld.

### Geändert

- **📐 Tabellen einheitlich ausgerichtet** — In allen Tabellen stehen Text, Zahlen und
  Spaltenüberschriften linksbündig; nur Währungsbeträge sind rechtsbündig. Gilt auch für die
  Wertungseingabe.
- **📜 Urkunde** — Die Platzzahl ist größer und sitzt genau mittig im Siegel; das Siegel steht
  näher am Namen. Vor dem Datum steht der Veranstaltungsort des Turniers, ohne Ort der Ort des
  Vereins.
- **📅 Kalender** — Auch in der Jahresansicht öffnet ein Doppelklick auf einen Tag den
  Turnier-Assistenten mit diesem Datum.
- **📦 Inventar** — „Reparaturkosten“ heißen jetzt „Instandhaltungskosten“.
- **⚙️ Einstellungen** — Unter Turnierverwaltung → Allgemein ist der Kasten „Inventarkategorien“
  so groß wie „Druckfarben“.
- **📏 Regelwerk-Dialog** — Zwei Tabs: *Allgemein* (Bezeichnung bis Zonen) und
  *Optionen* (Nachschuss, Zusatzwertungen, Gleichstand, Stechen); kleinere Standardgröße,
  Beschreibung sechs Zeilen hoch.
- **✍️ Formatierungsleiste** — sitzt jetzt bündig im Textfeld (Trennlinie zum Text, gerahmte
  Schaltflächen mit Hover, Symbole für Aufzählung, Nummerierung, Link und Bild); der Link-Dialog
  ist deutsch beschriftet und breiter. Kursiv erscheint jetzt auch mit den Schriften Inter und
  Source Sans 3 im PDF (kursive Schnitte liegen bei). Bisherige Texte mit `**`-Mustern aus Platzhaltern (maskierte IBAN) bleiben
  unberührt, weil Platzhalterwerte erst nach der Formatierung eingesetzt werden.
- **📊 Export** — Formatierte Texte (z. B. Turnier-Notizen) kommen in Excel als
  Zellformatierung (fett, kursiv, durchgestrichen) an, in CSV/OpenDocument als reiner Text
  ohne Markierungszeichen.
- **🧙 Turnier-Assistent** — Felder, die per Haken ein- oder ausgeblendet werden
  (Startgruppen, Einschießbereich), lassen die übrigen Felder an Ort und Stelle; der Platz bleibt
  reserviert.

### Behoben

- **✉️ E-Mail-Entwürfe in Outlook** — Umlaute werden richtig dargestellt, im Text stehen keine
  „=“ mehr anstelle von Buchstaben oder Punkten.
- **👥 Teilnehmer** — In der Phase Anmeldung sind E-Mail und WhatsApp im Kontextmenü wieder
  verfügbar.

## [2026.11.7] – 2026-11-22

### Hinzugefügt

- **🧱 Konfigurierbare Tabellenspalten** — In allen Listen (Teilnehmer, Einschreibung,
  Ergebnisse, Schützen, Mitglieder, Inventar, Turniere, Regelwerke, Bogenklassen, Preise,
  Startgebühren, Helfer, Zeitplan, Parcours, Material, Wertungszettel-Vorlagen) öffnet ein
  Rechtsklick auf die Kopfzeile die Spaltenauswahl: Standardspalten bleiben immer sichtbar,
  weitere vorhandene Felder (z. B. E-Mail, Telefon, Geburtsdatum, Zahlungsdatum, Anschrift und
  Bankdaten der Mitglieder) lassen sich einblenden. Alle Spalten lassen sich per Drag & Drop
  umsortieren. Die Einstellung wird je Tabelle auf dem Rechner gespeichert (nicht im Backup);
  die Suche berücksichtigt nur sichtbare Spalten.
- **🔗 Ausschreibungslinks mit QR-Code** — Auf dem Turnier-Dashboard lassen sich in jeder Phase
  Links zur bereits veröffentlichten Ausschreibung hinterlegen (Website, Facebook, Instagram,
  Mein Bogenturnier oder frei benannt), auch mehrere je Plattform. Jeder Link bekommt einen
  QR-Code für Flyer, Infostand oder weitere Posts; ein Klick darauf zeigt ihn groß. Der Dialog
  zeigt beim Tippen eine QR-Vorschau. Bearbeiten und Löschen per Rechtsklick. Die Links sind
  unabhängig vom Ausschreibungs-PDF und den Phasen, werden nicht geprüft und sind im Backup
  enthalten. Neues Datenbankschema 0043.
- **📅 Turnier direkt im Kalender anlegen** — Rechtsklick auf einen Tag (Jahres-, Monats- und
  Wochenansicht, „Neues Turnier am …“), Doppelklick auf einen Tag (Monats- und Wochenansicht)
  oder „Neues Turnier“ oben rechts in der Tagesansicht öffnet den Turnier-Assistenten mit diesem
  Datum.
- **🏷️ Watermark auf allen Ausdrucken** — Jedes PDF trägt unten rechts das BowTally-Logo, den
  Schriftzug „sponsored by BowTally“ und einen kleinen QR-Code zum Repository (auch anklickbar).
  Alle Ausdrucke haben jetzt dieselbe Fußzeile: links „Erstellt am:“ mit Zeitstempel (bisher
  „Erstellt mit BowTally“ und nur auf Ergebnisliste und Regel-PDF), mittig die Seitenzahl, rechts
  das Sponsoring. Die Urkunde trägt nur das Sponsoring; Unterschriften und Ort/Datum sitzen dort
  etwas höher.
- **📜 Urkunde per E-Mail** — Beim Ergebnisversand bekommen Podiumsplätze zusätzlich ihre eigene
  Urkunde als PDF angehängt (Option im Versanddialog, standardmäßig an).
- **🖨️ Druckfarben einstellbar** — Unter Einstellungen → Turnierverwaltung → Allgemein (neben den
  Inventarkategorien) legen eigene Druckfarben
  (Hauptfarbe, Sekundärfarbe, sekundärer Text, Rahmenlinien) die Farben aller PDF-Ausdrucke fest,
  unabhängig vom App-Theme. Beim Update werden die bisherigen Oberflächenfarben übernommen.

### Behoben

- **🖼️ Logo allein speicherbar** — Wurde in den Einstellungen nur das Vereinslogo gewählt oder
  entfernt, blieb „Speichern“ inaktiv. Die Logo-Änderung zählt jetzt als ungespeicherte Änderung.
- **💬 WhatsApp-Zuordnung richtig erkannt** — Die Einstellungen zeigten „Nicht zugeordnet“, obwohl
  WhatsApp Desktop dem Linktyp `whatsapp` zugeordnet war: Windows 11 speichert die Wahl nicht mehr
  im klassischen Registry-Schlüssel. BowTally fragt jetzt Windows direkt, welche App den Link
  öffnet.
- **☑️ Multi-Select für Disziplinen/Sportgerät repariert** — Die Mehrfachauswahl zeigte die
  gewählten Werte im Feld nicht an, Änderungen lösten kein Speichern aus und wurden nicht
  gespeichert. Ursache: Das benutzerdefinierte Widget fehlte das `valueChanged`-Signal, und das
  Formular erkannte Änderungen nicht. Behoben durch eine eigene `MultiSelectCombo`-Klasse mit
  `valueChanged`-Signal sowie Ergänzung im Form-Framework.
- **🏆 DSQ/Withdrawn/Waitlisted werden im Ranking ignoriert** — Disqualifizierte, zurückgezogene
  und wartelistete Teilnehmer erscheinen nicht mehr im Ranking, selbst wenn sie Ergebnisse haben.
  Nur Teilnehmer mit Status *registriert*, *bestätigt*, *eingecheckt* oder *DNF* werden gewertet.
- **🎯 top_hits_first Tie-Break nur in per_target-Modus** — Die Einstellung „Top-Hits zuerst“
  wirkt jetzt nur noch im per_target-Modus, da dort einzelne Schüsse mit Zoneninformation
  gespeichert werden. In total_only- und per_round-Modus werden nur aggregierte Punkte
  gespeichert, daher hat die Einstellung dort keine Auswirkung (Shortcut).
- **💉 Formula Injection in CSV/XLSX/ODS-Export verhindert** — Felder, die mit `=`, `+`, `-` oder `@`
  beginnen, werden beim Export mit einem vorangestellten `'` geschützt, damit Excel/LibreOffice
  sie nicht als Formeln ausführt.
- **💰 Geldwerte als Decimal statt Float** — Alle Geldfelder (Beiträge, Gebühren, Preise, Preise,
  Reparaturkosten) verwenden jetzt `Numeric(8,2)` statt Float, um Rundungsfehler bei Summen
  (z. B. in Abschlussberichten) zu vermeiden.
- **📥 Import prüft Mitgliedsbeitrag auf Negativwerte** — Ein Import (CSV/Excel) mit negativem
  Beitrag wird nun abgelehnt statt stillschweigend akzeptiert.
- **🔐 Updater: TOCTOU-Lücke geschlossen** — Der Installer wird nun in eine zufällige, pro
  Download eindeutige Temp-Datei geschrieben (`tempfile.mkstemp`), bevor die Prüfsumme geprüft
  und der Installer mit UAC-Rechten gestartet wird. Das verhindert einen Race-Condition-Angriff
  durch lokale Prozesse.
- **🔐 Backup-Passwort wird beim Öffnen der Einstellungen geladen** — Das Passwort wird aus dem
  Keyring (oder Base64-Fallback) vorgeladen und bleibt erhalten; leeres Passwort führt nicht
  mehr zu Fehlern beim Backup-Erstellen.
- **🧹 Cleanup-Retry-Logik im Updater repariert** — Die temporäre Installer-Datei wird nicht
  mehr sofort gelöscht, falls der Löschversuch fehlschlägt; der Retry-Marker bleibt für den
  nächsten App-Start erhalten. Zudem blockiert der Cleanup nicht mehr 2 Sekunden den GUI-Thread
  (`QTimer.singleShot` statt `time.sleep`).
- **📝 create_due_payments() dokumentiert Intervall-Wechsel-Duplikate** — Ein Wechsel der
  Zahlungsintervalls eines Mitglieds zwischen zwei Aufrufen kann eine zweite offene Zahlung
  erzeugen, da die Perioden-Bezeichnung (Jahr/Halbjahr/Quartal/Monat) wechselt.
- **🗑️ Aufräumarbeiten** — Verwaiste Migrations-Datei im Repo-Root gelöscht; verirrte
  Log-Dateien entfernt.

### Geändert

- **🧭 Turnier-Dashboard neu angeordnet** — oben Aktuelle Phase, Zeitplan und
  Ausschreibungslinks; darunter Teilnehmer und Klassen (ab der Phase Schießen mit dem
  Ergebnisfortschritt dazwischen); unten Einnahmen und Material über zwei Spalten.
- **🗄️ Datenbankschema sichtbar** — Die Schemaversion der Datenbank (Alembic-Revision, unabhängig
  von der App-Version) steht in der Statusleiste neben dem Datenbankpfad, im Dialog „Über BowTally“
  und auf dem Startbildschirm unter der Versionsnummer.
- **🏭 Build mit Versions-Bump** — `build\build.bat` ruft als ersten Schritt `bump-version.ps1` auf.
  Der Bump committet die Versionsdateien, setzt den Tag `vX` und pusht beides; bei nicht
  committeten Änderungen oder vorhandenem Tag bricht er ab. Ohne Versionswechsel (`Q`) wird
  einfach gebaut.
- **💾 Backup-Aufbewahrung nach Anzahl** — Statt der letzten 30 Tage bleiben jetzt die neuesten
  N Backups je Zielordner erhalten (Einstellungen → Backup → „Anzahl aufbewahren“, Standard 30).
  Ältere werden nach jeder Sicherung gelöscht – lokal, im Netzwerk und jetzt auch in Nextcloud.
- **📜 Urkunde mit beiden Vorständen** — Unterschriftszeilen für 1. und 2. Vorsitzende/n mit Namen
  aus dem Vereinsvorstand; Ort und Datum stehen mittig darüber. Das Vereinslogo erscheint oben,
  sofern im Vereinsprofil hinterlegt.
- **📊 Dashboard-Kacheln** — Alle Kacheln zeigen ein farbiges Symbol. Regelwerke und Bogenklassen
  zeigen die Anzahl Standard und eigene, das Turnierarchiv die Zahl der abgeschlossenen von allen
  Turnieren. Aktive Turniere zeigen die Gesamtzahl und die Entwürfe; Mitglieder zählt alle aktiven
  Mitglieder (bisher nur Helfer) mit Turnierhelfern und inaktiven. Ohne Schützen steht auf der
  Schützen-Kachel jetzt „noch keine Schützen“ statt „noch keine Vereine“.
- **⚙️ WhatsApp-Einstellungen aufgeräumt** — Der Button heißt kurz „App zuordnen …“ und ist so breit
  wie die Auswahl darüber; statt des Hinweistexts führt ein Link in die Hilfe.

## [2026.11.6] – 2026-11-21

### Hinzugefügt

- **💬 WhatsApp-Kontakt** — An sechs Stellen öffnet BowTally neben der E-Mail auch einen
  WhatsApp-Chat mit vorausgefülltem Text (Click-to-Chat `wa.me`, keine Business-API, keine neue
  Abhängigkeit): Anmeldebestätigung, Zahlungserinnerung und Startunterlagen (Teilnehmer,
  Rechtsklick), Wartelisten-Benachrichtigung, Helfer-Bestätigung und Datenauskunft (Mitglieder).
  Telefonnummern werden lokal ins internationale Format gebracht (z. B. `0171 1234567` →
  `+491711234567`); ungültige oder fehlende Nummern werden gemeldet. Mehrere Empfänger arbeitest
  du in einem Dialog nacheinander ab (Status Offen / Geöffnet / Bestätigt / Übersprungen, kein
  automatisches Weiterschalten). Die sechs Texte pflegst du unter Einstellungen →
  Turnierverwaltung → **WhatsApp-Vorlagen**. Ergebnisversand und Turnier-Ankündigung bleiben
  reine E-Mail-Funktionen, weil WhatsApp-Links keine Anhänge übertragen. Mit „WhatsApp öffnen
  mit“ wählst du zwischen WhatsApp-App (`wa.me`) und WhatsApp Web im Browser – Letzteres hilft,
  wenn Windows dem Link `whatsapp://` keine App zugeordnet hat. Die Einstellungen zeigen, ob der
  Linktyp `whatsapp` zugeordnet ist; **WhatsApp Desktop zuordnen …** öffnet die
  Windows-Einstellungen direkt bei den Standard-Apps von WhatsApp Desktop.

- **➕ Neuer Schütze direkt im Turnier** — Im Tab Teilnehmer legt der Button **Neuer Schütze**
  (links neben „Schütze zuweisen“) einen Schützen in den Stammdaten an und weist ihn gleichzeitig
  dem geöffneten Turnier zu.
- **🪪 Passnummer statt Mitgliedsnummer** — Schützen haben ein neues Feld Passnummer (auch in
  Suche, Import und Export). Die Mitgliedsnummer entfällt bei den Schützen;
  vorhandene Werte werden in eine leere Passnummer übernommen (auch beim Wiederherstellen älterer
  Backups). Die Mitgliedsnummer der Mitgliederkartei bleibt unverändert.

### Geändert

- **📅 Datumsfelder mit direkter Eingabe** — Alle Datumsfelder zeigen die Maske `__.__.____`;
  ein Klick ins Feld erlaubt die direkte Eingabe, der Kalender öffnet über das Symbol rechts
  (oder F4). Unvollständige oder ungültige Daten werden als Fehler angezeigt.
- **⏰💶 Uhrzeit- und Betragsfelder vorformatiert** — Uhrzeiten (Helfer-Einsätze, Startzeiten,
  Einschreibung/Schießbeginn) zeigen die Maske `__:__`, Beträge (Startgebühren, Preise, Inventar,
  Reparaturkosten, Zahlungen) die Maske `__,__ €`. Wer mehr als zwei Stellen vor dem Komma tippt,
  bekommt automatisch weitere Stellen (bis `____,__ €`); ein Komma oder Punkt springt zu den Cent.
  Außerhalb der Bearbeitung steht der Betrag formatiert da, z. B. `20,00 €`.
- **🔒 Helfer nach der Ergebnisliste gesperrt** — Ist die Ergebnisliste erstellt oder das
  Turnier abgeschlossen, lassen sich Helfer nicht mehr anlegen, zuweisen, bearbeiten oder
  entfernen. Drucken, Export und Bestätigungs-Mail bleiben möglich.
- **🏞️ Parcours-Beschreibung automatisch** — Im Turnier-Assistenten entfällt der Button
  „Parcours-Beschreibung übernehmen“; die Beschreibung aus den Einstellungen wird automatisch in
  „Hinweise zum Parcours“ eingetragen, solange das Turnier dort noch nichts stehen hat.
- **🔢 Ergebniseingabe nur Zahlen** — In Runden- und Gesamteingabe werden nur Ziffern
  angenommen, auch beim Einfügen.
- **🏷️ Wertungsmodi umbenannt** — Im Turnier-Assistenten heißen die Wertungsmodi jetzt
  „Zielwertung“ (bisher „Pro Ziel“), „Rundenwertung“ und „Gesamtwertung“ (bisher
  „Nur Gesamtpunkte“).
- **🔢 Startgruppen automatisch** — Die Startgruppen ergeben sich aus maximaler Teilnehmerzahl
  geteilt durch die neue Einstellung *Teilnehmer pro Gruppe* (Turnierverwaltung → Allgemein →
  Verhalten, Standard 5), aufgerundet: 120 Teilnehmer bei 5 pro Gruppe ergeben die Gruppen
  1 bis 24. Ohne Begrenzung sind 1 bis 10 vorbelegt. Das Feld bleibt änderbar, eigene Eingaben
  werden nicht überschrieben, bestehende Turniere behalten ihre Gruppen. Ist die Auslosung
  angehakt, ist das Feld ausgeblendet. Unter dem Feld führt ein Link zur Erklärung in der Hilfe.
- **🏹 Bogenklassen im Turnier-Assistenten** — Standard-Klassen stehen zuerst, danach die
  eigenen, jeweils alphabetisch von links nach rechts. Die neue Option „Nur eigene Klassen
  anzeigen“ (angehakt, sobald es eigene Klassen gibt) blendet die Standard-Klassen aus.
- **💬 Infofenster oben rechts** — Hinweise und Bestätigungen (z. B. „Gespeichert“, „Vereinsdaten
  übernommen.“) erscheinen in der ganzen App oben rechts statt unten rechts, wo sie Schaltflächen
  verdecken konnten; neue Meldungen stehen oben, ältere rücken nach unten.
- **✉️ Einheitliche Sende-Texte** — Alle Sende-Aktionen nennen den Weg: z. B. „Datenauskunft per
  E-Mail senden“ / „Datenauskunft per WhatsApp senden“, „Anmeldebestätigung per E-Mail senden“,
  „Bestätigung per WhatsApp senden“ (Helfer), „Benachrichtigung per E-Mail senden (n)“ (Warteliste)
  und „Ergebnisse per E-Mail senden“ (Auswertung).
- **📝 Einschießbereich zweizeilig** — Das Feld im Tab „Fristen und Zeiten“ ist jetzt ein
  zweizeiliges Textfeld.
- **📊 Teilnehmerzahl im Tab Konfiguration** — Maximale Teilnehmerzahl und Auslastung stehen im
  Turnier-Assistenten jetzt im Tab 2 „Konfiguration“ unter dem Wertungsmodus statt im Tab
  „Fristen und Zeiten“.
- **✅ Einschreibung kompakter** — Suchfeld, „Einchecken“ und „Als Walk-in erfassen“ stehen
  rechtsbündig in derselben Zeile wie Zähler und Kapazitätsbalken.

### Behoben

- **👥 Keine doppelten Teilnehmer** — Ein Schütze kann nur einmal am Turnier teilnehmen. Geprüft
  wird über den Schützen-Datensatz (abgesichert durch einen eindeutigen Datenbank-Index) und
  zusätzlich über den Namen, da die Passnummer keine Pflichtangabe ist; gleichnamige Personen
  unterscheidet das Geburtsdatum. Das gilt für Zuweisen, Import (auch doppelt in der Datei),
  Walk-in und „Neuer Schütze“. Eine Passnummer erkennt einen Schützen nur noch zusammen mit dem
  passenden Namen.
- **📥 Import-Dialog** — Der Dialog zur Spaltenzuordnung brach beim Öffnen ab (fehlender Import).

## [2026.11.5] – 2026-11-17

### Hinzugefügt

- **📎 Dokumente und Notizen als eigene Tabs** — Im Schützen-Dialog haben Notizen und Dokumente je
  einen eigenen Tab, im Mitglieder-Dialog die Dokumente. Dokumente zu Schützen sind neu und
  werden wie die Mitglieder-Dateien im Datenordner abgelegt und in Backup und Restore gesichert.
  Das Notizfeld nimmt die halbe Höhe des Tabs ein.
- **🔗 Helferhistorie mit Turnier-Verknüpfung** — Ein manueller Einsatz lässt sich mit einem
  bestehenden Turnier verknüpfen (Name und Datum werden vorbelegt). Pro Mitglied und Turnier gibt
  es nur einen Eintrag; verknüpfte manuelle Einträge bleiben bearbeitbar und löschbar. Das
  Formular „Einsatz hinzufügen“ öffnet größer.
- **🧾 Inventar: Aktiv-Flag und Reparatur-Rechnung** — Artikel lassen sich aktiv/inaktiv setzen,
  die Liste blendet über „Aktives Inventar anzeigen“ (Standard: angehakt) inaktive aus. Inaktive
  Artikel zählen nicht im Inventar-Gesamtwert und stehen nicht im Parcours-Material. Zu einer
  Reparatur lässt sich eine Rechnung hinterlegen; sie liegt in den Dokumenten des Artikels und ist
  in der Reparatur verlinkt. Reparaturkosten von 0 € sind nicht zulässig.
- **🛠️ Logging-Modus** — Unter Einstellungen → System → Erweitert stellst du das Detailniveau der
  Logdatei ein: Info (Standard), Warnung oder Debug. Debug muss nach einer Warnmeldung bestätigt
  werden. Der Modus ist im Backup enthalten und wird beim Start angewendet. **Logfile öffnen**
  öffnet die Datei `app.log`.
- **🔄 Neustart nach Wiederherstellung** — Nach einem erfolgreichen Restore startet der Button
  „Jetzt neu starten“ die App mit einem Klick neu.
- **⬆️ Neue Version prüfen im Info-Dialog** — Neben „Schließen“ sucht der Button „Neue Version
  prüfen“ wie in den Einstellungen sofort nach einem Update.
- **🔤 Mitgelieferte Schriften** — Open Sans (Standard), Inter und Source Sans 3 (SIL OFL 1.1)
  gehören jetzt zum Programm und stehen auf jedem Rechner zur Verfügung. Die Schriftart wählst du
  unter Einstellungen → System → Allgemein in einer Auswahlliste (zusätzlich Segoe UI); sie gilt
  für die Oberfläche und die PDFs. Nach einem Wechsel der Schriftart (und ebenso der
  Navigations-Reihenfolge) fragt BowTally, ob es sofort neu starten soll („Jetzt neu starten“ oder
  „Später manuell“). Eine früher frei eingetragene Schrift bleibt erhalten. In
  E-Mails folgen auf die gewählte Schrift Segoe UI, Arial und Sans-Serif als Ersatz. Die Auswahl
  ist im Backup enthalten, die Schriftdateien sind Teil des Programms. Lizenzen:
  `docs/THIRD-PARTY-NOTICES.md`.

### Geändert

- **📦 Inventar neu aufgebaut** — Ein Artikel-Dialog mit den Tabs Stammdaten, Notizen, Dokumente und
  Reparaturkosten ersetzt die bisherigen Listen für Scheiben und 3D-Ziele. Artikel haben
  Kategorie, Größe, Shop-Link, Einzelpreis, Bestand und einen berechneten Gesamtpreis. Die
  Inventarkategorien werden in den Einstellungen gepflegt, die Liste lässt sich nach Kategorie
  filtern. **Das bisherige Inventar wird nicht übernommen**, der Bestand startet leer.
- **🗺️ Parcoursplan mit Material** — Im Parcours gibt es den Unter-Tab „Material“: Artikel mit
  Parcoursplanungs-Flag mit angeforderter Menge (Anzeige, ob der Bestand reicht) und turnierbezogene
  Einmalposten. Das Haupt-Dashboard zeigt den Inventar-Gesamtwert, das Turnierdashboard
  „Kosten Einmalartikel“ und „Warenwert Bestandsinventar“ getrennt. Backup, Restore, Import und
  Export enthalten die neuen Daten.
- **🎯 Parcours-Planung: „Ziele“** — „Neue Scheibe“ heißt jetzt „Neues Ziel“ (Button, Formular,
  Tab „Ziele“), der Druck „Scheibenplan“ heißt „Zielplan“. Im Formular steht statt des Hinweistexts
  zur Gruppengröße ein Link zur Hilfe. Die Formulare für Ziele und Material sind größer. In der
  Teilnehmerliste hat der Burger-Button zum Suchfeld den normalen Abstand.
- **📜 Logbuch als Tabelle** — Das Logbuch zeigt die Einträge als kompakte Tabelle (Zeit, Typ,
  Meldung, Kontext) mit einer Zeile je Eintrag, damit mehr auf eine Seite passt (100 je Seite).
- **⚙️ Einstellungen neu gegliedert** — „Druck“ und „Inventarkategorien“ stehen unter
  Turnierverwaltung → Allgemein, „Druck & Listen“ heißt „Textvorlagen“. „Oberfläche“ und
  „Navigation“ stehen als gleich breite Blöcke unter System → Allgemein.
- **❔ Einstellungen mit Hilfe-Links** — Die Hinweistexte bei Bankdaten, E-Mail-Vorlagen
  (Platzhalter), Textvorlagen, Inventarkategorien und Erweitert sind durch Links zur Hilfe ersetzt;
  bei den Textvorlagen steht der Link oben. Die Platzhalter stehen vollständig in der Hilfe
  (Referenz), neu ergänzt ist `{daten}` der Datenauskunft.
- **🔍 Einheitliche Suchfelder** — Alle Suchfelder sind gleich breit (300 px) und zeigen den
  gleichen Text „Suche (Strg+F) …“. Was durchsucht wird, steht im Tooltip. Das Logbuch nutzt jetzt
  das gleiche, breitere Suchfeld mit Lupe und Löschen-Button. In Einstellungen und Hilfe
  springt Strg+F ins Suchfeld.
- **🎨 Dialoge und Menüs** — Speichern ist blau und wird bei Änderungen rot (auch in den
  Einstellungen). Abbrechen und Schließen sehen aus wie die Bearbeiten-Buttons, Preisfelder haben
  wie die anderen Eingabefelder runde Ecken. Menü-Icons für Bearbeiten (gelb) und Löschen (rot),
  „Datenauskunft senden“ hat ein Icon. „Als inaktiv markieren“ und „Datenauskunft senden“ stehen
  in der Mitgliederliste nur noch im Rechtsklick-Menü, im Inventar gibt es dort
  „Aktivieren/Deaktivieren“. Dialoge mit mehreren Tabs haben einheitlich Abstand zwischen
  Tab-Leiste und erstem Feld. Kurze Felder (Telefon, PLZ, Mitgliedsnummer) sind so breit wie die
  Dropdownboxen. Der Standard-Stern bei den Regelwerken ist gelb, der Einstellungsdialog ein
  Drittel breiter und der Passwortdialog beim Restore zeigt „Abbrechen“. Teilnehmer, Check-in,
  Eingabe und Ergebnisse haben zwischen Steuerleiste und Liste den gleichen Abstand wie die
  anderen Listen. In der Einschreibung haben „Einchecken“ und „Als Walk-in erfassen“ wieder die
  normale Größe, und in Eingabe und Auswertung grenzen die Filter-Tabs direkt an die Tabelle. Im
  Tab Helfer stehen „Exportieren“ und „Helferliste drucken“ oben rechts im Seitenkopf: Suche,
  Exportieren, Helferliste drucken, Aus Mitgliederkartei, Neuer Helfer.
- **☁️ Nextcloud ist ein Backup-Ziel** — README, Datenschutzerklärung und Hilfe sprechen jetzt von
  „Nextcloud-Backup“ statt „Nextcloud-Sync“ und stellen klar: Nextcloud dient nur als Speicherziel
  für Backups (Upload), es gibt keinen Abgleich zwischen Geräten und kein Herunterladen durch
  BowTally.

### Behoben

- **🪟 Kleine Fenster beim Start** — Beim Programmstart blitzten über dem Splash kurz mehrere
  kleine Fenster auf. Sie entstanden durch Buttons der leeren Listen, die vor dem Einbau ins Layout
  sichtbar geschaltet wurden.
- **📜 Aktuelle Lizenz im Info-Dialog** — Der Info-Dialog zeigte eine veraltete Lizenz-Kopie aus
  dem Programmpaket. Er liest jetzt die vom Installer abgelegte Lizenz im Installationsordner
  (`LICENSE.txt` oder `docs\LICENSE.txt`), das Programmpaket enthält die aktuelle `LICENSE`.
- **⬆️ Update aus der App startet den Installer** — „Jetzt aktualisieren“ brach mit „Installer
  konnte nicht gestartet werden: [WinError 740] Der angeforderte Vorgang erfordert erhöhte Rechte“
  ab, weil der Installer Administratorrechte braucht. BowTally startet ihn jetzt mit der
  Windows-Abfrage; lehnst du sie ab, bleibt die App geöffnet und das Update wird nicht installiert.
  Von 2026.11.4 oder älter muss der Installer einmalig von Hand gestartet werden.

## [2026.11.4] – 2026-11-17

### Hinzugefügt

- **👥 Mitglieder-Stammdaten** — Die Helfer-Stammdaten sind zu Mitglieder-Stammdaten
  ausgebaut (Hauptmenü „Mitglieder"): Mitgliedsnummer, Adresse, Mitglied seit/gekündigt zum,
  Geburtstag, Einwilligung zur Datenverarbeitung (Warnung statt Sperre), Bankverbindung mit
  IBAN-Prüfziffer und SEPA-Mandat sowie eine Helferhistorie (Tab nur bei „Ist Helfer“), Notizen und
  Dateien in einem eigenen Tab. Bestehende Helfer und Turnier-
  Zuordnungen werden einmalig migriert (vorher entsteht automatisch eine Kopie
  `bowtally.db.pre-migration-<Revision>`). Bankdaten erscheinen in keinem Export.
- **📨 Datenauskunft** — Statt „E-Mail senden" öffnet die Mitgliederliste jetzt einen Mailentwurf
  „Datenauskunft senden" mit allen gespeicherten Daten des Mitglieds (Art. 15 DSGVO). Die IBAN
  ist bis auf die letzten vier Stellen durch Sternchen ersetzt. Der Text ist unter
  Einstellungen → E-Mail-Vorlagen → Datenauskunft anpassbar (Platzhalter `{daten}`).
- **🎯 Kills und X-Treffer je Regelwerk** — Im Regelwerk lassen sich „Kills zählen“ und „X-Treffer
  zählen“ ein- und ausschalten, jeweils mit „Bei gleicher Punktzahl gewinnt die höhere Anzahl“.
  Kills zählen nur bei der neuen Regelwerk-Disziplin „3D-Parcours“, X-Treffer nur bei „Scheibe“
  (bei bestehenden Regelwerken aus dem Namen abgeleitet).
  Bei „Gesamtwertung“ und „Pro Runde“ gibt es dafür eine Spalte neben den Punkten; sie erscheint
  auch in Ergebnisansicht und PDF. Die JSON-Eingabe „Sonderregeln“ ist durch Schalter ersetzt,
  die Tie-Break-Einstellung (englische Begriffe) wandert ins Regelwerk: Kills, X-Treffer, dann
  Treffer in der höchsten Wertung; bleibt es gleich, teilen sich Teilnehmer den Rang. Neu: „Diese
  Treffer vor Kills und X-Treffern prüfen“ (Reihenfolge je Regelwerk, z. B. DBSV-Außenrunde) und
  „Stechen erforderlich“ (Hinweis bei Gleichstand auf Platz 1–3 in Ergebnisansicht, PDF und beim
  Abschließen, passend zu IBO und IFAA).
- **📤 Regelwerke lesbar exportieren und importieren** — Statt JSON-Spalten enthält die Tabelle
  Disziplin, Schüsse je Ziel, Nachschuss, die Zonen als Text (`Kill-Zone = 11 [Kill]; Körper = 8`)
  und Ja/Nein-Spalten für Kills, X-Treffer und Treffer in der höchsten Wertung. Ältere Dateien mit
  JSON-Zonen lassen sich weiter importieren.
- **🥇 Stechen eintragen** — Bei Regelwerken mit „Stechen erforderlich“ erscheint in der Auswertung
  der Button „Stechen eintragen“: Punkte des Stechens je Teilnehmer, der höhere Wert gewinnt den
  Gleichstand. Sobald Werte eingetragen sind, zeigen Ergebnisansicht, Excel-Exporte und PDF eine
  Spalte „Stechen“. Gespeichert im Backup, bis zur Ergebnisliste änderbar; die Rückfrage beim Erstellen
  der Ergebnisliste warnt vor offenen Gleichständen.
- **🤝 Turnier-Helfer** — Neben „Neuer Helfer" (nur für das Turnier) gibt es „Aus
  Mitgliederkartei" (nur aktive Mitglieder mit Flag „Turnierhelfer"). Beim Abschluss eines
  Turniers wird die Helferhistorie der verknüpften Mitglieder automatisch ergänzt.
- **🔐 Backup mit Passwort** — Backups sind AES-256-verschlüsselte ZIP-Dateien. Das Passwort
  ist ein Pflichtfeld (manuell oder per „Passwort vorschlagen") und wird bei jeder
  Wiederherstellung abgefragt. Alte unverschlüsselte Backups und Backups mit Helfer-Struktur
  lassen sich weiterhin wiederherstellen (Format 2, alte Backups werden automatisch migriert).
- **📜 Urkunden – neues Layout** — Genau eine A4-Seite je Podiumsplatz und Klasse mit
  Doppelrahmen, Vereinslogo und -name, Siegel in Gold/Silber/Bronze, Name, Klasse, Punkten,
  Turniername sowie Unterschriftszeilen (Ort/Datum, 1. Vorstand). Zu lange Namen werden
  automatisch verkleinert.
- **💾 Backup als ZIP** — Enthält `backup.json` mit allen Tabellen (zusätzlich Aktivitätslog,
  Backup-Log, Turnier-Bogenklassen), das Vereinslogo und die Prüfdatei `bowtally.info`
  (Typ, App- und Schema-Version, Zeitstempel). Die Wiederherstellung validiert die Prüfdatei
  und legt das Logo wieder im Programmverzeichnis ab. Alte JSON-Backups werden nicht mehr
  importiert.
- **⚙️ Einstellungen – Speichern-Button** — „Speichern" ist grau und wird rot, sobald sich
  etwas geändert hat; beim Schließen mit ungespeicherten Änderungen erscheint eine Rückfrage.
- **📝 Notizen im Turnierdialog** — „Notizen (intern)" auf Seite 1 wird als Turniernotiz
  gespeichert. Im Dashboard und im Leitfaden (Phase „Abgeschlossen") erscheinen die Notizen
  jeweils in einer eigenen Box.
- **ℹ️ Über BowTally** — Changelog wird aus `CHANGELOG.md` geladen (Installation:
  `docs\CHANGELOG.md`), statische Links zu Changelog und Releases auf GitHub.
- **❓ Hilfe** — Von 8 auf 20 Abschnitte erweitert (u. a. Notizen, Backup, Updates,
  E-Mail-Versand, Helfer, Inventar, Logbuch).
- **✉️ E-Mail-Schriftart** — Alle E-Mail-Entwürfe mit Anhang verwenden die Schriftart aus
  Einstellungen → Oberfläche in Schriftgröße 10 pt; ist sie nicht installiert, gilt die Schriftart
  des Mailprogramms (die Größe bleibt 10 pt).

### Geändert

- **❓ Links zur Hilfe** — Statt langer Erklärtexte stehen im Regelwerk-Editor (Gleichstand und
  Zusatzwertungen) und bei den Backup-Einstellungen (Passwort) Links, die die Hilfe direkt am
  passenden Abschnitt öffnen. Die Links sind an der Checkbox-Spalte ausgerichtet.
- **⚙️ Einstellungen** — Der Dialog öffnet größer (1040 × 780, soweit der Bildschirm es zulässt), sodass
  auch das Backup-Tab ohne Scrollen passt. Eine früher gespeicherte, kleinere Größe wird einmalig ignoriert.

- **🖼️ Vereinslogo im Unterordner „logo“** — Das Logo liegt jetzt wie im Backup in `logo/` im Datenordner
  (Migration verschiebt ein vorhandenes Logo). Beim Wiederherstellen eines Backups zeigt das
  Vereinsprofil auf das wiederhergestellte Logo.

- **🧭 Menü „Regeln“** — Der Eintrag „Regelwerke“ in der Seitenleiste heißt jetzt „Regeln“.
- **🪟 Dialoge** — Formulare öffnen standardmäßig so groß, dass der gesamte Inhalt zu sehen ist
  (gespeicherte Dialoggrößen werden dafür einmalig zurückgesetzt). Im Mitglieder-Dialog steht der
  Button „Basisdaten übernehmen“ in der Zeile „Kontoinhaber“.

- **📏 Standard-Regelwerke nach den Verbandsregeln** — Gleichstandsregeln der eingebauten Regelwerke
  entsprechen jetzt WA, IBO, IFAA und DBSV (z. B. WA Halle: 10er, dann 9er, ohne X; IBO: 11er und
  Stechen; IFAA Feld: Stechen). Bei jedem Start werden die eingebauten Regelwerke daran angeglichen.
- **🗑️ Regelwerke ohne belegbare Quelle entfernt** — ASA 3D, NFAA 3D, 3D Standard 3-Pfeil, DBSV
  3D-Jagdrunde und Blasrohr Standard (Migration 0033). Nutzt ein Turnier eines davon, bleibt es als
  eigenes Regelwerk erhalten. Das Standard-Regelwerk für neue Turniere ist jetzt „3D Hunter (IBO)“.

- **🎯 „Pro Ziel“** — Der Wertungsmodus „Scheibenwertung“ heißt jetzt „Pro Ziel“; Meldungen und
  Hilfetexte sprechen von Zielergebnissen.
- **💾 Backup (Format 4)** — Die Regelwerk-Optionen (Disziplin, Zähler, Gleichstand) und die Dateien der
  Mitglieder (Ordner `member_files` im Datenordner) sind im Backup enthalten.
  Die überflüssige globale Einstellung „Tie-Break-Logik“ wurde entfernt (Migration) und
  wird beim Wiederherstellen alter Backups ignoriert. Backups der Formate 1 bis 3 lassen sich weiter
  wiederherstellen.
- **🏹 Eingebaute Regelwerke** — Zonen mit eindeutiger Bedeutung (Killzone, Miss, X) haben jetzt
  einen Typ, damit „Pro Ziel“ Kills, Fehlschüsse und X automatisch zählt.

- **🎯 Auslosung nur bei Bedarf** — „Auslosung durchführen" im Leitfaden, in der Rückfrage
  beim Phasenwechsel und „Auslosung …" im ⋮-Menü der Teilnehmer erscheinen nur, wenn die
  Auslosung im Turnierdialog gewählt wurde.
- **🙋 Helfer** — Der Tab „Helfer“ im Turnier zeigt nur noch die Helfer dieses Turniers; die
  Stammdaten stehen unter „Mitglieder“ in der Seitenleiste.
- **📑 Turnierdetails** — Die Tabs „Preise" und „Helfer" stehen direkt hinter „Teilnehmer".
- **🧙 Turnierdialog** — Seite 4: „Einschreibung ab", „Schießbeginn" und Einschießen stehen
  über der maximalen Teilnehmerzahl. Die Checkbox „Ausschreibung jetzt generieren" samt
  Footer-Rest auf Seite 8 entfällt.
- **🏁 Einschreibung** — Der Walk-in-Button bleibt auch bei erreichter Teilnehmerzahl nutzbar.
- **🏆 Preise** — Der Button „Preis- und Siegerliste" ist nur noch in der Auswertung zu finden.
- **🍔 Burger-Buttons** — Einheitlich quadratisch mit zentriertem Icon; Kontextmenüs setzen
  einen Trennstrich vor „Entfernen"/„Löschen".
- **🧭 Seitenleiste** — Trennlinie über „Einstellungen".
- **🚀 Erststart-Dialog** — Öffnet mittig über dem Hauptfenster, 15 % größer; „Abbrechen"
  beendet die Anwendung.
- **🔄 Update-Prüfung** — Netzwerk- und Serverfehler werden verständlich angezeigt.

### Behoben

- **🎯 Ergebniseingabe** — Bei „Rundenwertung“ und „Nur Gesamtpunkte“ fehlten Suche, Speichern-Button,
  Gruppen-Dropdown und Klassen-Tabs; die Leiste steht jetzt bei allen Wertungsarten über der Tabelle
  und filtert auch dort. Die Klassen-Tabs hängen wie in der Auswertung direkt über der Liste und
  zeigen die vollen Klassennamen; die Tabelle nutzt dieselben Abstände und Ausrichtungen.
- **👥 Mitglieder-Notizen** — Im Tab „Notizen“ steht das Label über dem Textfeld, das die volle Breite
  nutzt.
  Die Überschriften der Dateiliste und der Helferhistorie sind linksbündig.

- **📦 Excel „Turnier komplett“** — Das Blatt „Ergebnisse“ enthält jetzt auch bei „Rundenwertung“ und
  „Nur Gesamtpunkte“ die Werte, bei mehreren Runden alle Runden, dazu die Kill-/X-Spalten; die
  „Rangliste“ nennt Kills/X.
- **💾 Wiederherstellung** — Eingebaute Regelwerke werden über ihren Namen zugeordnet (ihre Nummern
  unterscheiden sich zwischen Versionen), Turniere und das Standard-Regelwerk behalten ihr Regelwerk.
  Entfernte Regelwerke kommen nur zurück, wenn ein Turnier sie nutzt; eigene Regelwerke
  überschreiben keine eingebauten mehr.

- **⚙️ Backup-Einstellungen** — Die Box „Backup-Speicherort“ staucht bei Nextcloud nicht mehr die
  Zeilen und schneidet keine Buttons mehr ab; der Tab scrollt bei kleinem Fenster.

- **⚙️ Einstellungen schließen** — „Schließen" ohne Änderungen tat nichts, und „Abbrechen" der
  Rückfrage schloss den Dialog trotzdem.
- **🎯 `use_draw` wurde nicht gespeichert** — Die Auslosungs-Option aus dem Turnierdialog
  ging beim Speichern verloren.
- **📑 Phasenwechsel** — Nach dem Ausblenden des aktiven Tabs bleibt dessen Nachfolger nicht
  mehr leer.
- **🎯 Ergebniseingabe** — Der Hinweis „unvollständige Zielergebnisse" beim Wechsel nach
  „Auswertung" und der Fortschritt in Leitfaden und Dashboard berücksichtigen jetzt die
  Wertungsart (Gesamtwertung: ein Wert, pro Runde: ein Wert je Runde) und mehrere Runden.
  Gesamt- und Rundenwerte akzeptieren nur Ziffern, ein abgelehnter Wert zeigt wieder den
  gespeicherten Wert, „Nur unvollständige" wirkt auch in diesen Tabellen, und das Spalten-Menü
  respektiert die Sperre nach der Ergebnisliste.

## [2026.11.3] – 2026-11-16

### Hinzugefügt

- **📜 Lizenztext** — Aus `docs/license.txt` im Erststart-Assistenten und im About-Dialog.
- **✉️ Ausschreibung per E-Mail** — Der Entwurf öffnet sich nach der PDF-Erzeugung (nicht mehr
  beim Anlegen des Turniers) mit dem PDF im Anhang (`.eml`).
- **✉️ Ergebnisversand** — Ergebnisliste als PDF-Anhang; Vorlage ohne Verweis auf die Website.
- **🏹 Schützen – „Ergebnisversand per E-Mail"** — Neues Feld `notify_results` (Migration 0025,
  nur mit E-Mail-Adresse aktivierbar); die Schützen sind im Empfängerdialog vorausgewählt.
- **🏆 Auswertung sperren** — Buttons erst nach dem Erstellen der Ergebnisliste aktiv, danach
  mit Rückfrage und nur lesbar; PDF im Export-Menü, „Als PDF speichern" entfällt.
- **📝 Tab „Notizen"** — Freitext je Turnier (Migration 0027, nach Abschluss nur lesbar), im
  Turnier-Export zusammen mit der Nachbesprechung.
- **📏 Turnierregeln und Teilnahmebedingungen** — Globale Texte im Tab „Turnierregeln"
  (Migration 0028), als PDF exportierbar und als Zusatzseite in der Ausschreibung.
- **🙋 Helfer in den Turnierdetails**, Hamburger-Menüs und Icons in allen Kontextmenüs.

### Geändert

- **🎯 „3D Standard 3-Pfeil"** ist das Standard-Regelwerk; „+ Runde" übernimmt die
  Standard-Pfeile.
- **🧙 Turnierdialog** — „Einschießen erlaubt" standardmäßig aus, Einschießbereich Pflicht,
  Schaltflächen „Vereinsdaten übernehmen" funktionieren wieder; Startgruppen sind bei
  Auslosung schreibgeschützt.
- **📑 Turnierdetails** — „Turnierdaten bearbeiten" ab Vorbereitung ausgeblendet; Parcours,
  Zeitplan und Preise in „Abgeschlossen" nur lesbar; Ergebniseingabe mit Filter links.
- **🔄 Update-Prüfung** — Button und Datum rechtsbündig; das Datum aktualisiert sich nach
  manueller Prüfung.

### Behoben

- **💾 Backup-Wiederherstellung** — FK-Fehler: Die temporäre Datenbank wird vor dem Import
  mit den Standarddaten befüllt.
- **📄 Ausschreibung** — Doppelter Block „Wichtige Hinweise" entfernt.

## [2026.11.2] – 2026-11-13

### Hinzugefügt

- **🔄 Automatische Updates** — Prüfung der GitHub-Releases, Update-Dialog mit Changelog-Auszug,
  Download mit SHA-256-Prüfsumme und stille Installation; in den Einstellungen abschaltbar,
  mit manuellem „Jetzt prüfen" und Datum der letzten Prüfung.
- **✉️ E-Mail-Vorlagen** — Überarbeitet mit weiteren Platzhaltern (u. a. Startgruppe, Startnummer,
  Zeiten, Kontoinhaber, Kontakt), Signatur mit Vereinslogo und neuer Vorlage für die
  Turnierausschreibung; Warteliste standardmäßig automatisch.
- **🚀 Erststart-Assistent** — Zweite Seite mit Lizenz, die akzeptiert werden muss.
- **📁 Dokumentation** — Benutzeranleitungen unter `docs/`, überarbeiteter Installer.

### Geändert

- **⚙️ Einstellungen** — Neue Seite „Allgemein" unter „System" (Update-Prüfung, Speicherorte),
  „Druck" heißt „Druck & Listen"; neue Standard-Reihenfolge der Seitenleiste.
- **📑 Phasenwechsel** — Bei ausgeblendetem Tab wird auf den ersten sichtbaren gewechselt.

### Behoben

- **🗄️ Migrationen** — Phase „Entwurf" (0006) und Vorlagen-Schlüssel (0023) werden idempotent
  angelegt; Standarddaten werden bei jedem Start ergänzt, sodass der Einstellungsdialog alle
  Felder zeigt.

## [2026.11.1] – 2026-11-02

### Hinzugefügt

- **📊 Dashboard – Draggable Tiles** — Die neun Module (Aktive Turniere, Nächstes Turnier,
  Archiv, Schützen, Regelwerke, Bogenklassen, Helfer, Inventar, Kalender) erscheinen als
  ziehbare Kacheln in einem 3×3-Raster. Die Reihenfolge wird per Drag & Drop verändert
  und dauerhaft gespeichert.
- **📊 Dashboard – Helfer, Inventar, Kalender** — Drei neue Kacheln zeigen Gesamtanzahl und
  Direktlink in die jeweilige Ansicht.
- **🗄️ Datenbank – Migration 0020** — Neue JSON-Spalten `tracked_specials` (in
  `scoring_rules`) und `specials` (in `scores`) als Grundlage für Kill- und X-Ring-Zählung.
  Alle 14 eingebauten Regelwerke erhalten beim Migrations-Lauf automatisch die passenden
  `tracked_specials`-Definitionen (Kill, X, 12-Ring, Miss je nach Format).

### Geändert

- **🎨 Seitenleiste** — Hintergrundfarbe entspricht jetzt dem App-Hintergrund. Nur die
  Trennlinie grenzt Sidebar und Inhalt ab.
- **📅 Kalenderansicht – Styling** — Tageszellen, Mini-Monate und die Ansichts-Umschaltknöpfe
  (Jahr/Monat/Woche) erhalten QSS-basierte Rahmenstile und Hover-Effekte statt nativer Qt-Rahmen.
- **📅 Kalenderansicht – Layout** — Monats-, Wochen- und Jahresraster füllen jetzt die
  verfügbare Fensterhöhe gleichmäßig aus (Row-Stretch statt trailing Spacer).
- **📅 Kalenderansicht – Heute-Highlight** — Der heutige Tag wird in Mini-Monaten mit
  Primary-Farbe hervorgehoben. Turnier-Badges zeigen Pointer-Cursor und emittieren
  Hover-Signale für die Turniervorschau.
- **⚙️ Einstellungen – Navigation** — Eintrag „Turniere" ergänzt. Auswahl-Highlight in
  Einstellungen und Hilfe nutzt jetzt volle Primary-Füllung statt Border-only.
- **📋 Leitfaden** — Dauerhaft aus der Seitenleiste ausgeblendet. Nur noch über den
  Turnier-Navigator erreichbar.

## [2026.10.9] – 2026-10-31

### Hinzugefügt

- **ℹ️ „Über BowTally"** — Im neuen Sidebar-Layout: linke Navigation mit vier Punkten
  (Über BowTally, Lizenz, Changelog, Tastenkürzel), gleiches Design wie Hilfe- und
  Einstellungs-Dialog.

### Geändert

- **💾 Backup-Format** — Backups werden jetzt als JSON-Datei gespeichert
  (`BowTally-Backup-YYYY-MM-DD-HHMMSS.json`) statt als ZIP. Das JSON enthält Metadaten
  (Version, Alembic-Schema) und alle Tabelleninhalte als Row-Dicts mit ISO-Datetime-Werten.
  Wiederherstellen aus JSON baut eine frische Datenbank via Alembic-Migrationen und
  importiert die Daten spaltenfiltriert. Alte ZIP-Backups können nicht mehr importiert werden
  (Hinweis-Dialog). Aufbewahrung berücksichtigt sowohl neue JSON- als auch alte ZIP-Dateien.
- **🎨 Design-Einstellungen** — Modus-Auswahl (Hell/System/Dunkel) in eigene GroupBox
  „Darstellung" eingebettet.
- **🔲 Wechselzeilen (Zebra-Striping)** — In allen Tabellen der App: Gebührentabelle und
  Rundentabelle im Turnier-Assistenten, Import-Vorschau, Helfer-Verlaufstabelle.
- **⚙️ Einstellungen – Navigation** — Listeneinträge erhalten abwechselnde Zeilenhintergründe
  und 36 px Mindesthöhe.
- **🧙 Turnier-Assistent** — Wizard-Stil auf `ModernStyle` umgestellt. Keine doppelte
  Trennlinie mehr über den Navigations-Buttons.
- **🧙 Turnier-Assistent Seite 4** — `setVerticalSpacing(8)` gilt jetzt einheitlich für alle
  Formular-Seiten. Zeitfelder „Einschreibung ab" und „Schießbeginn" zeigen `--:--`
  als Leer-Zustand.

## [2026.10.7] – 2026-10-31

### Hinzugefügt

- **📐 Parcours-Tab** — Im Turnier-Detail (ab Phase Vorbereitung): Nummer, Tier/Scheibe,
  Distanz, Pfeilstopp-Klasse, Geländetyp, maximale Gruppengröße und Helferhinweis je Ziel.
  Reihenfolge per Drag-and-Drop. Druckfunktionen **Aufbauplan** und **Scheibenplan** als PDF.
- **🗓️ Zeitplan-Tab** — Startgruppen mit Startzeit und geschätzter Dauer. Druckfunktion
  **Zeitplan-Aushang** als PDF.
- **📅 Jahreskalender** — Monatsraster mit allen Turnieren als farbige Badges nach Phase.
  Jahreswahl per Spinner. Klick auf ein Turnier öffnet es direkt. ICS-Export.
- **📋 Wertungszettel-Vorlagen** — Globale Verwaltung mit konfigurierbaren Spalten (Name, Typ,
  Breite) per Drag-and-Drop-Editor. Vier eingebaute Vorlagen: 3D-Standard, Feld-Standard,
  Halle 10-Ring, Blasrohr-Standard.
- **🎯 Auslosung** — Automatische Gruppeneinteilung: Gruppengröße, Rotation (sequenziell/zufällig),
  optional getrennt nach Bogenklasse. Weist Startgruppe, Startnummer und Startscheibe zu.
  Optional direkt im Anschluss Wertungszettel drucken.
- **🏆 Preise-Tab** — Preise je Turnier mit Rang, Name, Bogenklasse (optional), Beschreibung
  und Wert. Beim Klonen werden Preise mit übernommen.
- **📜 Urkunden-PDF** — Eine Seite je Podiumsplatz mit konfigurierbaren Textblöcken und
  Platzhaltern (`{name}`, `{klasse}`, `{platz}`, `{punkte}`, `{turniername}`, `{datum}`).
- **🥇 Preis- und Siegerliste** — Rangliste je Bogenklasse mit zugewiesenen Preisen als PDF.
- **📋 Starterfeld-Liste** — Alle aktiven Teilnehmer als PDF, sortierbar nach Startnummer oder
  Startgruppe.
- **📋 Gruppen-Aushang** — Eine Seite je Startgruppe mit Teilnehmerliste, Startscheibe und
  Scheibenübersicht als PDF.
- **📋 Leitfaden – Auslosung** — Neue Aufgabe „Auslosung durchführen" mit Direktlink in der
  Einschreibungsphase.

### Geändert

- **📋 Turnier kopieren** — Parcours-Ziele und Preise werden beim Klonen mit übernommen.
- **🏆 Auswertungs-Tab** — Neue Schaltflächen „Urkunden drucken" und „Preis- und Siegerliste"
  in der Button-Leiste (ab Phase Schießen).
- **👥 Teilnehmerverwaltung** — Menü „Weitere ▾" enthält jetzt „Auslosung …" und
  „Starterfeld drucken".

## [2026.10.6] – 2026-10-25

### Hinzugefügt

- **🗔 Modal-Dialoge für Stammdaten** — Bogenklassen, Regelwerke, Helfer und Schützen öffnen
  beim Anlegen und Bearbeiten eigenständige Dialoge statt einer Seitenleiste. Jeder Dialog
  enthält alle Felder, Pflichtfeldmarkierung, Inline-Validierung und Dirty-Check beim
  Schließen.
- **👷 Helfer-Bearbeitungsdialog** — Im globalen Modus wird die bisherige Turnierbeteiligung
  des Helfers als schreibgeschützte Tabelle angezeigt.
- **📐 Größe der Dialoge speichern** — Die Fenstergröße jedes Dialogs wird beim Schließen
  gespeichert und beim nächsten Öffnen wiederhergestellt.

### Verbessert

- **📐 Dialoge skalierbar** — Die Stammdaten-Dialoge sind frei per Maus skalierbar (zuvor
  feste Breite 560 px).
- **🔘 Schaltflächenreihenfolge** — In allen neuen Dialogen folgt „Abbrechen" rechts neben
  „Speichern" (Windows-Konvention).

### Behoben

- **❌ X-Button der Dialoge** — Das Setzen von `setWindowFlags()` nach der Konstruktion hat
  auf Windows den nativen Schließen-Button deaktiviert. Der Aufruf wurde entfernt.

## [2026.10.4] – 2026-10-25

### Hinzugefügt

- **🔁 Multi-Runden-Turniere** — Turniere können aus mehreren Runden bestehen. Drei
  Wertungsmodi: je Scheibe (`per_target`), je Runde (`per_round`) oder Gesamtwertung
  (`total_only`). Jede Runde hat eine eigene Bezeichnung, ein eigenes Regelwerk, Scheibenzahl,
  Pfeile und Entfernungstyp.
- **🧙 Turnier-Assistent – Konfigurationsseite neu** — Rundenstruktur direkt in einer Tabelle
  pflegen (Bezeichnung, Regelwerk, Scheiben, Pfeile, Entfernung). Zeilen per „+ Runde" ergänzen
  oder per Löschen-Button entfernen.
- **📏 14 integrierte Regelwerke** — Zu den drei eingebauten Regelwerken (IBO 3D, ASA 3D,
  WA 3D) kommen elf weitere: 3D Hunter (IBO), 3D Standard 3-Pfeil, Feldbogen IFAA
  (bekannte/unbekannte Entfernung), WA Halle 18 m (mit X-Ring-Tiebreak), Blasrohr Standard,
  DBSV 3D-Waldrunde, DBSV 3D-Jagdrunde, IBO 3D mit 12-Ring, NFAA 3D, WA Halle 25 m.
- **📋 Leitfaden** — Aufgabe „Rundenstruktur konfiguriert" in der Vorbereitungsphase.

### Behoben

- **☁️ Nextcloud-Backup** — HTTP 409 (Conflict) beim Erstellen bereits existierender Ordner
  wird jetzt korrekt ignoriert. Nextcloud weicht hier vom WebDAV-Standard ab (405 statt 409).

## [2026.10.1] – 2026-10-24

### Verbessert

- **✅ UX: Checkbox-Labels** — „Abgeschlossene Turniere anzeigen" und „Inaktive Schützen
  anzeigen" (präzisere Formulierungen).
- **💶 Leitfaden – Einnahmen** — Navigiert jetzt direkt zum Turnier-Dashboard statt zur
  globalen Übersicht.
- **🖱️ Rechtsklick-Menüs** — Tooltips entfernt. Bedingungen im Teilnehmer-Menü präzisiert
  (Bestätigen nur für Gemeldet/Warteliste, Zahlung nur bei hinterlegter Gebühr,
  DNS/Zurückziehen nur für aktive Teilnehmer).
- **❓ App-Hilfe** — Umbau von Tab-Widget auf geteilte Ansicht (Liste links, Inhalt rechts).
  9 Abschnitte auf 7 zusammengeführt. Neuer Abschnitt „Rechtsklick-Menüs".

## [2026.10.0] – 2026-10-24

### Hinzugefügt

- **👥 Vereinsvorstand-Tab** — Eigener Tab in den Einstellungen für alle fünf Vorstandsrollen
  (1./2. Vorsitzende/r, Kassenwart/in, Sportleiter/in, Bogenreferent/in) mit Vorname,
  Nachname, Telefon und E-Mail. Migration 0007 fügt die zehn neuen Spalten hinzu.
- **👥 Übernehmen-Button im Turnier-Assistenten** — Auf der Kontaktseite übernimmt ein Klick
  Name, Telefon und E-Mail der gewählten Vorstandsrolle direkt in das Formular.
- **👥 Standard-Kontaktperson** — Im Vereinsprofil-Tab wählbar, welche Vorstandsrolle bei
  neuen Turnieren als Kontakt vorbelegt wird.
- **❓ App-Hilfe (F1)** — Dialog mit Inhaltsverzeichnis und neun Abschnitten: Übersicht,
  Turniere, Schützen, Ergebnisse, Regelwerke, Einstellungen, Platzhalter-Referenz,
  Tastenkürzel, Backup.
- **🌟 Splash-Screen** — Beim Start: Vereinslogo, App-Name, Version, Fortschrittsbalken;
  passt sich dem hellen und dunklen Systemthema an.
- **❓ Hilfe-Eintrag** — In der Seitenleisten-Navigation (neben Einstellungen und Über BowTally).

### Geändert

- **📋 Turnier kopieren** — (vorher „Klonen") Aktion und Tooltip umbenannt.
- **⚙️ Einstellungsbeschriftungen** — Kurze, einheitliche Labels für Sprache, Schriftart,
  Papiergröße, Format, Tie-Break-Logik und Verwendungszweck. Alle Formular-Labels auf
  einheitliche Breite (130 px) ausgerichtet.
- **🔄 Wizard Nächste-Phase-Button** — Pfeilzeichen (›) aus dem Label entfernt.
- **❓ Hilfe-Symbol in der Statusleiste** — Öffnet jetzt die App-Hilfe statt das
  Tastenkürzel-Formular.
- **🎨 Theme-Umschalter** — Aus der Seitenleiste entfernt. Darstellung weiterhin in
  Einstellungen → Design änderbar.
- **❓ Oberes Hilfe-Menü** — Entfernt. Hilfe ist über F1, Statusleiste und Seitenleiste
  erreichbar.

### Entfernt

- **📝 Notizen-Feld** — Aus dem Vereinsprofil entfernt.
- **⌨️ Tastenkürzel-Formular** — Eigenständiger Dialog entfernt. Tastenkürzel sind jetzt
  in der App-Hilfe unter „Tastenkürzel" zu finden.

## [0.7.0] – 2026-10-20

### Hinzugefügt

- **🔄 Phase „Entwurf"** — Neue erste Phase vor der Ausschreibung. Neue Turniere starten im
  Entwurfsstatus; alle Daten frei bearbeitbar. Ab der Einschreibungsphase ist der
  Turnier-Assistent gesperrt. Migration 0006 fügt die Phase in bestehende Datenbanken ein.
- **📋 Turnier klonen** — Aus dem Aktionsmenü der Turnierliste: bestehendes Turnier als
  Vorlage klonen. Assistent startet vorausgefüllt; Teilnehmer und Ergebnisse werden nicht
  übernommen.
- **📊 Dashboard-Kachel „Turnierarchiv"** — Zeigt Anzahl abgeschlossener Turniere und führt
  per Klick zur Turnierliste.
- **💾 Automatisches Backup beim Beenden** — Neuer Schalter im Backup-Tab. Beim Schließen
  der App wird ein lokales ZIP-Backup erstellt, sofern ein Backup-Pfad gesetzt ist.
- **ℹ️ About-Dialog** — Neuer Eintrag „Über BowTally" in der Seitenleiste mit Versionsnummer,
  Kurzbeschreibung, GitHub-Link, Entwicklerinfo und Lizenzhinweis.
- **📜 Lizenz** — Eigene Nicht-Kommerzielle-Copyleft-Lizenz eingeführt.

### Geändert

- **📊 Dashboard-Kacheln neu geordnet** — Zeile 1: Aktive Turniere, Nächstes Turnier,
  Turnierarchiv. Zeile 2: Schützen, Regelwerke, Bogenklassen.
- **📊 Aktivitätspanel** — „Letzte Aktivität"-Panel ist zurück unter den Dashboard-Kacheln;
  per vertikalem QSplitter in der Höhe veränderbar.
- **🖨️ Einstellungen/Druck-Labels** — „Vereinslogo einfügen" (Option steuert jetzt
  Ergebnisliste und Ausschreibungs-Footer gemeinsam).
- **📋 Turnierliste** — Filtert abgeschlossene Turniere. Neue Checkbox „Abgeschlossen anzeigen"
  (Standard: ausgeblendet).
- **🗂️ Seitenleiste eingeklappt** — Einstellungen, „Über BowTally" und Theme-Umschalter
  bleiben im eingeklappten Zustand sichtbar (Icon-only).

### Behoben

- **☰ Sidebar-Burger** — Icon fehlte. Burger-Button nutzt jetzt `QToolButton` mit Theme-Icon.
- **◀ Sidebar-Einklappen** — Logo und App-Titel wurden nicht ausgeblendet. Beim Aufklappen
  wurde fälschlicherweise in ein Turnier navigiert (nav-Signale nicht geblockt).
- **📝 Textboxen Beschreibung/Notizen** — Mehrzeilige Eingabefelder im Vereinsprofil zeigten
  nur eine Zeile. Fixe Höhe (90 px) wie die Textvorlagen-Boxen im Druck-Tab.

## [0.6.0] – 2026-10-20

### Hinzugefügt

- **🔄 Phasenwechsel rückwärts** — Neue Schaltfläche „← Vorherige Phase" (rot) im
  Sidebar-Navigator. Jeder Rückwärts-Wechsel wird als erzwungen im Protokoll festgehalten.
- **🌟 Erststart-Assistent** — Beim ersten App-Start ohne Vereinsname: überspringbarer
  Einrichtungsdialog für Vereinsname, Ort und Verband.
- **💾 Backup-Tab in Einstellungen** — Lokales ZIP-Backup (NAS/USB) mit konfigurierbarer
  Aufbewahrungsanzahl, Nextcloud-Upload per WebDAV sowie Wiederherstellung aus ZIP.
- **📊 Dashboard-Kacheln Regelwerke und Bogenklassen** — Klick navigiert direkt zur
  jeweiligen Ansicht.
- **📊 Turnier-Dashboard-Kacheln klickbar** — Teilnehmer-, Einnahmen-, Fortschritts- und
  Phasen-Kachel navigieren per Klick zur zugehörigen Ansicht.
- **👥 Vereinsvorstand-Kontakte** — Fünf Vorstandsrollen im Vereinsprofil hinterlegbar.
  Migration 0005 fügt zehn neue Spalten hinzu.
- **🧙 Turnier-Assistent Kontaktseite** — Dropdown zur Auswahl einer Vorstandsperson als
  Turnierkontakt.

### Geändert

- **◀ Sidebar resizierbar** — Per Maus (QSplitter) in der Breite veränderbar und über einen
  Burger-Button in einen Icon-Only-Modus kollabierbar.
- **🏹 App-Logo klickbar** — Klick navigiert zum Haupt-Dashboard.
- **🏁 Check-in-Verbesserungen** — „Als Walk-in erfassen" neben „Einchecken" (rot). Enter
  löst das Einchecken nicht mehr automatisch aus.
- **💶 Gebühren-Tab** — In den Phasen Schießen, Wertung und Abgeschlossen ausgeblendet.

### Behoben

- **💶 Einnahmen-Dashboard zeigt 0 €** — Wenn `fee_amount_paid` nicht gesetzt war, wurde
  fälschlich 0 € angezeigt. Jetzt wird auf den Betrag der zugewiesenen Startgebühr
  zurückgegriffen.

## [0.5.0] – 2026-10-19

### Hinzugefügt

- **🏢 Vereinsprofil erweitert** — Bankdaten (Kontoinhaber, IBAN, BIC, Verwendungszweck-Vorlage)
  und Parcours-Beschreibung als neue Felder.
- **⚙️ Einstellungen neu strukturiert** — Fünf Tabs: Vereinsprofil, Bankdaten, Design,
  Verhalten, Druck.
- **🏢 Vereinsname im Fenstertitel** — Titelleiste zeigt „BowTally – [Vereinsname]".
- **🏢 Vereinslogo auf beiden Dashboards** — Logo erscheint oben rechts im globalen Dashboard
  und im Turnier-Dashboard.
- **📊 Dashboard-Erweiterungen** — Aktive Turniere zeigen Auslastung als `(angemeldet/max)`.
  Schützen-Kachel zeigt Anzahl ohne Vereinszugehörigkeit.
- **🧙 Turnier-Assistent verbessert** — Reiter 1: Veranstalter und Ort aus dem Vereinsprofil
  übernehmen. Reiter 2: Regelwerksbeschreibung als formatierte Karte. Reiter 7: alle Bankdaten
  importierbar. Reiter 9: Trennlinien zwischen Abschnitten, einheitlicher Einzug (140 px).
- **📋 Leitfaden-Direktlinks** — „Turnier bearbeiten"-Knöpfe navigieren zu spezifischen
  Assistentenseiten.

## [0.4.0] – 2026-10-19

### Hinzugefügt

- **🔄 Turnierphasen** — Ausschreibung, Vorbereitung, Anmeldung, Einschreibung, Schießen,
  Auswertung, Abgeschlossen. Blocker und Warnungen je Phasenwechsel; Phasenwechsel-Protokoll.
- **🗂️ Turnier-Kontext** — Geöffnetes Turnier erscheint oben in der Seitenleiste mit
  Phasenliste, Knopf „Nächste Phase" und Protokoll. Wird beim nächsten Start wiederhergestellt.
- **📋 Leitfaden** — Je Phase mit Erklärung, Aufgaben und Direktlinks, Statusampeln und
  abhakbarer Checkliste.
- **📄 Ausschreibungs-PDF** — Aus Turnierdaten und Textvorlagen; Veraltet-Markierung nach
  Datenänderungen.
- **💶 Startgebühren** — Je Turnier, vorbelegt aus Vorlagen; zugewiesene Gebühren können nicht
  gelöscht werden.
- **✅ Anmelde- und Zahlungsstatus** — Je Teilnehmer, Status-Chips, Schnellaktionen per
  Rechtsklick, Sammelaktionen.
- **🔢 Maximale Teilnehmerzahl** — Auslastungsbalken; volle Turniere sperren Zuweisen,
  Import und Walk-ins.
- **🏁 Einschreibe-Ansicht** — Suche nach Name oder Startnummer, Einchecken per Enter,
  Warnung bei offener Zahlung, Walk-in-Erfassung, Einschreibeliste als PDF.
- **📊 Turnier-Dashboard** — Teilnehmer, Einnahmen, Ergebnisfortschritt, aktuelle Phase und
  nächste Aufgabe, Klassenübersicht und Zeitplan.
- **🧙 Turnier-Assistent erweitert** — Um vier Schritte: Fristen und Zeiten, Startgebühren,
  Kontakt und Bankdaten, Hinweise und Texte.
- **📤 Export aller Turnierdaten** — Teilnehmer, Ergebnisse, Rangliste und Gebühren.

### Geändert

- **🔄 Phase** ersetzt den bisherigen Status Entwurf/Aktiv/Abgeschlossen. Bestehende Turniere
  werden bei der Migration übernommen (Entwurf → Ausschreibung, Aktiv → Schießen).

### Behoben

- **🏁 Walk-in** — Check-in-Status wurde durch ein Neuladen des Datensatzes wieder
  überschrieben.

## [0.3.0] – 2026-10-19

### Hinzugefügt

- **🧩 Komponentenbibliothek** — Seitenpanel, Toasts, Status-Chips, Aktionsleiste,
  Leerzustände, Bestätigungsdialog, Suchfeld mit Verzögerung, Datentabelle.
- **⌨️ Ergebniseingabe per Tastatur** — Enter/↓/↑/Tab, Zonenliste beim Bearbeiten, eingefrorene
  Namens- und Summenspalten, Farbmarkierung für Top-Treffer und Fehlschüsse.
- **👥 Teilnehmerverwaltung** — Mehrfachauswahl, Bearbeitung direkt in der Tabelle,
  Sammelaktionen für Klasse und Gruppe.
- **🏆 Auswertung** — Podium Gold/Silber/Bronze, „ex aequo", PDF-Erstellung im Hintergrund,
  Export als Auswahlmenü.
- **⌨️ Globale Tastenkürzel** — `Strg+N`, `Strg+F`, `Strg+S`, `F5`, `F1`.

### Geändert

- Nicht-kritische Meldungen erscheinen als Hinweis (Toast) statt als Meldungsfenster.
- Löschen und andere unumkehrbare Aktionen fragen immer über einen Bestätigungsdialog nach.

### Behoben

- **🏹 Schütze speichern** — „(keine)" als Standardklasse verhinderte das Speichern.
- **🔽 Tabellensortierung** — Tabellen waren anfangs absteigend nach der ersten Spalte sortiert.
- **🎨 Farbige Zellen** — In Ergebniseingabe und Rangliste vom Stylesheet überdeckt.
- **⌨️ Ergebniseingabe** — Nach Enter in der Ergebniseingabe ging das nächste getippte Zeichen
  verloren.
- **⌨️ Ergebniseingabe** — Esc bei offener Zonenliste verschob den Fokus ins Suchfeld.

## [0.2.0] – 2026-10-18

### Hinzugefügt

- **🌙 Dunkler Modus** — Hell, dunkel oder wie Windows; umschaltbar in der Seitenleiste und
  in den Einstellungen. Dunkle Farben sind eigene, änderbare Einstellungen.
- **🔄 Farbige Statusanzeige** — Für Turniere im Turnierkopf und auf dem Dashboard.

### Geändert

- **🎨 Überarbeitetes Erscheinungsbild** — Neutrale Seitenleiste mit eigenen Linien-Icons,
  flache Tabellen, unterstrichene Reiter, abgerundete Eingabefelder und Knöpfe.
- **📦 Installer mit NSIS** — Statt Inno Setup. `build\build.bat` baut Anwendung und
  Installer in einem Schritt und verwendet automatisch das Projekt-venv.
- **🔢 Versionsverwaltung** — Einzige Quelle der Wahrheit: `bowtally/__version__.py`.

## [0.1.0] – 2026-10-18

### Hinzugefügt

- **🏹 Erste Version** — Schützen-Stammdaten, Regelwerke (IBO 3D, ASA 3D, WA 3D),
  Bogenklassen, Turnier-Assistent, Teilnehmerverwaltung, Ergebniseingabe, Ranglisten mit
  Tie-Break, druckfertige Ergebnisliste als PDF, Import/Export CSV/XLSX/ODS, Einstellungen
  mit Vereinsprofil und Farbschema. SQLite-Datenbank mit Alembic-Migrationen, Build mit
  PyInstaller.

[Unveröffentlicht]: https://github.com/jenskaesler/bowtally/compare/v2026.11.9...HEAD
[2026.11.9]: https://github.com/jenskaesler/bowtally/compare/v2026.11.8...v2026.11.9
[2026.11.8]: https://github.com/jenskaesler/bowtally/compare/v2026.11.7...v2026.11.8
[2026.11.7]: https://github.com/jenskaesler/bowtally/compare/v2026.11.6...v2026.11.7
[2026.11.6]: https://github.com/jenskaesler/bowtally/compare/v2026.11.5...v2026.11.6
[2026.11.5]: https://github.com/jenskaesler/bowtally/compare/v2026.11.4...v2026.11.5
[2026.11.4]: https://github.com/jenskaesler/bowtally/compare/v2026.11.3...v2026.11.4
[2026.11.1]: https://github.com/jenskaesler/bowtally/compare/v2026.10.9...v2026.11.1
[2026.10.9]: https://github.com/jenskaesler/bowtally/compare/v2026.10.7...v2026.10.9
[2026.10.7]: https://github.com/jenskaesler/bowtally/compare/v2026.10.6...v2026.10.7
[2026.10.6]: https://github.com/jenskaesler/bowtally/compare/v2026.10.4...v2026.10.6
[2026.10.4]: https://github.com/jenskaesler/bowtally/compare/v2026.10.1...v2026.10.4
[2026.10.1]: https://github.com/jenskaesler/bowtally/compare/v2026.10.0...v2026.10.1
[2026.10.0]: https://github.com/jenskaesler/bowtally/compare/v0.7.0...v2026.10.0
[0.7.0]: https://github.com/jenskaesler/bowtally/compare/v0.6.0...v0.7.0
[0.6.0]: https://github.com/jenskaesler/bowtally/compare/v0.5.0...v0.6.0
[0.5.0]: https://github.com/jenskaesler/bowtally/compare/v0.4.0...v0.5.0
[0.4.0]: https://github.com/jenskaesler/bowtally/compare/v0.3.0...v0.4.0
[0.3.0]: https://github.com/jenskaesler/bowtally/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/jenskaesler/bowtally/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/jenskaesler/bowtally/releases/tag/v0.1.0
