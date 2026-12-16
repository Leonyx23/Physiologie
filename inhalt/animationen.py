"""Abläufe zu den Schaubildern: je Bild (Name wie in bilder/) eine Folge von Schritten.

Ein Schritt: t = Text (mit **fett**) und der Zielzustand der genannten Elemente (ids im SVG):
  an / aus = einblenden / ausblenden · bew = {id: [dx, dy]} Versatz zur gezeichneten Lage
  gr = {id: Faktor oder [sx, sy]} Größe (um die Mitte des Elements oder um ursprung[id])
  fluss = [[Pfad-id, Farbe-v, Anzahl]] Teilchen laufen den Pfad entlang · puls = [ids] blinken sanft
Zustände gelten weiter, bis ein späterer Schritt sie ändert. Was in einem Schritt mit an erscheint, ist vorher
ausgeblendet; nur = Elemente, die es nur im Ablauf gibt (im ruhenden Bild versteckt).
"""

ANIMATIONEN = {
    # ---------- Zelle ----------
    'zelle-organellen': dict(
        nur=['fracht'],
        schritte=[
            dict(t='Im **Zellkern** liegt die DNA, die Bauanleitung für Proteine', an=['fracht'], puls=['kern']),
            dict(t='Die Anleitung (mRNA) geht zu den **Ribosomen am rauen ER**: die „Proteinfabrik“ baut das Protein',
                 bew={'fracht': [22, 0]}, puls=['er']),
            dict(t='Der **Golgi-Apparat** gibt dem Protein seine Form, hängt Zucker oder Lipide an und verpackt es in ein Vesikel',
                 bew={'fracht': [72, 60]}, puls=['golgi']),
            dict(t='Das Vesikel wandert zur **Zellmembran** und gibt das Protein nach außen ab',
                 bew={'fracht': [118, 112]}),
            dict(t='Die Energie dafür (ATP) liefern die **Mitochondrien**, das „Kraftwerk“', puls=['mito'], aus=['fracht']),
            dict(t='**Lysosomen** bauen Abfall, verschlissene Zellteile und Fremdmaterial ab', puls=['lyso']),
        ]),
    'membran': dict(
        schritte=[
            dict(t='Ein **Phospholipid**: Kopf hydrophil (zum Wasser), zwei Schwänze hydrophob', puls=['legende']),
            dict(t='Zwei Lagen bilden die **Doppelschicht**: Köpfe nach außen und innen, Schwänze treffen sich in der Mitte',
                 puls=['lipide']),
            dict(t='**Kanalproteine** stecken quer in der Membran: durch ihre Pore kommen z. B. Ionen',
                 puls=['kanal'], fluss=[['kanalweg', 'akz-v', 4]]),
            dict(t='Außen sitzen Zuckerketten, die **Glykokalyx**, z. B. als Rezeptoren', puls=['z1', 'zr', 'z3']),
            dict(t='**Flüssig-Mosaik**: Lipide und Proteine sind nicht fest, sie verschieben sich seitlich',
                 bew={'rezeptor': [-12, 0], 'zr': [-12, 0]}),
            dict(t='… und wieder zurück: die Membran ist beweglich und dicht zugleich',
                 bew={'rezeptor': [0, 0], 'zr': [0, 0]}),
        ]),
    'membrantransport': dict(
        nur=[],
        schritte=[
            dict(t='**Diffusion:** oben viele Teilchen, unten wenige. Sie wandern das Gefälle hinab, bis es ausgeglichen ist; ohne ATP',
                 puls=['diff'], fluss=[['w-diff', 'akz-v', 5]], bew={'blaeschen': [0, -48]}),
            dict(t='**Kanal:** Ionen gehen durch die Pore eines Kanalproteins, ebenfalls nur mit dem Gefälle; ohne ATP',
                 puls=['kanal'], fluss=[['w-kanal', 'akz-v', 4]]),
            dict(t='**Na⁺/K⁺-Pumpe:** pumpt 3 Na⁺ hinaus und 2 K⁺ hinein, **gegen** das Gefälle; das kostet ATP',
                 puls=['pumpe'], fluss=[['w-na', 'rot-v', 3], ['w-k', 'blau-v', 2]]),
            dict(t='**Endozytose:** die Membran stülpt sich um große Teilchen ein …', puls=['ladung'], an=['blaeschen']),
            dict(t='… und schnürt ein **Bläschen** nach innen ab. Auch das braucht ATP', bew={'blaeschen': [0, 0]}, aus=['ladung']),
        ]),
    'mitose': dict(
        schritte=[
            dict(t='**Prophase:** die DNA kondensiert zu Chromosomen, die Kernmembran löst sich auf, Spindelfasern entstehen',
                 an=['p1', 't1', 'u1']),
            dict(t='**Metaphase:** die Chromosomen ordnen sich in der Mitte (Äquatorialebene) an', an=['p2', 't2', 'u2']),
            dict(t='**Anaphase:** die Spindelfasern ziehen die Chromatiden zu den Polen („ana“ = auseinander)',
                 an=['p3', 't3', 'u3']),
            dict(t='**Telophase:** neue Kernmembranen, die Zelle schnürt sich ein → **2 identische Tochterzellen**',
                 an=['p4', 't4', 'u4']),
        ]),

    # ---------- Chemie ----------
    'ph-skala': dict(
        nur=['zeiger'],
        schritte=[
            dict(t='**Wasser** hat pH 7: neutral. Darunter ist es sauer, darüber basisch', an=['zeiger'],
                 aus=['magen', 'pankreas', 'urin', 'blut']),
            dict(t='pH 7 heißt 0,0000001 mol/l H⁺ (Stellen hinter dem Komma zählen). **Eine Stufe tiefer = 10-mal mehr H⁺**',
                 bew={'zeiger': [-23, 0]}),
            dict(t='Die **Magensäure** ist mit pH 1–2 stark sauer', bew={'zeiger': [-126, 0]}, an=['magen']),
            dict(t='**Urin** schwankt zwischen 5 und 7,5', bew={'zeiger': [-11, 0]}, an=['urin']),
            dict(t='Der **Pankreassaft** ist basisch (7,5–8,8)', bew={'zeiger': [27, 0]}, an=['pankreas']),
            dict(t='**Blut: 7,37–7,43**, leicht basisch. Schon kleine Abweichungen verändern die Form von Proteinen',
                 bew={'zeiger': [9, 0]}, an=['blut'], puls=['blut']),
        ]),
    'protein-struktur': dict(
        schritte=[
            dict(t='**Primärstruktur:** die Reihenfolge der Aminosäuren, verknüpft über Peptidbindungen (im Ribosom)',
                 an=['prim', 't1'], aus=['sek', 'ter', 'quar', 't2', 't3', 't4']),
            dict(t='**Sekundärstruktur:** Wasserstoffbrücken falten die Kette zur **Helix**', an=['sek', 't2']),
            dict(t='**Tertiärstruktur:** Schwefelbrücken falten die Helix weiter zu einem Knäuel', an=['ter', 't3']),
            dict(t='**Quartärstruktur:** mehrere Untereinheiten lagern sich zusammen (z. B. Hämoglobin mit 4)',
                 an=['quar', 't4'], puls=['quar']),
        ]),
    # ---------- Blut ----------
    'blut-roehrchen': dict(
        nur=['voll'],
        schritte=[
            dict(t='Frisches **Vollblut**: Zellen und Plasma sind gemischt', an=['voll'],
                 aus=['plasma', 'schicht', 'erys', 'grenzen', 'l1', 'l2', 'l3', 'hk']),
            dict(t='**Zentrifugieren:** die schweren Zellen sinken nach unten, das Plasma bleibt oben',
                 aus=['voll'], an=['plasma', 'schicht', 'erys', 'grenzen']),
            dict(t='Oben das **Blutplasma** (ca. 55 %): Wasser, Proteine, Salze, Nährstoffe', an=['l1'], puls=['plasma']),
            dict(t='Dünne weiße Schicht: **Leukozyten und Thrombozyten**, zusammen unter 1 %', an=['l2'], puls=['schicht']),
            dict(t='Unten die **Erythrozyten** (ca. 45 %)', an=['l3'], puls=['erys']),
            dict(t='Der Zellanteil ist der **Hämatokrit**: normal ca. 42 % (Frauen 0,37–0,47, Männer 0,40–0,52)', an=['hk']),
        ]),
    'blutzellen': dict(
        schritte=[
            dict(t='**Erythrozyt** von oben: rund, in der Mitte dünner; kernlos, 7,5 µm, 4–5 Mio. pro µl',
                 puls=['ery'], aus=['leuko', 'thrombo', 'tl', 'tt', 'seite']),
            dict(t='Gekippt sieht man die **bikonkave Scheibe**: am Rand dick, in der Mitte eingedellt',
                 gr={'ery': [1, 0.3]}, an=['seite']),
            dict(t='Die Erythrozyten transportieren O₂ mit Hämoglobin und leben **120 Tage**', gr={'ery': 1}),
            dict(t='**Leukozyt:** mit Kern, 6–10 µm, 5.000–10.000 pro µl; Immunabwehr, kann ins Gewebe wandern (Diapedese)',
                 an=['leuko', 'tl'], puls=['leuko']),
            dict(t='**Thrombozyt:** kleines kernloses Bruchstück, 1–3 µm, 150.000–300.000 pro µl; für die Gerinnung, lebt 8–10 Tage',
                 an=['thrombo', 'tt'], puls=['thrombo']),
        ]),
    'leukozyten': dict(
        schritte=[
            dict(t='Merksatz nach Häufigkeit: **Never** = Neutrophile, die häufigsten', an=['c1', 'w1'],
                 aus=['c2', 'c3', 'c4', 'c5', 'w2', 'w3', 'w4', 'w5', 'pfeil']),
            dict(t='**Let** = Lymphozyten', an=['c2', 'w2']),
            dict(t='**Monkeys** = Monozyten: die größten Blutzellen, mit nierenförmigem Kern', an=['c3', 'w3']),
            dict(t='**Eat** = Eosinophile, Granula rot', an=['c4', 'w4']),
            dict(t='**Bananas** = Basophile, Granula blau: die seltensten', an=['c5', 'w5', 'pfeil']),
        ]),

    # ---------- Immunsystem ----------
    'immun-ebenen': dict(
        schritte=[
            dict(t='Erreger treffen auf den Körper. **Haut, Schleimhaut und Mikrobiom** halten die meisten schon auf',
                 puls=['barr'], fluss=[['w1', 'gruen-v', 6]]),
            dict(t='Wer durchkommt, trifft auf das **angeborene** System: Fresszellen und Komplement, schnell und unspezifisch',
                 puls=['ang'], fluss=[['w2', 'gruen-v', 3]]),
            dict(t='Zusammen fangen Barrieren und angeborenes System **ca. 95 %** ab', puls=['q95']),
            dict(t='Gegen den **Rest (ca. 5 %)** lernt das **erworbene** System: T- und B-Zellen, Antikörper, mit Gedächtnis',
                 puls=['erw', 'q5'], fluss=[['w3', 'gruen-v', 1]]),
        ]),
    'phagozytose': dict(
        schritte=[
            dict(t='**Erkennen:** der Makrophage erkennt den Erreger mit seinen Mustererkennungs-Rezeptoren (PRR)',
                 an=['s1', 't1'], bew={'lys': [16, 18]}),
            dict(t='**Umfließen:** er umschließt den Erreger und nimmt ihn in ein Bläschen auf (Endozytose)', an=['s2', 't2']),
            dict(t='**Lysosomen** wandern zum Bläschen und entleeren ihre Enzyme hinein',
                 an=['s3a', 'lys', 't3'], bew={'lys': [0, 0]}, puls=['lys']),
            dict(t='**Auflösen:** der Erreger wird zerlegt (Phagozytose). Die Zelle setzt Zytokine frei, die weitere Abwehrzellen anlocken',
                 an=['s4', 't4'], puls=['frag']),
        ]),
    'mhc': dict(
        schritte=[
            dict(t='**Jede Körperzelle** zeigt auf **MHC I** Peptide aus ihrem Inneren: „was gerade gebaut wird“',
                 puls=['p1'], bew={'k1': [0, -30], 'k2': [0, -30], 'h1': [0, -30], 'h2': [0, -30]}),
            dict(t='Eine **T-Killerzelle** (CD8) prüft das Peptid auf MHC I und dockt mit ihrem Rezeptor an',
                 an=['k1', 'k2'], bew={'k1': [0, 0], 'k2': [0, 0]}),
            dict(t='**Dendritische Zellen** zeigen auf **MHC II** Stücke aufgenommener Erreger', puls=['p2']),
            dict(t='Daran bindet die **T-Helferzelle** (CD4). Merke: MHC II → Helfer, MHC I → Killer',
                 an=['h1', 'h2'], bew={'h1': [0, 0], 'h2': [0, 0]}),
        ]),
    'antikoerper': dict(
        schritte=[
            dict(t='Ein Antikörper hat die Form eines **Y**: zwei **schwere Ketten** …', an=['schwer', 'lschwer'],
                 bew={'ag1': [-34, -22], 'ag2': [34, -22]}),
            dict(t='… und zwei **leichte Ketten**', an=['leicht', 'lleicht']),
            dict(t='Die beiden Arme (**Fab**) binden das passende **Antigen**',
                 an=['ag1', 'ag2', 'lfab1', 'lfab2', 'lag'], bew={'ag1': [0, 0], 'ag2': [0, 0]}),
            dict(t='Der Stamm (**Fc**) dockt an Immunzellen oder an C1 (Komplement) an', an=['fc'], puls=['fc']),
        ]),
    'antikoerper-verlauf': dict(
        nur=['cursor'],
        schritte=[
            dict(t='**1. Kontakt** mit dem Erreger: noch gibt es keine passenden Antikörper', an=['cursor']),
            dict(t='Zuerst kommt **IgM**: zeigt eine frische Infektion an', an=['igm1'], bew={'cursor': [52, 0]}),
            dict(t='Danach folgt **IgG**; es bleibt länger, Gedächtniszellen entstehen', an=['igg1'], bew={'cursor': [120, 0]}),
            dict(t='**2. Kontakt** mit demselben Erreger: wieder etwas IgM …', an=['igm2'], bew={'cursor': [178, 0]}),
            dict(t='… aber die Gedächtniszellen liefern **IgG schnell und sehr hoch**. Das ist das Prinzip der Impfung',
                 an=['igg2', 'txt'], bew={'cursor': [298, 0]}),
        ]),
    # ---------- Allergie ----------
    'mastzelle': dict(
        schritte=[
            dict(t='Eine **Mastzelle** mit Granula voller **Histamin** (und Heparin), z. B. unter der Schleimhaut',
                 aus=['ige1', 'pfeil', 'm2', 'ige2', 'al', 'alt', 'hist', 'ht', 't2', 'u2'],
                 bew={'ige1': [0, -26], 'al': [-50, -34], 'hist': [-26, 26]}),
            dict(t='**Sensibilisierung:** nach dem ersten Kontakt bilden Plasmazellen **IgE**; es setzt sich mit Fc auf die Mastzelle',
                 an=['ige1'], bew={'ige1': [0, 0]}),
            dict(t='**Erneuter Kontakt** mit dem Allergen', an=['pfeil', 'm2', 'ige2', 't2']),
            dict(t='Das Allergen verbindet zwei IgE (**Crosslinking**)', an=['al', 'alt'], bew={'al': [0, 0]}, puls=['al']),
            dict(t='Die Mastzelle entleert ihre Granula: **Histamin wird frei** → Allergiesymptome',
                 an=['hist', 'ht', 'u2'], bew={'hist': [0, 0]}),
        ]),

    # ---------- Hämostase und Thrombose ----------
    'primaere-haemostase': dict(
        schritte=[
            dict(t='Eine Verletzung: das Endothel fehlt, das **Kollagen** darunter liegt frei',
                 puls=['koll'], bew={'a1': [-30, -40], 'adp': [0, 18]}),
            dict(t='**Adhäsion:** vWF bindet am Kollagen, ein Thrombozyt hält sich mit seinem **vWF-Rezeptor (GP Ib)** fest',
                 an=['a1', 'l1'], bew={'a1': [0, 0]}),
            dict(t='**Aktivierung:** der Thrombozyt bildet Fortsätze und schüttet **ADP, Serotonin und Thromboxan A₂** aus',
                 an=['a2', 'adp', 'l2'], bew={'adp': [0, 0]}),
            dict(t='Die Botenstoffe locken und aktivieren weitere Thrombozyten', fluss=[['zufluss', 'lila-v', 5]], puls=['adp']),
            dict(t='**Aggregation:** Fibrinogen verbindet die Thrombozyten über **GP IIb/IIIa** → weißer Thrombus',
                 an=['agg', 'l3'], puls=['agg']),
        ]),
    'kaskade': dict(
        schritte=[
            dict(t='Eine **Verletzung** reißt das Endothel auf. Darunter liegt der **Gewebefaktor (III)**', puls=['tf'],
                 aus=['ext', 'int', 'zu', 'x', 'thr', 'fib', 'net']),
            dict(t='**Extrinsisch (1):** der Gewebefaktor aktiviert Faktor **VII**', an=['ext'], fluss=[['e1', 'gruen-v', 3]]),
            dict(t='**Intrinsisch (2):** XII wird an negativen Oberflächen aktiv (z. B. Glas) → XI → IX mit VIII', an=['int'],
                 fluss=[['i1', 'blau-v', 2]]),
            dict(t='**Gemeinsame Endstrecke (3):** beide Wege aktivieren **Faktor X**; Xa bildet mit Va einen Komplex', an=['zu', 'x'],
                 puls=['x'], fluss=[['e2', 'gruen-v', 3], ['i2', 'blau-v', 3]]),
            dict(t='Aus Prothrombin (II) wird **Thrombin (IIa)**', an=['thr'], puls=['thr']),
            dict(t='Thrombin schneidet die Stäbchen **Fibrinogen (I)** zu **Fibrin**', an=['fib'], fluss=[['fw', 'rot-v', 3]]),
            dict(t='**XIIIa** vernetzt die Fibrinfäden. Das Netz fängt Blutzellen ein: ein **stabiles, rotes Gerinnsel**', an=['net'],
                 puls=['net']),
            dict(t='**Vitamin K** brauchen II, VII, IX und X. Merke **1972**', puls=['kk']),
        ]),
    'virchow': dict(
        schritte=[
            dict(t='Virchow-Trias, Faktor 1: der **Blutfluss** ist verändert (Stase), v. a. in Venen', an=['c1', 'l1']),
            dict(t='Faktor 2: die **Gefäßwand** ist verändert, v. a. in Arterien', an=['c2', 'l2']),
            dict(t='Faktor 3: die **Blutzusammensetzung** ist verändert (Thrombophilie), v. a. in Venen', an=['c3', 'l3']),
            dict(t='Diese drei Faktoren begünstigen eine **Thrombose**', an=['tri'], puls=['tri']),
        ]),
    'fibrinolyse': dict(
        schritte=[
            dict(t='Ein **roter Thrombus**: Fibrinnetz mit eingefangenen Erythrozyten', aus=['pf', 'enz', 'sp', 'dd', 'ld']),
            dict(t='Das Endothel bildet **tPA**; tPA wandelt Plasminogen in **Plasmin**', an=['enz'], puls=['enz']),
            dict(t='**Plasmin** spaltet die Fibrinfäden', an=['pf', 'sp'], puls=['fib']),
            dict(t='Das Netz zerfällt. Übrig bleiben Spaltstücke im Blut: **D-Dimere**, ein Hinweis auf eine Thrombose',
                 aus=['fib'], an=['dd', 'ld']),
        ]),
    # ---------- Muskel ----------
    'sarkomer': dict(
        nur=['ca'],
        ursprung={'tl': [95, 121], 'tr': [265, 121], 'il': [93, 41], 'ir': [267, 41]},
        schritte=[
            dict(t='Ein **Sarkomer** in Ruhe: von Z-Streifen zu Z-Streifen, Aktin (blau) und Myosin (rot) überlappen teilweise'),
            dict(t='**Ca²⁺** wird aus dem sarkoplasmatischen Retikulum frei und bindet an Troponin; Tropomyosin gibt die Bindungsstellen am Aktin frei',
                 an=['ca']),
            dict(t='**Kraftschlag:** die Myosinköpfe binden und kippen von 90° auf 45°: sie ziehen das Aktin zur Mitte',
                 puls=['myo'], bew={'al': [20, 0], 'ar': [-20, 0]}, gr={'tl': [0.69, 1], 'tr': [0.69, 1], 'il': [0.68, 1],
                                                                     'ir': [0.68, 1], 'h': [0.33, 1], 'sl': [0.87, 1]}),
            dict(t='Die Z-Streifen rücken zusammen: **I-Streifen und H-Zone werden schmal, der A-Streifen bleibt gleich** (Verkürzung ca. 0,4 µm)'),
            dict(t='**ATP** löst die Köpfe, Ca²⁺ wird zurückgepumpt: das Sarkomer entspannt sich wieder',
                 aus=['ca'], bew={'al': [0, 0], 'ar': [0, 0]}, gr={'tl': 1, 'tr': 1, 'il': 1, 'ir': 1, 'h': 1, 'sl': 1}),
        ]),

    # ---------- Atemgase ----------
    'o2-bindungskurve': dict(
        schritte=[
            dict(t='Trägt man die O₂-Sättigung gegen den pO₂ auf, entsteht eine **S-förmige Kurve**',
                 aus=['links', 'rechts', 'lr', 'll', 'ven', 'art', 'p50'], fluss=[['nweg', 'akz-v', 4]]),
            dict(t='**Positive Kooperativität:** jedes gebundene O₂ erleichtert das nächste, deshalb steigt die Kurve zwischen ca. 20 und 60 % steil an',
                 fluss=[['nweg', 'akz-v', 4]]),
            dict(t='**Lunge (arteriell):** 100 mmHg → 97 %. Ab ca. 90 % (ca. 60 mmHg) ist die Kurve flach: mehr O₂ bringt dort kaum noch etwas',
                 an=['art'], puls=['art']),
            dict(t='**Gewebe (venös):** 40 mmHg → 75 %. Auf dem Weg hat das Hb gut ein Fünftel seines O₂ abgegeben',
                 an=['ven'], puls=['ven']),
            dict(t='**P50 ≈ 27 mmHg:** bei diesem pO₂ ist die Hälfte des Hb beladen', an=['p50']),
            dict(t='**Rechtsverschiebung:** bei gleichem pO₂ weniger Sättigung, das Hb gibt O₂ leichter ab', an=['rechts', 'lr'],
                 puls=['rechts']),
            dict(t='**Linksverschiebung:** das Hb hält O₂ fester', an=['links', 'll'], puls=['links']),
        ]),
    # ---------- Vegetatives Nervensystem ----------
    'vns-aufbau': dict(
        schritte=[
            dict(t='**Sympathikus:** das 1. Neuron liegt im Seitenhorn (Th1–L2). Seine **kurze** Faser endet im Grenzstrang, Überträger ACh (N)',
                 an=['sym'], aus=['par', 'mot'], fluss=[['sp1', 'rot-v', 2]]),
            dict(t='Das 2. Neuron zieht mit **langer** Faser zum Organ und schüttet **Noradrenalin** aus', fluss=[['sp2', 'rot-v', 3]]),
            dict(t='**Parasympathikus:** das 1. Neuron (Hirnstamm, S2–S4) hat eine **lange** Faser bis nahe ans Organ, ACh (N)',
                 an=['par'], fluss=[['pp1', 'blau-v', 3]]),
            dict(t='Das 2. Neuron ist **kurz** und schüttet **ACh** auf muskarinische Rezeptoren (M) aus', fluss=[['pp2', 'blau-v', 1]]),
            dict(t='Zum Vergleich die **Willkürmotorik**: nur **eine** Synapse, direkt am Muskel, ACh (N)',
                 an=['mot'], fluss=[['mo', 'grau-v', 4]]),
        ]),
    'auge-pupille': dict(
        schritte=[
            dict(t='Ausgangslage: beide Pupillen mittelweit', gr={'pl': 1.8, 'pr': 0.6}, aus=['tl', 'tr', 'ul', 'ur']),
            dict(t='**Parasympathikus (M₃):** der ringförmige **M. sphincter pupillae** zieht sich zusammen → **Miosis** (eng)',
                 gr={'pl': 1}, an=['tl', 'ul']),
            dict(t='**Sympathikus (α₁):** die strahlenförmigen Fasern des **M. dilatator pupillae** ziehen auf → **Mydriasis** (weit)',
                 gr={'pr': 1}, an=['tr', 'ur']),
        ]),
    # ---------- Pharmaka ----------
    'agonist-antagonist': dict(
        schritte=[
            dict(t='Drei gleiche **Rezeptoren** in der Zellmembran, noch unbesetzt',
                 aus=['u1', 'u2', 'u3'], bew={'tr': [0, -44], 'ag': [0, -44], 'ant': [0, -44], 'tr2': [0, -40]}),
            dict(t='Der körpereigene **Transmitter** (z. B. Noradrenalin, ACh) passt hinein → **Signal** in die Zelle',
                 an=['tr', 's1', 'u1'], bew={'tr': [0, 0]}),
            dict(t='Ein **Agonist** (z. B. Salbutamol) passt ebenso und löst das **Signal wie echt** aus',
                 an=['ag', 's2', 'u2'], bew={'ag': [0, 0]}),
            dict(t='Ein **Antagonist** (z. B. Betablocker, Atropin) besetzt den Rezeptor, löst aber **kein Signal** aus …',
                 an=['ant', 's3', 'u3'], bew={'ant': [0, 0]}),
            dict(t='… und der Transmitter kommt nicht mehr an seinen Platz', an=['tr2'], bew={'tr2': [0, 0]}, puls=['tr2']),
        ]),

    # ---------- Niere ----------
    'niere-schnitt': dict(
        schritte=[
            dict(t='Blut kommt über die **A. renalis** in die Niere (ca. 20 % des HZV)', fluss=[['aweg', 'rot-v', 5]]),
            dict(t='In der **Rinde** liegen die Glomeruli: sie filtern den Primärharn', puls=['rinde']),
            dict(t='Im **Mark** (Pyramiden) liegen Henle-Schleifen und Sammelrohre: hier wird der Harn konzentriert', puls=['pyr']),
            dict(t='Der Harn fließt in die **Nierenkelche** und sammelt sich im **Nierenbecken**', puls=['becken']),
            dict(t='Über den **Harnleiter** geht er zur Blase', fluss=[['hweg', 'gelb-v', 4]]),
            dict(t='Das gereinigte Blut verlässt die Niere über die **V. renalis**', fluss=[['vweg', 'blau-v', 5]]),
        ]),
    'nephron': dict(
        schritte=[
            dict(t='Blut kommt über das **Vas afferens** zum **Glomerulus (1)** in der Bowman-Kapsel',
                 fluss=[['aff', 'rot-v', 3]], aus=['lp', 'lh', 'ld', 'ls']),
            dict(t='**Filtration:** Primärharn tritt in die Kapsel. Das Blut verlässt den Glomerulus wieder **als Arteriole** (Vas efferens)',
                 fluss=[['aff', 'rot-v', 3], ['eff', 'rot-v', 3]], puls=['glom']),
            dict(t='Erst danach bildet es das **zweite Kapillarnetz** rund um die Tubuli. Es nimmt alles auf, was zurückgeholt wird',
                 fluss=[['eff', 'rot-v', 2], ['kap', 'rot-v', 6]], puls=['kap']),
            dict(t='**Proximaler Tubulus (2):** hier werden ca. **60 %** zurückresorbiert, z. B. Na⁺, Glukose und Aminosäuren',
                 an=['lp'], fluss=[['prox', 'gelb-v', 4], ['kap', 'rot-v', 4]]),
            dict(t='**Henle-Schleife (3):** hinab ins Mark und wieder hinauf. Der aufsteigende Ast holt Na⁺, K⁺ und Cl⁻ heraus, der absteigende gibt Wasser ab (Gegenstromprinzip)',
                 an=['lh'], fluss=[['henle', 'gelb-v', 5], ['kap', 'rot-v', 4]]),
            dict(t='**Distaler Tubulus (4):** Na⁺ (RAAS) und Ca²⁺ (Parathormon) werden geregelt', an=['ld'],
                 fluss=[['dist', 'gelb-v', 4], ['kap', 'rot-v', 4]]),
            dict(t='**Sammelrohr (5):** ADH regelt, wie viel Wasser zurückgeht; der Rest fließt zum Nierenbecken', an=['ls'],
                 fluss=[['sam', 'gelb-v', 5], ['kap', 'rot-v', 4]]),
        ]),
    'filtrationsdruck': dict(
        schritte=[
            dict(t='Der **hydrostatische Druck** in der Kapillare (55 mmHg) presst Flüssigkeit in den Bowman-Raum',
                 an=['hy', 'thy'], aus=['ko', 'bo', 'ne', 'tko', 'tbo', 'tne']),
            dict(t='Dagegen zieht der **kolloidosmotische Druck** der Plasmaproteine (25–30 mmHg) Wasser zurück', an=['ko', 'tko']),
            dict(t='Und die gefüllte **Bowman-Kapsel** drückt dagegen (15 mmHg)', an=['bo', 'tbo']),
            dict(t='Übrig bleibt ein **Netto-Filtrationsdruck von ca. 10 mmHg**: er filtert 180 l Primärharn am Tag',
                 an=['ne', 'tne'], fluss=[['fweg', 'gelb-v', 4]]),
        ]),
    'gegenstrom': dict(
        schritte=[
            dict(t='Der Harn fließt durch die **Henle-Schleife**: hinab ins Mark, dann wieder hinauf',
                 fluss=[['lweg', 'akz-v', 7]], aus=['w1', 'w2', 'w3', 's1', 's2', 's3', 'sl', 'osm']),
            dict(t='**Aufsteigender Ast:** der NKCC2 pumpt Na⁺, K⁺ und 2 Cl⁻ ins Gewebe; für Wasser ist er dicht',
                 an=['s1', 's2', 's3', 'sl'], fluss=[['na1', 'rot-v', 2], ['na2', 'rot-v', 2], ['na3', 'rot-v', 2]]),
            dict(t='Das **Mark wird salzig**: die Osmolarität steigt von 400 auf 1200 mosmol/l', an=['osm'], puls=['osm']),
            dict(t='**Absteigender Ast:** er lässt Wasser durch, und das Wasser folgt dem Sog ins salzige Gewebe',
                 an=['w1', 'w2', 'w3'], fluss=[['h1', 'blau-v', 2], ['h2', 'blau-v', 2], ['h3', 'blau-v', 2]]),
            dict(t='Der Harn wird so konzentriert und treibt den NKCC2 wieder an: ein Kreislauf mit wenig Energie',
                 fluss=[['lweg', 'akz-v', 7], ['na2', 'rot-v', 2], ['h2', 'blau-v', 2]]),
        ]),
    # ---------- RAAS, ADH, Calcium ----------
    'raas': dict(
        schritte=[
            dict(t='**Auslöser (1):** der Blutdruck sinkt oder es kommt weniger Na⁺ im Urin an; dazu der Sympathikus (β₁)',
                 an=['ausl'], puls=['niere'], aus=['renin', 'ang1', 'ace', 'ang2', 'wirk', 'ziel'], fluss=[['blut', 'rot-v', 4]]),
            dict(t='Die **Polkissenzellen** der Niere geben **Renin (2)** ins Blut ab', an=['renin'],
                 fluss=[['rw', 'gelb-v', 3], ['blut', 'rot-v', 4]]),
            dict(t='Im Blut schwimmt **Angiotensinogen** aus Leber und Fettgewebe. Renin schneidet davon **Angiotensin I (3)** ab',
                 an=['ang1'], puls=['agn', 'ang1'], fluss=[['blut', 'rot-v', 4]]),
            dict(t='**ACE (4)** aus dem Lungenendothel kürzt es weiter zu **Angiotensin II**', an=['ace', 'ang2'], puls=['ang2'],
                 fluss=[['aw', 'gelb-v', 3], ['blut', 'rot-v', 4]]),
            dict(t='**Angiotensin II wirkt (5):** Gefäße eng, **Aldosteron** (Niere hält Na⁺), **ADH** (Wasser), **Durst** und Salzappetit',
                 an=['wirk']),
            dict(t='Mehr Volumen und engere Gefäße: **der Blutdruck steigt**', an=['ziel'], puls=['ziel']),
        ]),
    'jga': dict(
        schritte=[
            dict(t='Blut fließt durch das **Vas afferens** in den Glomerulus und verlässt ihn durch das **Vas efferens**',
                 fluss=[['af', 'rot-v', 4], ['ef', 'rot-v', 3]], aus=['lpk', 'lmd']),
            dict(t='Der **distale Tubulus** läuft direkt am Gefäßpol seines eigenen Glomerulus vorbei',
                 fluss=[['tweg', 'gelb-v', 4]]),
            dict(t='Die **Macula densa** in seiner Wand misst die Na⁺-Konzentration im Tubulus', an=['lmd'], puls=['md'],
                 fluss=[['tweg', 'gelb-v', 4]]),
            dict(t='Die **Polkissenzellen** in der Wand des Vas afferens setzen **Renin** frei (sie tragen β₁-Rezeptoren)',
                 an=['lpk'], puls=['pk'], fluss=[['rweg', 'gruen-v', 3]]),
        ]),
    'gfr-arteriolen': dict(
        ursprung={'af': [77, 100], 'ef': [283, 100]},
        schritte=[
            dict(t='Normal: Blut strömt durch das Vas afferens in den Glomerulus und durch das Vas efferens hinaus',
                 gr={'af': [1, 0.62], 'ef': [1, 1.75]}, aus=['taf', 'tef', 'druck', 'gfr', 'nsar', 'ace'],
                 fluss=[['bweg', 'rot-v', 6]]),
            dict(t='Der **Blutdruck fällt**. Gegenregelung 1: **PGE₂ weitet das Vas afferens**', gr={'af': 1}, an=['taf'],
                 fluss=[['bweg', 'rot-v', 6]]),
            dict(t='Gegenregelung 2: **Angiotensin II verengt das Vas efferens**', gr={'ef': 1}, an=['tef'],
                 fluss=[['bweg', 'rot-v', 6]]),
            dict(t='Das Blut staut sich im Glomerulus, der **Druck steigt**: die **GFR bleibt gleich**', an=['druck', 'gfr'],
                 fluss=[['fw', 'gelb-v', 2]]),
            dict(t='**NSAR** verhindern das Weitstellen → die GFR fällt', gr={'af': [1, 0.62]}, an=['nsar'], aus=['gfr', 'druck']),
            dict(t='**ACE-Hemmer und Sartane** verhindern das Engstellen → die GFR fällt ebenfalls',
                 gr={'af': 1, 'ef': [1, 1.75]}, an=['ace']),
        ]),
    'adh-aquaporin': dict(
        schritte=[
            dict(t='**Ohne ADH** ist die Sammelrohrzelle für Wasser fast dicht; Aquaporin-2 liegt in Vesikeln in der Zelle',
                 aus=['aq', 'wa', 'wl', 'adh', 'adhl', 'sig'], bew={'adh': [34, 0]}),
            dict(t='**ADH** kommt mit dem Blut und bindet am Vasopressin-Rezeptor', an=['adh', 'adhl'], bew={'adh': [0, 0]}),
            dict(t='Signal in die Zelle: die Vesikel mit **Aquaporin-2** wandern zur Harnseite', an=['sig'],
                 bew={'ves': [-34, 0]}),
            dict(t='Sie bauen die Aquaporine in die Membran ein. Jetzt folgt **Wasser** dem salzigen Mark zurück ins Blut',
                 aus=['ves'], an=['aq', 'wa', 'wl'], fluss=[['h1', 'blau-v', 4], ['h2', 'blau-v', 4]]),
        ]),
    'calcium': dict(
        schritte=[
            dict(t='Das freie **Ca²⁺ im Blut** wird für Muskel, Nerv und Gerinnung gebraucht', puls=['blut'],
                 aus=['pth', 'ct', 'vd', 'ni']),
            dict(t='**Knochen** speichern 99 %. **PTH** lässt Osteoklasten Ca²⁺ (und Phosphat) freisetzen',
                 an=['pth'], fluss=[['kweg', 'akz-v', 3]]),
            dict(t='**Vitamin D₃** steigert die Aufnahme aus dem **Darm**', an=['vd'], fluss=[['dweg', 'akz-v', 3]]),
            dict(t='In der **Niere** holen PTH und Vitamin D Ca²⁺ zurück (aber weniger Phosphat)', an=['ni'],
                 fluss=[['nweg', 'akz-v', 3]]),
            dict(t='**Calcitonin** ist der Gegenspieler, hat aber nur geringe Bedeutung', an=['ct'], fluss=[['cweg', 'grau-v', 1]]),
        ]),

    # ---------- Neue Bilder ----------
    'energie-systeme': dict(
        nur=['cursor'],
        schritte=[
            dict(t='Die Belastung beginnt: sofort verfügbar ist das gespeicherte **ATP**, mit maximaler Energie', an=['cursor', 'atp'],
                 aus=['leg']),
            dict(t='Nach etwa **6 s** ist es verbraucht. **Kreatinphosphat** überträgt sein Phosphat auf ADP', an=['krp'],
                 bew={'cursor': [30, 0]}),
            dict(t='Die **anaerobe Glykolyse** springt an: schneller als die aerobe, aber durch H⁺ und Schmerz begrenzt', an=['an'],
                 bew={'cursor': [52, 0]}),
            dict(t='Nach knapp **1 min** ist das Kreatinphosphat leer. Ab 1–2 min liefert die **aerobe Glykolyse** reichlich Energie',
                 an=['ae'], bew={'cursor': [122, 0]}),
            dict(t='Nach knapp **60 min** läuft die **Fettsäureoxidation** an. Sie braucht viel O₂, deshalb muss das Tempo sinken (Marathon)',
                 an=['fett', 'leg'], bew={'cursor': [182, 0]}),
            dict(t='Deshalb kann der Sprinter nicht lange und der Marathonläufer nicht so schnell laufen', bew={'cursor': [212, 0]}),
        ]),

    'ueberkompensation': dict(
        nur=['frueh'],
        schritte=[
            dict(t='**Trainingsreiz:** während und nach der Belastung sinkt die Leistungsfähigkeit (Stoffwechselkapazität)',
                 an=['l1'], aus=['l2', 'l3', 'l5', 'treppe', 'leg'], fluss=[['k1', 'akz-v', 1]]),
            dict(t='**Erholung:** Transkriptionsfaktoren werden aktiv, die Zelle baut auf', an=['l2'], fluss=[['k2', 'akz-v', 1]]),
            dict(t='**Überkompensation:** mehr Muskelprotein und mitochondriale Enzyme als vorher', an=['l3'], puls=['l3']),
            dict(t='Kommt lange kein neuer Reiz, **geht der Zugewinn wieder zurück**', an=['l5'], fluss=[['k3', 'akz-v', 1]]),
            dict(t='Ist die Pause **zu kurz**, trifft der nächste Reiz eine noch erschöpfte Zelle: keine Überkompensation („Abtraining“)',
                 an=['frueh'], puls=['frueh']),
            dict(t='Der nächste Reiz **zur richtigen Zeit** (auf dem Gipfel): die Leistung steigt Stufe um Stufe. Besser wird man in den Pausen',
                 aus=['frueh'], an=['treppe', 'leg'], fluss=[['treppe', 'gruen-v', 1]]),
        ]),

    'ermuedung-signal': dict(
        schritte=[
            dict(t='Ein Muskel unter Anstrengung. Afferente Nervenendigungen mit Sensoren liegen dicht unter den Faszien',
                 aus=['hp', 'la', 'atp', 'mehr', 'emp']),
            dict(t='Es häufen sich **H⁺** an. Allein erzeugen sie **keine** Empfindung', an=['hp']),
            dict(t='Dazu **Laktat** – immer noch keine Empfindung', an=['la']),
            dict(t='Erst mit extrazellulärem **ATP**, also **alle drei zusammen**, feuert der Nerv: Aktionspotenziale laufen zum Rückenmark',
                 an=['atp'], fluss=[['ap', 'akz-v', 2]]),
            dict(t='**Frequenzkodierung:** mehr Metaboliten → mehr Aktionspotenziale', an=['mehr'], fluss=[['ap', 'akz-v', 7]]),
            dict(t='Im **Gehirn** entsteht die Empfindung **Ermüdung oder Schmerz**: eine Schutzfunktion des ZNS',
                 an=['emp'], puls=['hirn'], fluss=[['ap', 'akz-v', 7]]),
        ]),

    'atempumpe': dict(
        ursprung={'ll': [180, 86], 'lr': [180, 86], 'thorax': [180, 150], 'zw': [180, 236]},
        schritte=[
            dict(t='Ruhe: das **Zwerchfell** wölbt sich als Kuppel unter die Lunge'),
            dict(t='**Einatmung:** das Zwerchfell kontrahiert, die Kuppel senkt sich. Es leistet ca. **80 %** der Ruheatmung',
                 gr={'zw': [1, 0.55]}),
            dict(t='Die **Mm. intercostales externi** heben die schräg stehenden Rippen: der **Thorax weitet sich**',
                 gr={'thorax': [1.06, 1]}),
            dict(t='Sog im Pleuraspalt: die **Lunge dehnt sich** mit, Luft strömt ein',
                 gr={'ll': [1.07, 1.08], 'lr': [1.07, 1.08]}, fluss=[['rein', 'akz-v', 4]]),
            dict(t='**Ausatmung** in Ruhe ist **passiv**: die elastischen Rückstellkräfte der Lunge ziehen alles zurück, Luft strömt aus',
                 gr={'zw': 1, 'thorax': 1, 'll': 1, 'lr': 1}, fluss=[['raus', 'akz-v', 4]]),
        ]),
    'alveole-diffusion': dict(
        nur=['ery', 'eryr'],
        schritte=[
            dict(t='**O₂-armes Blut** kommt in die Kapillare an der Alveole', an=['ery'], aus=['eb', 'er', 'pfeile'],
                 bew={'eryr': [93, 0]}),
            dict(t='**O₂** diffundiert aus der Alveole ins Blut, **CO₂** in die Alveole. Die Trennwand ist nur **0,2 µm** dünn',
                 an=['pfeile'], bew={'ery': [93, 0]}, fluss=[['o2', 'rot-v', 3], ['co2', 'grau-v', 3]]),
            dict(t='Nach **0,25 s** sind die Partialdrücke ausgeglichen: das Blut ist **O₂-reich**', aus=['ery'], an=['eryr']),
            dict(t='Die Kontaktzeit beträgt aber ca. **0,75 s**. Die Reserve braucht man unter Belastung, wenn das Blut schneller fließt',
                 bew={'ery': [280, 0], 'eryr': [280, 0]}),
        ]),

    'glatter-muskel': dict(
        nur=['blk'],
        schritte=[
            dict(t='Eine **glatte Muskelzelle**, z. B. in der Gefäßwand, in Ruhe', aus=['na', 'cam', 'p'], bew={'na': [0, -30]}),
            dict(t='Der Sympathikus schüttet **Noradrenalin** aus; es bindet an **α₁-Rezeptoren**', an=['na'], bew={'na': [0, 0]}),
            dict(t='Der **L-Typ-Ca²⁺-Kanal** wird aktiviert (durch Anhängen eines energiereichen Phosphats)', puls=['kanal']),
            dict(t='**Ca²⁺ strömt ein** und bindet an **Calmodulin** (im Skelettmuskel wäre es Troponin)', an=['cam'],
                 fluss=[['ca', 'akz-v', 4]]),
            dict(t='Eine Kinase phosphoryliert die **Myosin-Leichtketten**: sie werden aktiv', an=['p'], puls=['fil'],
                 fluss=[['ca', 'akz-v', 2]]),
            dict(t='Die Zelle **kontrahiert** → in der Gefäßwand bedeutet das **Vasokonstriktion**', gr={'zelle': [0.84, 1.1]}),
            dict(t='**Calcium-Antagonisten** („-dipin“) blockieren den L-Typ-Kanal: weniger Kontraktion, der **Blutdruck sinkt**',
                 an=['blk'], aus=['cam', 'p'], gr={'zelle': 1}),
        ]),

    'windkessel': dict(
        nur=['cursor'],
        ursprung={'wk': [200, 90]},
        schritte=[
            dict(t='**Systole:** das Herz kontrahiert, die Klappe öffnet, Blut strömt in die Aorta', an=['cursor'], aus=['zu'],
                 gr={'herz': 0.86, 'wk': [1, 1.6]}, bew={'cursor': [14, 0]}, fluss=[['blut', 'rot-v', 6]]),
            dict(t='Die elastische Aortenwand wird **gedehnt** und speichert einen Teil des Drucks (ca. 120 mmHg)', puls=['wk'],
                 fluss=[['blut', 'rot-v', 6]]),
            dict(t='**Diastole:** die Klappe schließt, das Herz erschlafft und füllt sich wieder', an=['zu'], gr={'herz': 1},
                 bew={'cursor': [44, 0]}, fluss=[['blut', 'rot-v', 3]]),
            dict(t='Die Wand **federt zurück** und schiebt das Blut weiter (**Windkessel**): der Druck fällt nur auf ca. 80 mmHg, nicht auf null',
                 gr={'wk': 1}, bew={'cursor': [88, 0]}, fluss=[['blut', 'rot-v', 3]]),
            dict(t='Schlag für Schlag pendelt der Druck zwischen **systolisch** und **diastolisch**; das Blut fließt ohne Pause',
                 bew={'cursor': [280, 0]}, fluss=[['blut', 'rot-v', 4]]),
        ]),
    'hagen-poiseuille': dict(
        schritte=[
            dict(t='Ein **enges Gefäß** (Radius r): hoher Widerstand, wenig Fluss', aus=['g2'], fluss=[['f1', 'rot-v', 2]]),
            dict(t='**Doppelter Radius:** der Widerstand sinkt auf **1/16**. Bei gleichem Druck fließt viel mehr Blut',
                 an=['g2'], fluss=[['f1', 'rot-v', 2], ['f2', 'rot-v', 12]]),
            dict(t='Die glatte Muskulatur der Media stellt den Radius ein. **Vasokonstriktion:** der Widerstand steigt steil, der Fluss bricht ein',
                 gr={'t2': [1, 0.5]}, fluss=[['f1', 'rot-v', 2], ['f2', 'rot-v', 2]]),
            dict(t='Deshalb ist der Radius der **Hauptregler des TPR** und der wichtigste Faktor beim Bluthochdruck',
                 gr={'t2': 1}, fluss=[['f1', 'rot-v', 2], ['f2', 'rot-v', 12]]),
        ]),
    'organ-durchblutung': dict(
        schritte=[{'t': '**Ruhe:** der Darm bekommt am meisten (ca. 30 %), die Nieren ca. 20 %, Gehirn und Muskulatur je ca. 15 %, Haut und Fett ca. 20 %', 'aus': ['sym'], 'fluss': [['v-gehirn', 'rot-v', 2], ['v-myo', 'rot-v', 1], ['v-muskel', 'rot-v', 2], ['v-darm', 'rot-v', 4], ['v-niere', 'rot-v', 3], ['v-haut', 'rot-v', 3]]}, {'t': '**Sport:** die Muskulatur braucht viel Blut; ihre Durchblutung steigt bis aufs **20-Fache**, auch der Herzmuskel bekommt mehr', 'gr': {'g-muskel': [1, 2.2], 'g-myo': [1, 1.5]}, 'fluss': [['v-gehirn', 'rot-v', 2], ['v-myo', 'rot-v', 2], ['v-muskel', 'rot-v', 11], ['v-darm', 'rot-v', 4], ['v-niere', 'rot-v', 3], ['v-haut', 'rot-v', 3]]}, {'t': '**Nach dem Essen:** mehr Blut für Darm und Leber (Nährstoffe aufnehmen, Giftstoffe entfernen)', 'gr': {'g-muskel': 1, 'g-myo': 1, 'g-darm': [1, 1.8]}, 'fluss': [['v-gehirn', 'rot-v', 2], ['v-myo', 'rot-v', 1], ['v-muskel', 'rot-v', 2], ['v-darm', 'rot-v', 8], ['v-niere', 'rot-v', 3], ['v-haut', 'rot-v', 3]]}, {'t': '**Überhitzung:** mehr Hautdurchblutung zur Kühlung', 'gr': {'g-darm': 1, 'g-haut': [1, 1.8]}, 'fluss': [['v-gehirn', 'rot-v', 2], ['v-myo', 'rot-v', 1], ['v-muskel', 'rot-v', 2], ['v-darm', 'rot-v', 4], ['v-niere', 'rot-v', 3], ['v-haut', 'rot-v', 7]]}, {'t': '**Schock:** der Sympathikus drosselt Haut, Fett und Verdauung (**Zentralisation**) → Blässe, weniger Urin. Gehirn und Herz behalten ihr Blut', 'an': ['sym'], 'gr': {'g-haut': [1, 0.3], 'g-darm': [1, 0.3], 'g-niere': [1, 0.5]}, 'fluss': [['v-gehirn', 'rot-v', 2], ['v-myo', 'rot-v', 1], ['v-muskel', 'rot-v', 1], ['v-darm', 'rot-v', 1], ['v-niere', 'rot-v', 1]]}]),

    'starling': dict(
        schritte=[
            dict(t='Blut fließt von der Arteriole durch die **Kapillare** zur Venole', fluss=[['blut', 'rot-v', 5]],
                 aus=['fil', 'rueck', 'lymph', 'hydro', 'onko']),
            dict(t='Am Anfang drückt der **Blutdruck** (ca. 30 mmHg gegen 5 mmHg im Gewebe) Flüssigkeit hinaus: ca. **20 l pro Tag**',
                 an=['fil', 'hydro'], fluss=[['blut', 'rot-v', 5], ['o1', 'akz-v', 2], ['o2', 'akz-v', 2]]),
            dict(t='**Albumin** kann nicht hinaus. Es erzeugt den **kolloidosmotischen Druck**, der Wasser zurückzieht',
                 an=['onko'], puls=['alb'], fluss=[['blut', 'rot-v', 5], ['o1', 'akz-v', 2], ['o2', 'akz-v', 2]]),
            dict(t='Entlang der Kapillare **sinkt der Blutdruck**. Am Ende überwiegt der Sog: Wasser kommt zurück',
                 an=['rueck'], fluss=[['blut', 'rot-v', 5], ['o1', 'akz-v', 2], ['o2', 'akz-v', 2], ['i1', 'akz-v', 2], ['i2', 'akz-v', 1]]),
            dict(t='Es wird immer etwas mehr filtriert als zurückgeholt. Den Rest bringt die **Lymphe** zurück ins Venensystem',
                 an=['lymph'], fluss=[['blut', 'rot-v', 5], ['o1', 'akz-v', 2], ['o2', 'akz-v', 2], ['i1', 'akz-v', 2], ['i2', 'akz-v', 1],
                                      ['lw', 'akz-v', 3]]),
            dict(t='**Ödem:** fehlt Albumin (z. B. Leberinsuffizienz, Mangelernährung), fehlt der Sog. Die Flüssigkeit bleibt im Gewebe',
                 aus=['alb', 'rueck', 'onko'],
                 fluss=[['blut', 'rot-v', 5], ['o1', 'akz-v', 3], ['o2', 'akz-v', 3], ['lw', 'akz-v', 3]]),
        ]),
    'gefaess-weite': dict(
        schritte=[{'t': 'Ein Gefäß im Querschnitt: innen das **Endothel**, darum die **glatte Muskulatur** der Media', 'aus': ['druck']}, {'t': '**Bayliss:** der Perfusionsdruck steigt, die **Gefäßwand wird gedehnt**', 'an': ['druck'], 'gr': {'wand': 1.16}}, {'t': 'Mechanisch gesteuerte **Ca²⁺-Kanäle** öffnen, die Zelle wird weniger negativ, viele spannungsabhängige Ca²⁺-Kanäle öffnen', 'puls': ['media']}, {'t': '**Kontraktion:** das Gefäß wird enger, die **Durchblutung bleibt gleich** (wichtig v. a. für die Niere)', 'aus': ['druck'], 'gr': {'wand': 0.9}}, {'t': '**NO:** Histamin, Serotonin oder Bradykinin binden am Endothel → die eNOS bildet NO aus Arginin', 'gr': {'wand': 1}, 'puls': ['endo'], 'fluss': [['n0', 'gruen-v', 1], ['n1', 'gruen-v', 1], ['n2', 'gruen-v', 1], ['n3', 'gruen-v', 1], ['n4', 'gruen-v', 1], ['n5', 'gruen-v', 1]]}, {'t': 'NO diffundiert in die Muskelschicht → **Relaxation**, das Gefäß wird weit (Vasodilatation). Nitroglycerin setzt ebenfalls NO frei', 'gr': {'wand': 1.14}, 'fluss': [['n0', 'gruen-v', 1], ['n1', 'gruen-v', 1], ['n2', 'gruen-v', 1], ['n3', 'gruen-v', 1], ['n4', 'gruen-v', 1], ['n5', 'gruen-v', 1]]}, {'t': 'Gegenspieler aus dem Endothel: **Endothelin-1**, der stärkste Vasokonstriktor', 'gr': {'wand': 0.82}, 'puls': ['endo'], 'fluss': [['n0', 'lila-v', 1], ['n1', 'lila-v', 1], ['n2', 'lila-v', 1], ['n3', 'lila-v', 1], ['n4', 'lila-v', 1], ['n5', 'lila-v', 1]]}]),
    'barorezeptor': dict(
        ursprung={'bp': [31, 378]},
        schritte=[
            {'t': 'Im Liegen: die **Pressorezeptoren (1)** im Karotissinus und im Aortenbogen messen ständig, wie stark die Wand gedehnt ist', 'puls': ['baro'], 'fluss': [['aff', 'akz-v', 3], ['aff2', 'akz-v', 3], ['vag', 'blau-v', 2], ['sym', 'rot-v', 1], ['sym2', 'rot-v', 1]]},
            {'t': 'Die **Afferenzen (2)** in den Hirnnerven IX und X melden das zum **Kreislaufzentrum (3)** in der Medulla oblongata', 'puls': ['zentrum'], 'fluss': [['aff', 'akz-v', 3], ['aff2', 'akz-v', 3], ['vag', 'blau-v', 2], ['sym', 'rot-v', 1], ['sym2', 'rot-v', 1]]},
            {'t': '**Aufstehen:** das Blut fließt schwerer aus den Beinvenen zurück. Vorlast und Schlagvolumen sinken, **der Blutdruck fällt**', 'gr': {'bp': [1, 0.55]}, 'fluss': [['aff', 'akz-v', 3], ['aff2', 'akz-v', 3], ['vag', 'blau-v', 2], ['sym', 'rot-v', 1], ['sym2', 'rot-v', 1]]},
            {'t': 'Die Arterienwand wird weniger gedehnt: die Rezeptoren **feuern seltener**', 'puls': ['baro'], 'fluss': [['aff', 'akz-v', 1], ['aff2', 'akz-v', 1], ['vag', 'blau-v', 2], ['sym', 'rot-v', 1], ['sym2', 'rot-v', 1]]},
            {'t': 'Das Kreislaufzentrum reagiert über die **Efferenzen (4)**: **Sympathikus hoch, Vagus runter**', 'puls': ['zentrum'], 'fluss': [['aff', 'akz-v', 1], ['aff2', 'akz-v', 1], ['sym', 'rot-v', 4], ['sym2', 'rot-v', 4], ['sym3', 'rot-v', 2]]},
            {'t': 'Die **Effektoren (5)**: innerhalb von **2 Herzschlägen** steigen Herzfrequenz und Kontraktilität, die **Arteriolen werden eng** (TPR steigt), das **Nebennierenmark** gibt Adrenalin ins Blut', 'puls': ['herz', 'nnm'], 'gr': {'art': [1, 0.45]}, 'fluss': [['aff', 'akz-v', 1], ['aff2', 'akz-v', 1], ['sym', 'rot-v', 4], ['sym2', 'rot-v', 4], ['sym3', 'rot-v', 2]]},
            {'t': '**Der Blutdruck steigt wieder.** Merke: ein akuter Abfall führt zu einem Anstieg, ein akuter Anstieg zu einem Abfall', 'gr': {'bp': 1, 'art': 1}, 'fluss': [['aff', 'akz-v', 3], ['aff2', 'akz-v', 3], ['vag', 'blau-v', 2], ['sym', 'rot-v', 1], ['sym2', 'rot-v', 1]]},
        ]),
}
