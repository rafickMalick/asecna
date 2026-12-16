"""Télécharge les photos (Wikimedia Commons) et le logo dans assets/photos, puis reconstruit le site.
Usage, depuis la racine : python3 outils/telecharger_photos.py"""
import os,sys,time,urllib.request
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,R); sys.dont_write_bytecode=True
import build
UA={"User-Agent":"asecna-refonte/1.0 (maquette non officielle)"}
liste=dict(build.DIST,logo=build.LOGO_URL); rates=[]
for nom,url in liste.items():
    ext="png" if url.lower().endswith("png") else "jpg"; f=os.path.join(R,"assets","photos",f"{nom}.{ext}")
    if os.path.exists(f): print("déjà là :",nom); continue
    try:
        d=urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=60).read()
        if len(d)<2000: raise ValueError("fichier trop petit")
        open(f,"wb").write(d); print("ok :",nom,len(d)//1024,"Ko")
    except Exception as e: rates.append(nom); print("ÉCHEC :",nom,e)
    time.sleep(1)
print("\nManquantes :",", ".join(rates) if rates else "aucune")
os.execv(sys.executable,[sys.executable,os.path.join(R,"build.py")])
