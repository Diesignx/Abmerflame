"""Liest die Unterlagen eines Leuchtenordners (Markdown, CSV) in eine Struktur fuer den Katalog."""
import re,csv,io,os,html,glob
P="/mnt/project-files/"
# Verlauf der Arbeit und Notizen zum 3D-Modell: bleiben im Ordner, nicht im Katalog
VERLAUF=re.compile(r"^geändert|^änderungen|^berichtigt|^stand von 3d-modell|im 3d-modell|^3d-modell und|^unterlagen|zwischen den unterlagen|^lesart|^gegenüber den wünschen|\(27\.12\.2026\)$",re.I)
# Kosten der LED-Module nach /mnt/project-files/kicad/modulkosten (27.12.2026). In den Ordnern der Leuchten steht zum Teil noch die erste Schaetzung vom 26.12.
DREI_TYPEN=("stehlampe-glaszylinder","stehlampe-faltenhuelle","stehlampe-produkt","stehlampe-glassteine")
def modulpreise(s,p):
    abc=any("/"+x+"/" in p for x in DREI_TYPEN)
    for a,b in (("600 bis 820 €","620 bis 1125 €" if abc else "550 bis 825 €"),("500 bis 650 €","470 bis 640 €" if abc else "415 bis 510 €"),("400 bis 550 €","475 bis 625 €"),("180 bis 285 €","185 bis 325 €"),(" Sechs Module liegen anteilig bei rund 475 bis 625 €, das ist nicht eigens angefragt"," Sechs Module schätzt er auf 475 bis 625 €")): s=s.replace(a,b)
    return s
B27="am 27.12.2026 bestätigt"
TASTER_TEXT=(("Typ und Ringfarbe des Tasters sind aus der Durchsicht","Der Typ des Tasters ist aus der Durchsicht"),("Der Nutzer hat weder Typ noch Ringfarbe bestätigt","Der Nutzer hat den Typ "+B27),("der Nutzer hat weder Typ noch Ringfarbe bestätigt","der Nutzer hat den Typ "+B27),("Der Nutzer hat Typ und Ringfarbe nicht bestätigt","Der Nutzer hat den Typ "+B27),("Typ und Ringfarbe hat der Nutzer nicht eigens bestätigt","Den Typ hat der Nutzer "+B27),("Vorschlag, Typ und Ringfarbe sind nicht bestätigt: grün","Typ "+B27+". Andere Ringfarben: grün"),("Typ und Farbe sind nicht eigens bestätigt","der Typ ist seit dem 27.12.2026 bestätigt"),("und vom Besteller nicht eigens bestätigt","und "+B27),("vom Besteller nicht eigens bestätigt",B27),("vom Nutzer nicht eigens bestätigt","vom Nutzer "+B27),("vom Nutzer noch nicht bestätigt","vom Nutzer "+B27),("vom Nutzer nicht bestätigt","vom Nutzer "+B27),("der Nutzer hat ihn noch nicht bestätigt","der Nutzer hat ihn "+B27),("der Nutzer hat ihn nicht bestätigt","der Nutzer hat ihn "+B27),("der Nutzer hat sie nicht bestätigt","der Nutzer hat den Typ "+B27),("Bestätigung des Nutzers für Typ und Ringfarbe des Tasters","Farbe des Leuchtrings am Taster: gezeichnet ist Rot, der Typ ist bestätigt"),("Bestätigung von Tastertyp und Ringfarbe durch den Nutzer (rot gewählt in der Durchsicht, grün und weiß gibt es auch für 5 V)","Farbe des Leuchtrings am Taster: gezeichnet ist Rot, Grün und Weiß gibt es auch für 5 V. Der Typ ist bestätigt"))
def tastertext(s):
    """Der Nutzer hat den Taster am 27.12.2026, 13:37 Uhr bestaetigt. Ordner, die das noch nicht nachgezogen haben, werden beim Lesen berichtigt, nur in Zeilen ueber diesen Taster."""
    z=s.split("\n")
    for i,l in enumerate(z):
        if re.search("MSM II 22|3-145-746|Tastertyp|Ringfarbe des Tasters",l):
            for a,b in TASTER_TEXT: l=l.replace(a,b)
            z[i]=l
    return "\n".join(z)
def lies(p):
    try: return tastertext(modulpreise(open(p,encoding="utf-8-sig").read(),p))
    except FileNotFoundError: return ""
