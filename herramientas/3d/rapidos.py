# Lista, por toma, los tramos entre cuadros renderizados que más cambian (dónde la interpolación deja «fantasmas»).
# Uso: python rapidos.py <carpeta-de-tomas>   → toma [(cambio, cuadro a, cuadro b), …]; con cambio > 45, mirar y renderizar los de en medio.
import os
import sys

import numpy as np
from PIL import Image
S = sys.argv[1].rstrip('/') + '/'
res=[]
for d in sorted(os.listdir(S)):
    fs=sorted(f for f in os.listdir(S+d) if f.endswith('.png') and len(f)==8)
    prev=None
    for f in fs:
        im=np.asarray(Image.open(S+d+'/'+f).convert('L').resize((162,288),Image.BOX),float)
        if prev is not None:
            df=np.abs(im-prev[1]); 
            # bloques 9x9: peor zona
            b=df.reshape(32,9,18,9).mean((1,3)); res.append((np.sort(b.ravel())[-12:].mean(),d,prev[0],int(f[:4])))
        prev=(int(f[:4]),im)
res.sort(reverse=True)
by={}
for m,d,a,b in res: by.setdefault(d,[]).append((round(m),a,b))
for d in by: print(d,by[d][:7])
