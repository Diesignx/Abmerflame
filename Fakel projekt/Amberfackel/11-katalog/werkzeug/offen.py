"""Offene Punkte je Leuchte (Seite 'Offene Punkte') aus HINWEISE, ABWEICHUNGEN und LIESMICH der Ordner, Stand 27.12.2026 nachmittags.
punkte: was vor dem Bau geloest oder entschieden sein soll, wahl: im Entwurf so gewaehlt, vom Nutzer nicht bestaetigt, fest: vom Nutzer selbst gewaehlt oder bestaetigt.
Von Hand gepflegt: bei geaenderten Ordnern gegenlesen."""
TASTER=("Taster","Schurter MSM II 22 mit rotem Leuchtring für 5 V. Den Ring gibt es auch in Grün oder Weiß.")
WIPPE_OK=("Netzschalter","Wippschalter Marquardt 1552.3112.")
NETZ_OK=("Netzseite im Sockel","Sie bleibt, wie sie gezeichnet ist. Dazu kommt nur die Ader von der Brücke zum Schutzleiter. Was links zur Netzseite steht, bleibt gemeldet und ist nicht behoben.")
BRUECKE=("Ader an der Brücke messen","Seit dem 27.12.2026 ist eine grün-gelbe Ader von der Brücke zum Erdungsbolzen eingezeichnet. Ob der Kontakt auf der blanken Stelle hält, zeigt erst die Messung am gebauten Stück. Ob vier Kabelschuhe auf einem Bolzen recht sind, entscheidet die Elektrofachkraft. Der Verdrahtungsplan zeigt die Ader, der Stromlaufplan im Anhang nicht.")
DURCH_NETZ="Eigene Durchsicht vom 27.12.2026. Geändert ist seitdem nur die Brücke im Sockel, das ist nicht noch einmal durchgesehen"
WIPPE=("Netzschalter","Wippschalter Marquardt 1552.3112, übernommen von der großen Glassäule. Für diese Leuchte nicht eigens gewählt.")
SCHELLE=("Zweite Zugentlastung ohne Platz","Die Zuleitung braucht innen zusätzlich eine Schelle aus Kunststoff. Ihr Platz ist nicht gezeichnet.")
EINRASTEN=("Sitz des Wippschalters","Ob er in der gewölbten Rohrwand fest einrastet, ist nicht erprobt. Öffnung erst nach dem gelieferten Schalter fertigen und an einem Reststück proben.")
OFFEN={
"glassaeule":dict(durch="Eigene Durchsicht vom 26. und 27.12.2026",punkte=[
 ("Kippen","Der Fuß hebt ab rund 68 N Dauerdruck an der Oberkante ab, weniger als ein Erwachsener beim Abstützen aufbringt. Zu entscheiden ist, ob eine größere Fußplatte oder eine Wandsicherung dazukommt."),
 ("Glas auf Kopfhöhe","Das Rohr ist kein Sicherheitsglas. Empfohlen ist eine Splitterschutzfolie außen oder ein Rohr aus Acrylglas."),SCHELLE,EINRASTEN],
 wahl=[],fest=[TASTER,WIPPE_OK]),
"lochblech":dict(durch="Eigene Durchsicht, älter als der Wechsel auf den Wippschalter",punkte=[
 ("Kippen","Der Fuß hebt ab rund 69 N Dauerdruck an der Oberkante ab. Zu entscheiden ist, ob eine größere Fußplatte oder eine Wandsicherung dazukommt."),
 ("Wärme im Test „Alle LEDs an“","Die Hülse bremst die Wärme: rund 82 °C an den Modulen und 55 °C Luft, beides über den gewählten Richtwerten. Die Firmware begrenzt die Dauer dieses Tests nicht."),
 ("Lochblechhülse","Sie ist nicht eigens am Schutzleiter und wird nur von den Zentrierbünden gehalten. An den Steckern bleiben nur rund 6 mm Abstand."),
 ("Glas auf Kopfhöhe","Das Rohr ist kein Sicherheitsglas. Empfohlen ist eine matte Splitterschutzfolie außen."),SCHELLE,EINRASTEN],
 wahl=[WIPPE],fest=[TASTER]),
"glaszylinder":dict(durch="Eigene Durchsicht vom 27.12.2026",punkte=[
 ("Kippen","44 kg, der Fuß hebt ab rund 66 N Dauerdruck oben ab. Eine größere Fußplatte steht unter den Alternativen."),
 ("Netzleitung neben der Gewindestange","Beide laufen im hinteren Standrohr. Der Mantel darf nicht verletzt sein, die Stange bekommt einen Schrumpfschlauch."),
 ("Offene Klemmen am Netzteil","L und N brauchen eine Abdeckung aus Isolierstoff."),
 ("Glas","Kein Sicherheitsglas. Die matte Schutzfolie soll Scherben zusammenhalten, ohne Folie nicht betreiben."),
 ("Platz hinter Taster und USB-Buchse","Bis zur Steuerung sind 60 und 55 mm frei. Eine USB-Durchführung mit geradem Stecker passt nicht."),EINRASTEN],
 wahl=[("Glasart","Klares Borosilikatrohr mit Graufolie innen und matter Schutzfolie außen, so ist „rauchglas mattiert“ gelesen. Vor dem Kauf Muster ansehen."),("Drei Standrohre und Schalter am Kragen","So ist der Aufbau gelesen: drei Rohre statt einer Säule, die Elektronik im Kragen unter dem Glas."),WIPPE],fest=[TASTER]),
"falten":dict(durch="Eine eigene Sicherheitsdurchsicht ist für dieses Modell noch nicht gelaufen. Die Punkte hat der Entwurf selbst gemeldet",punkte=[
 ("Glashülle nur aufgesteckt","Von Hand gerechnet beginnt sie schon bei rund 9 N Druck oben zu kippen. Das ist die schwächste Stelle des Entwurfs. Vor dem Bau ist zu entscheiden, wie sie gesichert wird."),
 ("Glas ohne Schutz","7,8 kg bis über Kopfhöhe, kein Sicherheitsglas. Eine Schutzfolie lässt sich auf die Falten nicht aufziehen."),
 ("Kippen","Der Fuß hebt ab rund 69 N Dauerdruck an der Oberkante ab."),
 ("Glashütte","Machbarkeit, Wanddicke in den Falten, Toleranzen und Preis sind offen."),
 ("Elektronikträger","Er hängt nur an seiner oberen Lasche. Ob er unten eine Stütze braucht, ist offen."),SCHELLE],
 wahl=[],fest=[TASTER,WIPPE_OK]),
"produkt":dict(durch="Eigene Durchsicht des Entwurfs",punkte=[
 ("Kippen","90 kg machen die Leuchte standfest, aber gefährlich, wenn sie doch fällt. An der Wand sichern, mit Kindern oder Haustieren immer."),
 ("Säule ohne Schutzleiter","Das geht nur als Schutzklasse II: Netzkabel und Netzteil bleiben unverändert und ungeöffnet, Schelle und Tülle sind aus Kunststoff."),
 ("Verschraubung im Granit","Die ganze Säule hängt an einer Schraube M10. Ob der gekaufte Granit das trägt, ist nicht gerechnet."),
 ("Schalter im Netzkabel","Er kam nach der Durchsicht dazu und ist von ihr nicht bewertet. Polzahl und Schaltvermögen am gekauften Teil prüfen."),
 ("Lüftungsschlitze","4 mm breit. Dünne Gegenstände, Staub und Spritzwasser kommen hinein, kein Schutz gegen Tropfwasser.")],
 wahl=[("Taster ohne Leuchtring","Einfacher Metalltaster 16 mm, im Dunkeln nicht zu sehen. Ein Taster mit Ring steht unter den Alternativen.")],fest=[]),
"glassteine":dict(durch="Eigene Durchsicht vom 27.12.2026",punkte=[
 ("Kippen","71 kg auf einer Fußplatte von 340 mm. Der Fuß hebt ab rund 66 N Dauerdruck ab, im gerechneten Stoßversuch fiel die Leuchte bei 120 N um. Angeboten sind eine Platte von 500 mm oder ein Stahlseil zur Wand."),
 ("Halt des Glasstapels","Die unterste Fuge beginnt ab rund 37 N am Deckel zu klaffen. Freigabe des Glasstudios einholen und mit drei Steinen proben."),
 ("Toleranz der Steine","Ringe und Bunde erst nach den gemessenen Steinen fertigen, damit kein Metall auf Glas drückt."),
 ("Wärme im Test „Alle LEDs an“","Rund 100 °C an den LED-Modulen. Die Firmware begrenzt die Dauer dieses Tests nicht."),
 ("Netz und Kleinspannung im selben Raum","Über dem Netzschalter sitzt eine Haube aus Isolierstoff. Ob sie genügt, beurteilt die Elektrofachkraft.")],
 wahl=[("Haube über dem Netzschalter","Seit dem 27.12.2026 gezeichnet, nach der Durchsicht der Netzseite."),WIPPE],fest=[TASTER]),
"ecksteine":dict(durch="Eigene Durchsicht vom 27.12.2026, nach dem Wechsel auf klare Haltewinkel nur ergänzt",punkte=[
 ("Seitlicher Halt der Glasringe","Die Ringe liegen lose aufeinander. Quer zur Pfostendiagonale gibt das Gestell nach, die klaren Haltewinkel führen die Ringe nicht. Diesen Punkt vor dem Bau ausdrücklich beurteilen lassen."),
 ("Geklebte Ringe","Die Festigkeit der Klebung ist nicht gerechnet und nicht erprobt. Einen Ring vor dem Einbau 24 Stunden mit doppelter Last prüfen."),
 ("Kippen und Gewicht","Rund 100 kg, davon 36,8 kg Glas über 0,6 m Höhe. Der Fuß hebt ab rund 147 N Dauerdruck ab."),
 ("Enger Schacht","Zwischen Platinen und Glas bleiben rund 3 mm. Jeden Ring messen, bevor er aufgesetzt wird."),
 ("Netzschalter","Der Typ ist offen. Das Netzteil zieht beim Einschalten 60 bis 65 A, das Datenblatt des Schalters muss das abdecken."),
 ("Deckel","Er hängt an zwei Schrauben M4. Die Leuchte nie am Deckel anheben.")],
 wahl=[("Klare Haltewinkel","Polycarbonat statt schwarzer Aluminiumwinkel, damit mehr Licht über die Ecke kommt. Der frühere Winkel steht unter den Alternativen.")],fest=[TASTER]),
"klein_edelstahl":dict(durch="Eigene Durchsicht vom 27.12.2026 an Edelstahl und Aluminium. Verchromt und korrodierter Stahl sind nicht eigens durchgesehen, die Änderung an der Brücke auch nicht",punkte=[
 ("Berührbare Metallteile am Schutzleiter","Taster, USB-Buchse, Verschraubung und Fußplatte sind in Aluminium und korrodiertem Stahl nicht verlässlich verbunden, beim Taster mit seiner Kunststoffmutter ist es bei keiner Oberfläche belegt. Schritt 8 misst es. Vorschlag: Buchse und Verschraubung aus Kunststoff."),
 ("Netzecke zu eng","Hinter der Verschraubung bleiben 18 bis 20 mm, vor dem Netzteil 4 bis 9 mm. Die Kabel haben so voraussichtlich keinen Platz, die Schelle der Zugentlastung hat kein Loch. Der neue Aufbau ist nicht gewählt: Den Weg der Kabel legt die Elektrofachkraft am Aufbau fest."),
 BRUECKE,
 ("Wand von 5 mm in Aluminium","Erdungsschraube, Verschraubung, Schalteröffnung und Deckel passen dort noch nicht."),
 ("Kippen","Der Fuß hebt ab rund 33 bis 35 N Dauerdruck am Deckel ab.")],
 wahl=[("Abdeckung der Netzseite","Platte aus Isolierstoff über Netzschalter und Netzklemme."),("Fußplatte in Aluminium","320 statt 300 mm, weil die leichte Fassung in der Stoßrechnung sonst bei 70 N umfiel.")],fest=[TASTER,WIPPE_OK,NETZ_OK]),
"tischfeuer":dict(durch=DURCH_NETZ,punkte=[
 ("Zugentlastung ohne Platz","Die Verschraubung endet 20 mm vor der Kupplung des Netzteils. Ein Ruck am Kabel kann bis auf Netzschalter und Schutzleiter durchgreifen. Der neue Aufbau der Netzseite ist nicht gewählt: Den Sitz der Schelle legt die Elektrofachkraft am Aufbau fest."),
 ("Netzteil und Kabel zu knapp","Vor dem Netzteil bleiben 9 bis 12 mm, dahinter 20 mm. Die Kabel müssten scharf abknicken. Winkelstecker brauchen weniger Platz, gezeichnet sind sie nicht."),
 ("Kein Griff zum Tragen","Unter der Fußplatte sind 3 mm Luft, die Leuchte wiegt rund 17 kg. Vorschlag: Gerätefüße von mindestens 15 mm. Bis dahin nur zu zweit bewegen."),
 ("Glasrohr ohne Spiel","Ist das Rohr etwas zu lang, pressen die Dachschrauben das Glas. Vorschlag: oben ein weicher Ring von 3 mm, Pfosten erst nach dem Glas ablängen."),
 BRUECKE,
 ("Kippen","Der Fuß hebt ab rund 33 N Dauerdruck am Dach ab. In der Stoßrechnung fiel die Leuchte bei 75 N um, ein kurzer Stoß mit etwa 70 bis 80 N kann also reichen.")],
 wahl=[("Trennplatte im Sockel","FR4, 2 mm, zwischen Netzseite und Taster, USB-Buchse und ihren Leitungen.")],fest=[TASTER,WIPPE_OK,NETZ_OK]),
"messerblock":dict(durch="Zweimal durchgesehen am 27.12.2026, danach mit dem eigenen Stromlaufplan abgeglichen. Umgebaut ist dafür nichts",punkte=[
 ("Flüssigkeit läuft über Netzschalter und USB-Buchse","Die Rückwand zeigt schräg nach oben, was vom Deckel tropft, läuft darüber. Der Schalter hat IP 40, der Block ist unten geschlossen. Vorschlag: Schalter mit dichter Front und Buchse mit Kappe, oder ein Schnurschalter."),
 ("Glasrohr ohne Spiel","Ist das Rohr zu lang, pressen die Deckelschrauben das Glas. Vorschlag: oben ein weicher Ring von 3 mm."),
 ("Schnittkante dort, wo man hingreift","Unter der Kopfscheibe liegt rundum die Kante des 1 mm dicken Blechs. Nie am Kopf anheben. Vorschlag: Kante sichtbar runden, Schrauben oben ohne Zahnscheibe."),
 ("Taster, USB-Buchse und Füße am Schutzleiter","Ihr Kontakt zum geerdeten Metall ist nicht gesichert, bei Taster und Buchse liegt Kunststoff dazwischen. Die Schritte 18 und 20 messen es. Hat der Taster keinen Durchgang, nicht in Betrieb nehmen, die Elektrofachkraft entscheidet."),
 ("Überspannung am Netzteil","Sein Schutz schaltet erst bei 5,75 bis 6,75 V ab, die Treiber der LED-Module sind für höchstens 5,5 V ausgelegt. Vorschlag: Netzteil mit festem Ausgang oder eigener Überspannungsschutz, noch nicht herausgesucht."),
 ("Netzseite ohne Sicherung","Ob eine nötig ist und ob die 5-V-Seite als Schutzkleinspannung gilt, beurteilt die Elektrofachkraft. Das Datenblatt nennt dazu nichts."),
 ("Block kippt beim Bohren","Beim Bohren der hinteren Bodenlöcher muss er festgespannt sein, wie in Schritt 6 beschrieben."),
 ("Kippen","In der Stoßrechnung steht die Leuchte quer bis 130 N, bei 140 N fällt sie um.")],
 wahl=[("Gerätefüße und breitere Fußplatte","20 mm hohe Füße, Platte 300 statt 260 mm. Die Leuchte ist dadurch 514 mm hoch und wiegt 17,7 kg."),("Splitterschutzfolie","Feste Vorgabe statt Empfehlung."),("Trennwinkel","Polycarbonat zwischen Netzschalter und USB-Buchse."),("Netzschalter","Wippschalter Marquardt 1552.3112 statt des runden Edelstahl-Schalters.")],fest=[TASTER]),
"messerstein":dict(durch="Eigene Durchsicht vor und nach dem Umbau vom 27.12.2026, danach mit dem eigenen Stromlaufplan abgeglichen. Seit dem Umbau ist kein Teil geändert",punkte=[
 ("Umkippen","39 kg mit dem Schwerpunkt hoch oben. Der Fuß hebt ab rund 117 N Dauerdruck von der Seite ab, ein Kind am Deckel kann das schaffen. Vorschlag: Standort außer Reichweite, oder Fußplatte am Möbel festschrauben."),
 ("Flüssigkeit am Netzschalter","Was über Deckel und Glas läuft, tropft auf den Schalter (IP 40), der Block ist unten geschlossen. Nur trocken reinigen. Vorschlag: Schalter mit dichter Front."),
 ("Kabel von Modul 2 über dem Netzteil","Es läuft rund 3 cm über den Netzklemmen, ohne festen Isolierstoff dazwischen. Vorschlag: das Loch nach vorn versetzen."),
 ("Überspannung am Netzteil","Sein Schutz schaltet erst bei 5,75 bis 6,75 V ab, die Treiber der LED-Module sind für höchstens 5,5 V ausgelegt. Vorschlag: Netzteil mit festem Ausgang oder eigener Überspannungsschutz, noch nicht gezeichnet."),
 ("Netzseite ohne Sicherung, Einstufung offen","Ob eine Sicherung nötig ist und ob die 5-V-Seite als Schutzkleinspannung gilt, beurteilt die Elektrofachkraft vor dem Bau. Das Datenblatt nennt dazu nichts."),
 ("Taster, USB-Buchse, Führungswinkel und Füße am Schutzleiter","Ihr Kontakt zum geerdeten Metall ist nicht gesichert, die Montageanleitung lässt ihn messen. Hat der Taster keinen Durchgang, nicht in Betrieb nehmen, die Elektrofachkraft entscheidet."),
 ("Glasschacht nur aufgestellt und geklemmt","17,6 kg geklebte Steine ohne Spiel zum Deckel. Vorschlag: Pfosten erst nach dem geklebten Schacht ablängen, Zugstangen zum Deckel."),
 ("Stützwangen","Von Hand überschlagen, nicht nachgewiesen. Die Löcher sitzen nah am Rand, und der Messerblock ist nicht gemessen.")],
 wahl=[("Umbau vom 27.12.2026","Zwei Stützwangen im Block, Fußplatte 340 × 380 statt 300 × 340 mm, Gerätefüße. Die Leuchte ist dadurch 505 statt 488 mm hoch und wiegt 39,0 statt 35,5 kg. Die Fassung davor liegt vollständig im Ordner."),("Netzseite","Wippschalter Marquardt 1552.3112, Trennwinkel aus Polycarbonat, eigene Schutzleiter-Leitung zum Deckel.")],fest=[TASTER]),
"jeffart":dict(durch=DURCH_NETZ,punkte=[
 ("Deckelschrauben klemmen das Glas ohne Anschlag","Wie fest, bestimmt nur das Gefühl beim Anziehen. Angeboten: Hülsen, damit der Deckel auf den Pfosten aufsitzt, und oben ein weicher Ring."),
 ("Kein sicherer Griff","Rund 31 kg und 3 mm Luft unter der Fußplatte. Angeboten: Füße von mindestens 20 mm. Bis dahin Deckel und Steine zum Tragen abnehmen."),
 BRUECKE,
 ("Zuleitung und Schelle ohne Platz","Die Kupplung endet 18 mm vor der Verschraubung, die Schelle hat kein Loch. Der neue Aufbau der Netzseite ist nicht gewählt: Den Weg legt die Elektrofachkraft am Aufbau fest."),
 ("Stein mit großer Öffnung","Nur 25 mm Steg. Der Stein ist bei Jeffart noch nicht angefragt.")],
 wahl=[("Abdeckung der Netzseite","FR4, 2 mm, dazu Bindepunkte für die Adern."),WIPPE],fest=[TASTER,NETZ_OK]),
"obelisk":dict(durch="Mehrere eigene Durchsichten am 27.12.2026, zuletzt nach der Wahl des Tasters",punkte=[
 ("Steinspitze","Mit ihr fällt die Leuchte in der Stoßrechnung bei 150 N um. Vorschlag: nur mit breiterer Fußplatte bauen oder Aluminium oder Edelstahl wählen."),
 ("Sitz des Wippschalters","Für die Öffnung nennen die Quellen zwei Maße. Erst am gelieferten Schalter anpassen und das Einrasten proben."),
 ("Netzklemmen und Sicherung","Die Schraubklemmen des Netzteils brauchen eine Abdeckung. Ob eine eigene Sicherung auf die Netzseite gehört, entscheidet die Elektrofachkraft."),
 ("Kippen","Der Fuß hebt ab rund 24 N Dauerdruck an der Spitze ab."),
 ("Kein Schutz gegen Wasser","Der Schalter hat IP 40 und sitzt 15 mm über der Fußplatte. Nichts auf den Rand stellen."),
 ("Klebung der Haube","Sie trägt die Spitze und ist nicht berechnet.")],
 wahl=[("Fußplatte 240 × 240 mm","Bei allen drei Spitzen, statt 210 × 210 mm bei Aluminium und Edelstahl."),("Abdeckung über dem Netzschalter","FR4, 3 mm, zwischen Netzschalter und Taster."),("Schrauben aus Polyamid","An Steuerung und Sicherungsverteiler, damit dort kein Metall in die Netzseite ragt.")],fest=[TASTER,WIPPE_OK]),
}
