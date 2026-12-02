"""Planta do prédio da UFSC usado na apresentação (gera docs/planta/ufsc-*.svg e pontos.json).
A planta da casa de 3 andares fica salva em docs/planta/pontos_casa_avo.json."""
import json, os
W, H, M = 1000, 640, 60
TEMAS = {"escuro": dict(fundo="#0b131d", piso="#122030", sala="#10283a", parede="#d4e6f7", texto="#9fc2de", titulo="#ffffff"),
         "claro": dict(fundo="#ffffff", piso="#f6f8fb", sala="#e8f1f8", parede="#2c3e50", texto="#34495e", titulo="#1b2a38")}
CONTORNO = [(975,380),(1845,365),(1845,570),(1610,572),(1610,632),(1565,633),(1573,978),(1368,980),(1368,1025),(663,1018),(663,855),(815,850),(808,498),(975,493)]
SALAS = [("EEL010",[(1418,375),(1548,375),(1548,500),(1418,500)]),("EEL009",[(1548,375),(1698,375),(1698,500),(1548,500)]),
         ("EEL008",[(1698,375),(1845,375),(1845,500),(1698,500)]),("EEL004",[(663,855),(818,855),(818,1020),(663,1020)])]
ROTULOS = [("EEL010",(1483,410)),("EEL009",(1623,410)),("EEL008",(1771,410)),("EEL004",(740,885)),("PÁTIO",(1215,640)),("LINSE",(1030,960)),("LCS",(1465,935))]
PONTOS = [("EEL010",(1483,455)),("EEL009",(1623,455)),("EEL008",(1771,455)),("EEL004",(740,950)),("patio meio",(1215,700)),("frente do LINSE",(1030,900)),("frente do LCS",(1465,880))]
xs=[p[0] for p in CONTORNO]; ys=[p[1] for p in CONTORNO]
s=min((W-2*M)/(max(xs)-min(xs)),(H-M-90)/(max(ys)-min(ys)))
ox=M+((W-2*M)-s*(max(xs)-min(xs)))/2-s*min(xs); oy=90+((H-M-90)-s*(max(ys)-min(ys)))/2-s*min(ys)
T=lambda x,y:(round(ox+s*x,1),round(oy+s*y,1))
pts=lambda P:" ".join(f"{a},{b}" for a,b in (T(*p) for p in P))
raiz=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); d=os.path.join(raiz,"docs","planta")
for nome,t in TEMAS.items():
    o=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Segoe UI, Helvetica, Arial, sans-serif">',
       f'<rect width="{W}" height="{H}" fill="{t["fundo"]}"/>', f'<polygon points="{pts(CONTORNO)}" fill="{t["piso"]}"/>']
    o+= [f'<polygon points="{pts(P)}" fill="{t["sala"]}" stroke="{t["parede"]}" stroke-width="5"/>' for _,P in SALAS]
    o.append(f'<polygon points="{pts(CONTORNO)}" fill="none" stroke="{t["parede"]}" stroke-width="9" stroke-linejoin="miter"/>')
    for txt,p in ROTULOS:
        a,b=T(*p); o.append(f'<text x="{a}" y="{b}" text-anchor="middle" dominant-baseline="middle" font-size="17" font-weight="600" letter-spacing="1.5" fill="{t["texto"]}">{txt}</text>')
    o.append(f'<text x="{M}" y="56" font-size="28" font-weight="700" letter-spacing="4" fill="{t["titulo"]}">UFSC · DEPARTAMENTO DE ENGENHARIA ELÉTRICA</text></svg>')
    open(os.path.join(d,f"ufsc-{nome}.svg"),"w",encoding="utf-8").write("\n".join(o))
dados={"andares":[{"id":1,"nome":"UFSC","planta":"planta/ufsc"}],"pontos":{}}
for n,p in PONTOS:
    x,y=T(*p); dados["pontos"][n]={"x":round(100*x/W,1),"y":round(100*y/H,1),"andar":1,"rotulo":n if n.startswith("EEL") else n.capitalize(),"comodo":n}
json.dump(dados,open(os.path.join(d,"pontos.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=2)
print("ok",len(PONTOS))