def inline(s):
    """Markdown in Zeile -> HTML. Dateipfade bleiben als Pfade erkennbar, Links werden Links."""
    s=html.escape(s.strip(),quote=False)
    s=re.sub(r"!\[[^\]]*\]\([^)]*\)","",s)
    s=re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)",r'<a href="\2">\1</a>',s)
    s=re.sub(r"\[([^\]]+)\]\(([^)]+)\)",r"\1",s)
    s=re.sub(r"`([^`]+)`",r"<code>\1</code>",s); s=re.sub(r"\*\*([^*]+)\*\*",r"<b>\1</b>",s); s=re.sub(r"(?<!\w)\*([^*\n]+)\*(?!\w)",r"<i>\1</i>",s)
    # nackte Adressen: nur den Namen der Seite zeigen, der Verweis fuehrt auf die volle Adresse
    s=re.sub(r'(?<!["\w>])(https?://(?:www\.)?([^\s<)/]+)(?:/[^\s<)]*[^\s<).,;:])?)',lambda m:f'<a href="{m[1]}">{m[2]}</a>',s)
    return s
def bloecke(t):
    """Markdown in eine Liste von Bloecken: ('h',Stufe,Text) ('p',Text) ('li',Text,Nummer|None,Tiefe) ('tab',Kopf,Zeilen) ('img',Pfad,Alt)"""
    out=[]; z=t.splitlines(); i=0; code=False
    while i<len(z):
        l=z[i]
        if l.startswith("```"): code=not code; i+=1; continue
        if code: out.append(("code",l)); i+=1; continue
        if not l.strip(): i+=1; continue
        m=re.match(r"^(#{1,5})\s+(.*)",l)
        if m: out.append(("h",len(m[1]),m[2].strip())); i+=1; continue
        m=re.match(r"^\s*!\[([^\]]*)\]\(([^)]+)\)\s*$",l)
        if m: out.append(("img",m[2],m[1])); i+=1; continue
        if l.lstrip().startswith("|"):
            r=[]
            while i<len(z) and z[i].lstrip().startswith("|"): r.append([c.strip() for c in re.split(r"(?<!\\)\|",z[i].strip().strip("|"))]); i+=1
            if len(r)>1 and all(re.fullmatch(r":?-+:?",c or "-") for c in r[1]): out.append(("tab",r[0],r[2:]))
            else: out.append(("tab",[],r))
            continue
        m=re.match(r"^(\s*)(?:([-*+])|(\d+)[.)])\s+(.*)",l)
        if m:
            tx=m[4]; i+=1
            while i<len(z) and z[i].strip() and not re.match(r"^\s*(?:[-*+]|\d+[.)])\s+",z[i]) and not z[i].startswith(("#","|","```")) and (z[i].startswith((" ","\t")) or not re.match(r"^\S",z[i]) or True) and not re.match(r"^!\[",z[i]): tx+=" "+z[i].strip(); i+=1
            out.append(("li",tx,int(m[3]) if m[3] else None,len(m[1])//2)); continue
        tx=l.strip(); i+=1
        while i<len(z) and z[i].strip() and not re.match(r"^(#{1,5}\s|\||```|\s*(?:[-*+]|\d+[.)])\s+|!\[)",z[i]): tx+=" "+z[i].strip(); i+=1
        out.append(("p",tx))
    return out
def abschnitte(b,stufe=2):
    """Bloecke nach Ueberschriften der Stufe gliedern -> [(Titel, Bloecke)]"""
    o=[("",[])]
    for x in b:
        if x[0]=="h" and x[1]<=stufe:
            if x[1]==stufe: o.append((x[2],[]))
            else: o.append(("",[]))
        else: o[-1][1].append(x)
    return [a for a in o if a[0] or a[1]]
def leuchte(ordner):
    d=P+ordner+"/"; D={"ordner":ordner}
    b=bloecke(lies(d+"LIESMICH.md")); D["liesmich"]=b; A=abschnitte(b)
    D["titel"]=next((x[2] for x in b if x[0]=="h" and x[1]==1),ordner)
    D["einleitung"]=[x[1] for t,bl in A[:1] for x in bl if x[0]=="p" and not x[1].startswith("**Entwurf")]
    D["kennwerte"]=[]; 
    for t,bl in A:
        if t.lower().startswith("kennwerte"):
            for x in bl:
                if x[0]=="tab": D["kennwerte"]=[r for r in x[2] if len(r)>=2]; break
    m=re.search(r"https://claude\.ai/artifact/\w+",lies(d+"LIESMICH.md")); D["modell"]=m[0] if m else None
    def hol(f,*muster):
        o=[]
        for t,bl in abschnitte(bloecke(lies(d+f))):
            if any(re.search(q,t,re.I) for q in muster): o.append((t,bl))
        return o
    D["gefahren"]=hol("HINWEISE.md",r"gemeldete gefahren",r"^gefahren",r"auf gefahren gemeldet")
    D["pruefen"]=hol("HINWEISE.md",r"vor dem bau",r"vor dem kauf",r"vor dem bestellen")
    D["bauhinweise"]=hol("HINWEISE.md",r"^beim bau",r"hinweise zum bauen")
    D["betriebshinweise"]=hol("HINWEISE.md",r"betrieb")
    D["ungeprueft"]=hol("HINWEISE.md",r"nicht geprüft",r"nicht abdecken",r"noch offen")
    H=[(t,b) for t,b in abschnitte(bloecke(lies(d+"HINWEISE.md"))) if t and not re.search(r"lichtrechnung|flammenrechnung",t,re.I)]; D["hinweise"]=sorted(H,key=lambda x:0 if re.search("gefahren|durchsicht",x[0],re.I) else 1)
    D["hinweise_alle"]=[t for t,_ in abschnitte(bloecke(lies(d+"HINWEISE.md"))) if t]
    D["alternativen"]=abschnitte(bloecke(lies(d+"ALTERNATIVEN.md"))); D["abweichungen"]=[(t,b) for t,b in abschnitte(bloecke(lies(d+"ABWEICHUNGEN.md"))) if not VERLAUF.search(t)]; D["verlauf"]=[t for t,_ in abschnitte(bloecke(lies(d+"ABWEICHUNGEN.md"))) if VERLAUF.search(t)]
    D["montage"]=abschnitte(bloecke(lies(d+"05-endmontage/montage.md"))); D["bedienung"]=abschnitte(bloecke(lies(d+"06-installation/installation.md")))
    c=lies(d+"04-materialliste/materialliste.csv"); r=list(csv.reader(io.StringIO(c),delimiter=";")); D["teile_kopf"]=r[0] if r else []; D["teile"]=[x for x in r[1:] if any(x)] if r else []
    D["zeichnung"]=d+"03-aufbau/zeichnung.pdf" if os.path.exists(d+"03-aufbau/zeichnung.pdf") else None
    D["verdrahtung"]=d+"02-bauteile/elektronik/verdrahtungsplan.pdf" if os.path.exists(d+"02-bauteile/elektronik/verdrahtungsplan.pdf") else None
    D["stromlauf"]=sorted(glob.glob(d+"02-bauteile/elektronik/stromlaufplan/*.pdf"))
    return D
if __name__=="__main__":
    import sys,pypdf
    for o in "stehlampe-glassaeule stehlampe-lochblech stehlampe-glaszylinder stehlampe-faltenhuelle stehlampe-produkt stehlampe-glassteine stehlampe-ecksteine tischleuchte-glassaeule stehlampe-tischfeuer tischleuchte-messerblock tischleuchte-jeffart-glasstein obelisk-leuchte-klein".split():
        D=leuchte(o); wz=lambda A:sum(len(str(x).split()) for _,b in A for x in b)
        print(o,"| Kennwerte",len(D["kennwerte"]),"| Gefahren",sum(len(b) for _,b in D["gefahren"]),"| Pruefen",sum(len(b) for _,b in D["pruefen"]),"| Bau",sum(len(b) for _,b in D["bauhinweise"]),"| offen",sum(len(b) for _,b in D["ungeprueft"]),"| Altern.",wz(D["alternativen"]),"W | Abw.",wz(D["abweichungen"]),"W | Montage",wz(D["montage"]),"W | Bedienung",wz(D["bedienung"]),"W | Teile",len(D["teile"]),"| Zeichnung S.",len(pypdf.PdfReader(D["zeichnung"]).pages) if D["zeichnung"] else None,"| SL",[os.path.basename(x) for x in D["stromlauf"]])
