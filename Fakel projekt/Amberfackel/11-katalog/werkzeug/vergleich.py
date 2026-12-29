"""Kosten und Bauaufwand: liest /mnt/project-files/vergleich/UEBERSICHT.md und setzt daraus zwei Seiten."""
import re,html
Q="/mnt/project-files/vergleich/UEBERSICHT.md"; esc=html.escape
KEY=[("obelisk","obelisk"),("messerblock mit glasst","messerstein"),("messerblock mit glasr","messerblock"),("kleine glas","klein_edelstahl"),("tischfeuer","tischfeuer"),("jeffart","jeffart"),("baumarkt","produkt"),("große glas","glassaeule"),("glatter","glaszylinder"),("lochblech","lochblech"),("eck-glas","ecksteine"),("falten","falten"),("naturstein","glassteine")]
def key(n):
    for a,b in KEY:
        if a in n.lower(): return b
    raise SystemExit("Vergleich: Leuchte unbekannt: "+n)
ohne=lambda s:re.sub(r"\[([^\]]*)\]\([^)]*\)",r"\1",s).strip()
fett=lambda s:re.sub(r"\*\*(.+?)\*\*",r"<b>\1</b>",esc(ohne(s),quote=False))
def lesen():
    A={};h=""
    for z in open(Q).read().splitlines():
        if z.startswith("#"): h=(h.split("|")[0]+"|"+z.strip("# ") if z.startswith("###") else z.strip("# ")); A[h]=[]
        elif z.strip(): A[h].append(z)
    tab=lambda L:[[c.strip() for c in z.strip().strip("|").split("|")] for z in L if z.startswith("|")][2:]
    return A,tab
def seiten(TT,G):
    seite,kopf=G["seite"],G["kopf"]; A,tab=lesen(); nr={l["key"]:(i,l["name"]) for i,l,_,_ in TT}; o=""
    # Kosten: Spannen als liegende Balken, offener Balken heisst: ein Preis fehlt
    MX=3900; B=84.0; X=lambda v:v/MX*B
    def gruppe(titel,L):
        r=f'<div class="kog">{titel}</div>'
        for n,m,p,f in L:
            a,b=[int(x.replace(".","")) for x in re.search(r"([\d.]+) bis ([\d.]+)",p).groups()]; fehlt=p.startswith("mind"); k=key(ohne(n)); i,nm=nr[k]; f="" if f.strip()=="nichts" else f.replace("nichts, ","")
            if f and not f.startswith("Messerblock"): f="es fehlt: "+f.split(", vermutlich")[0].replace(" als Sonderguss","")
            r+=f'<div class="ko"><div class="n"><a href="#{k}">{esc(nm)}</a><span>{m} Module{", Edelstahl" if "Edelstahl" in n else ""}</span></div><div class="ba" style="width:{B}mm"><i class="{"off" if fehlt else ""}" style="left:{X(a):.1f}mm;width:{X(b)-X(a):.1f}mm"></i></div><div class="p">{"mindestens " if fehlt else ""}{p.split("mindestens ")[-1]} €</div><div class="f">{esc(f)}</div></div>'
        return r
    ach="".join(f'<span style="left:{X(v):.1f}mm">{v:,} €</span>'.replace(",",".") for v in range(0,MX+1,1000)).replace(">0 €<",">0<")
    git="".join(f'<u style="left:{X(v):.1f}mm"></u>' for v in range(0,MX+1,1000))
    E=[z for z in A["Ergebnis"]]; erg=fett(E[0]); li="".join(f'<div class="b li">{fett(z[2:])}</div>' for z in E if z.startswith("- "))
    sp="".join(f'<div class="b li">{fett(z[2:])}</div>' for z in A["So lässt sich sparen"] if z.startswith("- "))
    o+=seite(f'''<div class="inhalt pruef"><h2>Was kostet welche Leuchte?</h2><div class="kosten"><div class="chart"><div class="git" style="width:{B}mm">{git}</div><div class="ko kz"><div>Leuchte</div><div></div><div class="p">Gesamt</div><div>Hinweis</div></div>{gruppe("Tischleuchten",tab(A["Kosten|Tischleuchten"]))}{gruppe("Stehlampen",tab(A["Kosten|Stehlampen"]))}<div class="ach" style="width:{B}mm">{ach}</div><div class="kol"><i></i> Spanne vom günstigen bis zum teuren Fall <i class="off"></i> Mindestpreis, ein Teil hat noch keinen Preis</div></div>
<div class="tx"><p class="b p" style="font-size:9.4pt;line-height:1.5">{erg}</p>{li}</div></div>
<p class="bu" style="margin-top:3mm;width:262mm">Gesamtpreise mit bestückten LED-Modulen für ein Einzelstück, ohne Versand, Werkzeug und eigene Arbeit. Viele Teilepreise sind geschätzt, Angebote von Werkstätten liegen nicht vor. Auch die Kosten der LED-Module sind eine Schätzung vom 27.12.2026, kein Angebot (Seite <a href="#technik" data-ziel="technik" style="color:var(--amber);font-weight:600"></a>). Die Richtpreise in den Kapiteln gelten ohne LED-Module.</p></div>''',"","kosten",kopf("","Amberfackel Leuchtenkatalog","Kosten"))
    def rang(titel,L):
        r="".join(f'<tr><td class="a" style="font-size:12pt;color:var(--amber);font-family:Inter Display">{p}</td><td style="white-space:nowrap"><a href="#{key(n)}">{esc(nr[key(n)][1])}</a></td><td style="white-space:nowrap;font-weight:400">{esc(g)}</td><td style="font-weight:400">{fett(w)}</td></tr>' for p,n,g,w in L)
        return f'<div><div class="b h3 kn">{titel}</div><table class="vt rang"><tr><th>Platz</th><th>Leuchte</th><th>Gewicht</th><th>Was es leicht oder schwer macht</th></tr>{r}</table></div>'
    o+=seite(f'''<div class="inhalt pruef"><h2>Welche Leuchte ist leicht zu bauen?</h2><p class="b p" style="width:215mm;font-size:9pt;line-height:1.5;margin-bottom:2mm">Platz 1 ist am leichtesten. Die Reihenfolge ist eine Einschätzung aus den Unterlagen. Gewertet sind Sonderteile und Werkstätten, Lieferbarkeit, eigene Handarbeit, Gewicht und Änderungen, die vor dem Bau noch nötig sind. Die Netzseite zählt nicht als Hürde.</p>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:11mm">{rang("Tischleuchten",tab(A["Bauaufwand|Tischleuchten"]))}{rang("Stehlampen",tab(A["Bauaufwand|Stehlampen"]))}</div><div class="b h3 kn" style="padding-top:4mm">So lässt sich sparen</div><div style="columns:2;column-gap:11mm;font-size:8.2pt">{sp}</div></div>''',"","bauaufwand",kopf("","Amberfackel Leuchtenkatalog","Bauaufwand"))
    return o
