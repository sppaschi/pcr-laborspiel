# Bereitet assets/labor-original.png fuer das Spiel auf (Pfeil entfernen, Taq/SPITZEN-Beschriftung,
# PCR-Gefaess und Pipette herausloesen). Start: python3 assets/labor-bearbeiten.py
# Die Ergebnisse werden als Base64 in index.html (IMGSRC.labbg / IMGSRC.labpip) eingebettet.
from PIL import Image, ImageDraw, ImageFont
import numpy as np, os
HERE=os.path.dirname(os.path.abspath(__file__))
src=Image.open(os.path.join(HERE,'labor-original.png')).convert('RGB'); A=np.asarray(src).copy()
B=A.copy()
# --- 1) yellow triangle over stand: copy frame/tree/wall from neighbouring areas
for y in range(196,247):
    for x in range(72,134):
        if x<97:   B[y,x]=A[y-51,x]
        elif x<118:B[y,x]=A[165+((y-196)%30),x]
        else:      B[y,x]=A[y,x+224]
# --- 2) labels: Tag->Taq, PIPETTEN->SPITZEN
def relabel(box,text,size,fill=None):
    x0,y0,x1,y1=box; reg=A[y0:y1,x0:x1].reshape(-1,3)
    bg=tuple(int(v) for v in np.median(reg[reg.sum(1)>600],0)); ink=tuple(int(v) for v in reg[reg.sum(1).argmin()])
    im=Image.fromarray(B); d=ImageDraw.Draw(im); d.rectangle(box,fill=bg)
    f=ImageFont.truetype('/usr/share/fonts/truetype/crosextra/Carlito-Bold.ttf',size)
    tb=d.textbbox((0,0),text,font=f); w=tb[2]-tb[0]; h=tb[3]-tb[1]
    d.text(((x0+x1)/2-w/2-tb[0],(y0+y1)/2-h/2-tb[1]),text,font=f,fill=ink)
    B[:]=np.asarray(im)
relabel((542,597,601,628),'Taq',30)
relabel((952,717,1110,743),'SPITZEN',27)
# --- 3) PCR tube out of yellow rack
for y in range(592,666):
    for x in range(798,872): B[y,x]=A[y,x-72]
for y in range(666,694):
    for x in range(810,846): B[y,x]=A[y,x-31]
base=B.copy()
# --- 4) empty stand (pipette removed): region x65-140, y327-591
E=B.copy()
off={y:(A[y,150:200].astype(int).mean(0)-A[y+165,150:200].astype(int).mean(0)) for y in range(489,592)}
for y in range(327,592):
    for x in range(62,142):
        if y<461: E[y,x]=A[y,x+56] if x>=95 else A[y,x+112]
        elif y<489: E[y,x]=A[y,182]
        else: E[y,x]=np.clip(A[y+165,x].astype(int)+off[y],0,255)
im=Image.fromarray(E); d=ImageDraw.Draw(im)
d.rectangle((92,320,108,594),fill=(28,26,42)); d.rectangle((95,320,105,594),fill=(122,128,142)); d.rectangle((95,320,97,594),fill=(170,176,190))
E=np.asarray(im)
W0,W1=7,1536   # auf Seitenverhältnis 3:2 beschneiden
# --- 5) Dateien fürs Spiel: Hintergrund ohne Pipette + Pipetten-Ausschnitt
Image.fromarray(E[:,W0:W1]).save(os.path.join(HERE,'labor-hintergrund.webp'),quality=88,method=6)
Image.fromarray(base[:,W0:W1]).crop((48,315,143,596)).save(os.path.join(HERE,'labor-pipette.png'),optimize=True)
