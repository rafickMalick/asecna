"""Assemble dist/index.html (un seul fichier, hors ligne) et dist/web/ (à héberger). Lancer depuis la racine : python3 build.py"""
import json,re,os,hashlib,shutil,sys
os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,'.'); sys.dont_write_bytecode=True
import medias as md
from html import escape as X
B='https://www.asecna.aero/index.php/fr/'; A=B+'2014-03-31-16-47-51/'; Q=A+'2014-03-31-16-53-08/'; GV=A+'gouvernance/'; EM=B+'emploi/'; RH=EM+'ressources-humaines-asecna/'; PM=B+'publications-media/'; EC=B+'les-ecoles-asecna/'
AIM='https://ais.asecna.aero/'; VAC='https://vacancy.asecna.aero/'; AO=PM+'publications/appel-d-offres'; ANGA='https://www.anga-africa.org/'; YT='https://www.youtube.com/asecnaisone'
U=dict(atm=B+'nos-metiers/l-atm-air-traffic-management',met=B+'nos-metiers/meteorologie',cns=B+'nos-metiers/cns',
 eamac=EC+'eamac-ecole-africaine-de-la-meteorologie-et-de-l-aviation-civile',ernam=EC+'ernam-ecole-regionale-de-la-navigation-aerienne-et-du-management',ersi=EC+'ersi-ecole-regionale-de-securite-incendie',avsec=EC+'centre-de-formation-avsec-oaci')
T='https://thumb.wikimedia.org/wikipedia/commons/thumb/'
def th(p,f,w): return f'{T}{p}/{f}/{w}px-{f}'
P=dict(tour=th('5/58','Flughafen_M%C3%BCnchen_-_Tower_003.JPG',1280),avion=th('e/e7','ET-BAY%40PEK_%2820250810164115%29.jpg',1280),dakar=th('c/cb','Torre_de_control_de_Arlanda_03.jpg',1280),orage=th('0/0c','Cumulonimbus_Cloud_over_Africa_%28color%29.jpg',1920),radar=th('6/6b','Antenna_of_Airport_Surveillance_Radar.jpg',1280),nuit=th('d/d4','JAL_night_landing_at_Osaka_International_Airport.jpg',1280),calib=th('c/c7','Cessna_Citation_Sovereign_N680BF_FDK_MD1.jpg',1280),cotonou=th('9/9f','Cadjehoun_Airport_7821.jpg',1280),bamako=th('6/67','L%27a%C3%A9roport_international_Pr%C3%A9sident_Modibo_Ke%C3%AFta_de_Bamako-Senou.jpg',1280),eamac=th('1/1b','Portail_principal_EAMAC_Niamey.jpg',1280),feu=th('f/f3','Airport-firefighters-drill.jpg',960),aibd=th('d/db','A%C3%A9roport_international_Blaise_Diagne.jpg',1280),maint=th('a/a7','Radar_IATA_ZAG_ICAO_LDZA.JPG',1280))
DIST=dict(P)  # adresses distantes, utilisées par outils/telecharger_photos.py
def local(dossier,nom):
    for e in('jpg','jpeg','png','webp'):
        f=f'assets/{dossier}/{nom}.{e}'
        if os.path.exists(f): return f
# Photos : fichier local s'il existe (voir outils/telecharger_photos.py), sinon adresse distante.
# La tour et l'avion sont détourés au build (medias.tower, medias.plane) : plus aucun filtre SVG à calculer dans le navigateur.
LIEU={}  # position CSS des images détourées, dans le cadre de la photo d'origine
for k,u in DIST.items():
    f=local('photos',k)
    if not f: continue
    if k in('tour','avion') and md.Image:
        W,H=md.Image.open(f).size; cut=md.tower if k=='tour' else md.plane
        LIEU[k]=md.place(md.box([md.TOUR_HAUT,md.TOUR_FUT] if k=='tour' else [md.AV_CORPS],W,H),W,H)
        P[k]=md.image(k,(lambda f=f,cut=cut:cut(f)),md._sig(f)+k,web=(420,760) if k=='tour' else (640,1280),one=760 if k=='tour' else 960)
    else: P[k]=md.photo(k,f)
CUT={'tour':'tour' in LIEU,'avion':'avion' in LIEU}
LOGO_URL='https://www.asecna.aero/templates/asecna/images/asecna-logo.png'
LOGO=md.icon('logo',local('photos','logo')) if local('photos','logo') else LOGO_URL
LOCAL=all(v.startswith('§') for v in P.values())  # toutes les photos sont dans le site : les images 3D de secours ne servent plus
CR=[("Tour de contrôle de Munich (détourée)","DALIBRI","CC BY-SA 4.0","Flughafen_München_-_Tower_003.JPG"),("Airbus A350 (détouré, livrée remplacée par une livrée ASECNA fictive)","N509FZ","CC BY-SA 4.0","ET-BAY@PEK_(20250810164115).jpg"),("Tour de contrôle de Stockholm-Arlanda","Bene Riobó","CC BY-SA 4.0","Torre_de_control_de_Arlanda_03.jpg"),("Cumulonimbus au-dessus de l’Afrique","NASA, ISS 16","domaine public","Cumulonimbus_Cloud_over_Africa_(color).jpg"),("Antenne de radar d’aéroport","FBuHL09","CC BY-SA 4.0","Antenna_of_Airport_Surveillance_Radar.jpg"),("Atterrissage de nuit","Ken H / @chippyho","CC BY-SA 2.0","JAL_night_landing_at_Osaka_International_Airport.jpg"),("Cessna Citation Sovereign au décollage","Acroterion","CC BY-SA 4.0","Cessna_Citation_Sovereign_N680BF_FDK_MD1.jpg"),("Aéroport de Cotonou","GuillaumeG","CC BY-SA 4.0","Cadjehoun_Airport_7821.jpg"),("Radar d’aéroport","WizardOfOz","CC BY-SA 3.0","Radar_IATA_ZAG_ICAO_LDZA.JPG"),("Aéroport de Bamako-Sénou","Lin Diallo","CC BY-SA 4.0","L'aéroport_international_Président_Modibo_Keïta_de_Bamako-Senou.jpg"),("Entrée de l’EAMAC, Niamey","Barke11","CC BY-SA 4.0","Portail_principal_EAMAC_Niamey.jpg"),("Exercice de pompiers d’aéroport","DVIDSHUB","CC BY 2.0","Airport-firefighters-drill.jpg"),("Aéroport Blaise-Diagne, Dakar","Diop Barka","CC BY-SA 4.0","Aéroport_international_Blaise_Diagne.jpg")]
from urllib.parse import quote
crh=''.join(f'<li><a href="https://commons.wikimedia.org/wiki/File:{quote(f)}">{t}</a> : {a}, {l}</li>' for t,a,l,f in CR)
def ph(k,alt='',c='',lazy=True,sz='(max-width:900px) 92vw, 50vw'): return f'<img class="ph {c}" src="{P[k]}" sizes="{sz}" alt="{X(alt)}"'+(' loading="lazy" decoding="async"' if lazy else '')+'>'
AVI=(f'<img class="cut" src="{P["avion"]}" sizes="(max-width:900px) 56vw, 30vw" style="'+LIEU['avion'].replace(';','!important;')+'!important" alt="" decoding="async">') if CUT['avion'] else f'<img class="kk" src="{P["avion"]}" alt=""><img class="rr" src="{P["avion"]}" alt=""><img class="r2" src="{P["avion"]}" alt="">'
AV=f'''<div class="liv ph">{AVI}<svg viewBox="0 0 1257 838"><defs><linearGradient id="fn" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#1b4a9a"/><stop offset="1" stop-color="#0a2658"/></linearGradient><clipPath id="fc"><path d="M22 259L62 258Q74 259 81 267L99 289L174 369L207 387L100 391L84 384Z"/></clipPath></defs><g clip-path="url(#fc)"><path fill="url(#fn)" d="M0 240H240V410H0Z"/><path d="M60 392Q120 372 215 392L215 372Q120 352 40 340Z" fill="#F5B83D"/><path d="M40 338Q120 350 215 372L215 366Q120 342 40 326Z" fill="#fff"/></g><path fill="#f3f4f6" d="M384 411H454V439H384Z"/><path fill="#eceef1" d="M213 421H247V435H213Z"/><path d="M417 218Q432 225 446 247L426 247Z" fill="#1b4a9a"/><text x="866" y="397" transform="rotate(-1.9 866 397)" textLength="228" lengthAdjust="spacingAndGlyphs">ASECNA</text></svg></div>'''
TOURI=(f'<img class="cut" id="tphoto" src="{P["tour"]}" sizes="(max-width:900px) 30vh, 42vh" style="{LIEU["tour"]}" alt="">') if CUT['tour'] else f'<img class="k" id="tphoto" src="{P["tour"]}" alt=""><img class="solid" src="{P["tour"]}" alt="">'
g=json.load(open('data/geo.json'))
img=lambda n:md.raw('r-'+n,f'assets/rendus/{n}.webp')
SECOURS={f'r-{n}-{m}' for n in('plane','cloud','tower','radar') for m in('day','night')}  # images 3D affichées seulement si les photos manquent
font=lambda k,p,axes=None:md.font(k,p,axes)  # Archivo ne sert qu'aux titres : graisses 600 à 850, largeurs 100 à 125 %
menu=[
('agence',"L’Agence",[("Qui sommes-nous",[("Présentation et missions",'#agence','histoire role'),("États membres",'#etats','pays carte'),("Accords et conventions",Q+'accords-conventions',''),("Un peu d’histoire",Q+'un-peu-d-histoire','1959')]),
 ("Vision et engagement",[("Politique sécurité et QSE",A+'vision-et-engagement/politique-securite-et-qse','qualite'),("Manuel SSQE",A+'vision-et-engagement/manuel-ssqe','qualite'),("Coopération",A+'cooperation','oaci iata partenaires')]),
 ("Gouvernance",[("Direction générale",'#equipe','directeur equipe'),("Comité des ministres",GV+'comite-des-ministres',''),("Conseil d’administration",GV+'conseil-d-administration','pca'),("Contrôle financier",GV+'controle-financier',''),("Agence comptable",GV+'agence-comptable','')])]),
('metiers',"Métiers",[(None,[("ATM, gestion du trafic aérien",U['atm'],'controle aerien tour'),("Météorologie",U['met'],'meteo orage'),("CNS, communication, navigation, surveillance",U['cns'],'radar radio satellite'),("ANGA, navigation par satellite",ANGA,'sbas gps'),("Voir les métiers en images",'#metiers','')])]),
('expertises',"Expertises",[(None,[("Ingénierie et études",B+'expertises/ingenierie','genie civil'),("Maintenance",B+'expertises/maintenance',''),("Calibration",B+'expertises/calibration','controle en vol'),("Gestion aéroportuaire",B+'expertises/gestion-aeroportuaire','aeroport'),("Formation",B+'expertises/formation','')])]),
('aim',"AIM",AIM),
('ecoles',"Écoles",[(None,[("EAMAC, Niamey",U['eamac'],'ecole meteorologie aviation civile concours'),("ERNAM, Dakar",U['ernam'],'ecole navigation management'),("ERSI, Douala",U['ersi'],'ecole incendie pompier'),("Centre AVSEC/OACI, Dakar",U['avsec'],'surete')])]),
('emploi',"Emploi",[("Postuler",[("Postes vacants",VAC,'offres emploi recrutement concours'),("Nous rejoindre",EM+'nous-rejoindre/nous-rejoindre','recrutement'),("Stages",EM+'nous-rejoindre/nous-rejoindre','stage')]),("Carrières",[("Formation continue",EM+'carrieres/formation',''),("Mobilité",EM+'carrieres/mobilite',''),("Nos effectifs",EM+'effectifs/nos-effectifs','')]),
 ("Ressources humaines",[("Politique RH",RH+'notre-politique-rh',''),("Rémunération",RH+'remuneration','salaire'),("Nos valeurs",RH+'nos-valeurs',''),("Dialogue social",RH+'dialogue-social','')])]),
('medias',"Publications",[("Actualité",[("À la une",PM+'actualite/a-la-une','news'),("Communiqués",PM+'actualite/communiques','presse'),("Contacts presse",'#contacts','')]),("Publications",[("Rapports annuels",PM+'publications/rapports-annuels',''),("Bilan social",PM+'publications/bilan-social',''),("Appels d’offres",AO,'marche manifestation interet'),("Flash infos",PM+'publications/flash-infos','')]),("Médiathèque",[("Vidéothèque",PM+'mediatheque/videotheque','film'),("Photothèque",B,'photos')])]),
('agenda',"Agenda",B+'reunions-evenements/agenda'),
('contacts',"Contacts",[(None,[("Siège, Dakar",'#contacts','adresse'),("Représentations",'#contacts',''),("Délégations, Paris et Montréal",'#contacts','aan'),("Filiale ASECNA Services",B+'expertises/gestion-aeroportuaire',''),("Nous écrire",B+'contacts/ou-sommes-nous/nous-contacter','formulaire')])]),
]
def lk(t,u,k='',c=''): return f'<a href="{X(u)}"'+(f' data-k="{X(k)}"' if k else '')+(f' class="{c}"' if c else '')+f'>{t}</a>'
M=''
for k,t,c in menu:
    if isinstance(c,str): M+=f'<li class="top" data-k="{k}">{lk(t,c)}</li>'; continue
    p=''.join('<div>'+(f'<b>{h}</b>' if h else '')+'<ul>'+''.join(f'<li>{lk(*l)}</li>' for l in ls)+'</ul></div>' for h,ls in c)
    M+=f'<li class="top" data-k="{k}"><button aria-expanded="false">{t}</button><div class="panel">{p}</div></li>'
pair=lambda n,c='',alt='',a='loading="lazy"':f'<img class="d {c}" src="{img(n+"-day")}" alt="{alt}" {a}><img class="n {c}" src="{img(n+"-night")}" alt="" aria-hidden="true" {a}>'
earth=f'''<div class="sharp"><img class="d" src="{img('earth-day')}" alt="" width="1920" height="1300"><img class="n" src="{img('earth-night')}" alt="" width="1920" height="1300"></div>
<svg viewBox="0 0 1920 1300" aria-hidden="true">{''.join(f'<path class="st" d="{s["d"]}"/>' for s in g['states'])}{''.join(f'<path class="rt" pathLength="1" d="{r}"/>' for r in g['routes'])}{''.join(f'<circle class="ct" r="4" cx="{c[0]}" cy="{c[1]}"/>' for c in g['cities'].values())}{'<circle class="mv" r="5" cx="-20" cy="-20"/>'*len(g['routes'])}</svg>
<div class="blur"><img class="d" src="{img('earth-day-blur')}" alt="" width="1920" height="1300"><img class="n" src="{img('earth-night-blur')}" alt="" width="1920" height="1300"></div><div class="maplabel" aria-hidden="true"></div>'''
bea=''.join(f'<i class="bea" style="left:{x}%;top:{y}%;animation-delay:{d}s"></i>' for x,y,d in((61.6,3.75,0),(45.4,14.2,.6)))
states=''.join(f'<li><button data-y="{s["y"]}" data-x="{s["c"][0]}" data-cy="{s["c"][1]}">{s["n"]}</button></li>' for s in sorted(g['states'],key=lambda s:s['n'].replace('é','e')))
# keep path order = button order
order=sorted(g['states'],key=lambda s:s['n'].replace('é','e')); earth=re.sub(r'(<path class="st" d="[^"]*"/>)+',''.join(f'<path class="st" d="{s["d"]}"/>' for s in order),earth,count=1)
serv=[("ATM","Gestion du trafic aérien","Chaque avion garde sa route, son altitude et ses distances, de la montée à la descente.",[("Contrôle en route","la croisière, depuis les centres de contrôle"),("Contrôle d’approche","le guidage en montée et en descente"),("Gestion des flux","prévenir la congestion avant qu’elle arrive")],U['atm'],"Découvrir l’ATM"),
("MET","Météorologie aéronautique","Le temps qu’il fera sur la route, connu avant le décollage et suivi pendant le vol.",[("Protection des vols","l’assistance météo à l’équipage"),("Échange de données","collecte et diffusion des messages OPMET"),("Veille d’aérodrome","l’observation au plus près des pistes")],U['met'],"Découvrir la météorologie"),
("CNS","Communication, navigation, surveillance","Les équipements qui permettent de se parler, de se situer et d’être vu, même au-dessus de l’océan.",[("Communication","voix VHF et HF, liaison de données CPDLC"),("Navigation","VOR, ILS, DME, et le satellite (GNSS)"),("Surveillance","radar et ADS-B par satellite")],U['cns'],"Découvrir le CNS"),
("AIM","Information aéronautique","Les cartes, les procédures et les avis dont les équipages ont besoin pour préparer un vol.",[("Pour les pilotes et exploitants","un accès direct, sans passer par le reste du site"),("Service en ligne","ais.asecna.aero")],AIM,"Ouvrir le service AIM")]
servh=''.join(f'<div class="serv"><h3>{n}</h3><p class="p">{p}</p><ul class="dk">{"".join(f"<li><b>{a}</b> : {b}</li>" for a,b in l)}</ul><div>{lk(c,u,"","go")}</div></div>' for k,n,p,l,u,c in serv)
exps=[("Calibration","45 000 h","de contrôle en vol cumulées, avec des avions laboratoires, dans plus de 50 pays. Chaque signal d’aide à l’atterrissage est vérifié depuis le ciel.",B+'expertises/calibration'),
("Ingénierie et études","Pistes et tours","Génie civil, bâtiments techniques et équipements : l’agence étudie, appuie la maîtrise d’ouvrage et contrôle les travaux.",B+'expertises/ingenierie'),
("Maintenance","Préventive et curative","Télémaintenance et télésurveillance des installations, des véhicules de secours et des équipements radioélectriques.",B+'expertises/maintenance'),
("Gestion aéroportuaire","8 États","confient à l’agence la gestion de leurs activités aéronautiques nationales, par contrat de délégation.",B+'expertises/gestion-aeroportuaire'),
("Formation","3 écoles","et un centre de sûreté agréé par l’OACI, ouverts aussi à des candidats d’États non membres.",B+'expertises/formation')]
EXPH=['calib','cotonou','maint','bamako','eamac']
exph=''.join(f'<li class="{"on" if i==0 else ""}"><article>{ph(EXPH[i])}<h3>{t}</h3><div class="x"><span class="k">{k}</span><p>{p}</p>{lk("En savoir plus<span class=sr> sur "+t.lower()+"</span>",u,"","go")}</div><button class="hit" aria-expanded="{"true" if i==0 else "false"}" aria-label="Ouvrir : {t}"></button></article></li>' for i,(t,k,p,u) in enumerate(exps))
PORT=lambda i:(lambda f:f'<img src="{md.photo("por-"+i,f,web=(480,900),one=720)}" sizes="(max-width:900px) 46vw, 18vw" alt="" loading="lazy" decoding="async">' if f else '')(local('portraits',i))
por=lambda i:f'<label class="por{" has-img" if local("portraits",i) else ""}">{PORT(i)}<span aria-hidden="true">{i}</span><input class="sr" type="file" accept="image/*" data-por="{i}"><em>Ajouter la photo</em></label>'
dirs=[("Joachim Tchissambou Mboundou","Directeur de Cabinet du Directeur général","JM"),("Sidi Koné","Directeur de l’Exploitation de la Navigation Aérienne","SK"),("Arouna Rahimi Touré","Directeur Technique","AT"),("Mamadou Tall","Directeur des Ressources Humaines","MT"),("Mohamed Yattara","Directeur des Contrôles Internes et des Systèmes de Gestion SSQE","MY"),("Louis Prince Agbodjan","Directeur des Ressources Financières et du Budget","LA")]
dirh=''.join(f'<li>{por(i)}<h3>{n}</h3><p>{r}</p></li>' for n,r,i in dirs)
inst=[("Comité des ministres","Fatima Goukouni Weddeye","Présidente, ministre chargée de l’Aviation civile du Tchad",GV+'comite-des-ministres'),("Conseil d’administration","Sinaly Silue","Président depuis le 1er mai 2026, Côte d’Ivoire",GV+'conseil-d-administration'),("Contrôle financier","Lydia Ndiaye Camara","Contrôleur financier",GV+'controle-financier'),("Agence comptable","Yves Armand Iyock","Agent comptable",GV+'agence-comptable')]
insth=''.join(f'<li><a href="{u}">{o}</a><b>{n}</b><p>{r}</p></li>' for o,n,r,u in inst)
sch=[("EAMAC","École africaine de la météorologie et de l’aviation civile","Niamey, Niger. Depuis 1963, elle forme les cadres de la météo, de l’aviation civile, de l’électronique et de l’informatique.",U['eamac']),("ERNAM","École régionale de la navigation aérienne et du management","Dakar, Sénégal. Sûreté, gestion des aéroports, management et anglais, en formation continue et en BTS.",U['ernam']),("ERSI","École régionale de sécurité incendie","Douala, Cameroun. Bilingue, elle forme les pompiers d’aérodrome depuis 1964.",U['ersi']),("AVSEC","Centre de formation AVSEC/OACI","Dakar, Sénégal. La sûreté de l’aviation civile, dans un centre agréé par l’OACI.",U['avsec'])]
schh=''.join(f'<li><a href="{u}"><strong>{a}</strong><span class="c">{n}</span><p>{p.split(". ",1)[0]}<span class="dk">. {p.split(". ",1)[1]}</span></p><span class="go">Voir</span></a></li>' for a,n,p,u in sch)
news=[("Du 7 au 11 décembre 2026","ICAN 2026 : l’ASECNA porte à Malabo l’ambition d’un ciel africain intégré et modernisé",B),("Juillet 2026","Réunions statutaires",B),("8 mai 2026","Excellence opérationnelle : un contrat signé avec le Rwanda Standards Board",B),("7 mai 2026","ASECNA et Rwanda : deux accords pour l’aviation et le spatial africains",PM+'actualite/a-la-une/429-asecna-rwanda-une-cooperation-strategique-pour-l-aviation-et-le-spatial-africains')]
newsh=''.join(f'<li><a href="{u}"><span class="when">{d}</span><h3>{t}</h3></a></li>' for d,t,u in news)
reps="Bénin, Burkina Faso, Cameroun, Centrafrique, Comores, Congo, Côte d’Ivoire, Gabon, Guinée-Bissau, Guinée équatoriale, Madagascar, Mali, Mauritanie, Niger, Rwanda, Sénégal, Tchad, Togo".split(', ')
search='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="6.5"/><path d="m16 16 4.5 4.5"/></svg>'
css=open('src/style.css').read()
ff=f"@font-face{{font-family:Archivo;src:url({font('f-archivo','assets/polices/archivo-latin-standard-normal.woff2',dict(wght=(600,850),wdth=(100,125)))}) format('woff2');font-weight:600 850;font-stretch:100% 125%;font-display:swap}}@font-face{{font-family:'Instrument Sans';src:url({font('f-instrument','assets/polices/instrument-sans-latin-wght-normal.woff2')}) format('woff2');font-weight:400 700;font-display:swap}}"
css=re.sub(r"font-variation-settings:'wdth' (\d+)",r"font-stretch:\1%",css)
css=re.sub(r'(?<=[{;])(?!--)([a-z-]+):([^;{}]*svh[^;{}]*)',lambda m:f"{m[1]}:{m[2].replace('svh','vh')};{m[0]}",css)  # repli vh avant chaque valeur en svh
lib=''.join('<script>'+open(p).read().replace('</script','<\\/script').replace('//# sourceMappingURL','//')+'</script>' for p in('vendor/gsap.min.js','vendor/ScrollTrigger.min.js','vendor/SplitText.min.js','vendor/lenis.min.js'))
DASH=lambda d:f'<animate attributeName="stroke-dashoffset" values="0;-14" dur="{d}s" repeatCount="indefinite"/>'
JET="M13 0Q9-2 3-2L-3-11H-6L-3-2-9-1.6-11.5-5H-13L-12 0-13 5H-11.5L-9 1.6-3 2-6 11H-3L3 2Q9 2 13 0Z"
def deco(n):
    R=[("M-60 640C260 420 520 760 860 470S1300 120 1520 210","M-60 180C300 60 620 300 900 190S1320 420 1520 330",1250,170),("M1520 560C1180 700 900 380 560 520S140 260 -60 330","M1520 130C1200 260 880 70 600 200S180 120 -60 90",170,560),("M-60 420C240 620 560 250 820 380S1240 700 1520 520","M-60 760C340 640 660 820 980 660S1340 640 1520 720",1180,620)][n%3]
    rings=''.join(f'<circle cx="{R[2]}" cy="{R[3]}" r="60"><animate attributeName="r" values="20;260" dur="9s" begin="-{k*3}s" repeatCount="indefinite"/><animate attributeName="opacity" values="0;.5;0" dur="9s" begin="-{k*3}s" repeatCount="indefinite"/></circle>' for k in range(3))
    jets=''.join(f'<path class="jt" d="{JET}" transform="scale(1)"><animateMotion dur="{d}s" begin="-{s}s" repeatCount="indefinite" rotate="auto" path="{p}"/></path>' for p,d,s in((R[0],38,6+n*5),(R[1],52,21+n*4)))
    return f'<svg class="deco" viewBox="0 0 1440 900" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><path class="rl" d="{R[0]}">{DASH(3)}</path><path class="rl b" d="{R[1]}">{DASH(3)}</path><g class="rg">{rings}<circle class="dt" cx="{R[2]}" cy="{R[3]}" r="4"/></g>{jets}</svg>'
html=f'''<!DOCTYPE html>
<html lang="fr" data-mode="day"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>ASECNA, les routes du ciel | Concept de refonte non officiel</title>
<meta name="description" content="Concept non officiel de refonte du site de l’ASECNA : navigation aérienne, météo, information aéronautique, écoles et emplois dans 19 États membres.">
<meta name="robots" content="noindex"><meta name="theme-color" content="#1d5596">
<script>try{{var v=localStorage.getItem('vision')}}catch(e){{}}var h=new Date().getHours();var r=document.documentElement;r.dataset.mode=v||(h>=6&&h<18?'day':'night');r.classList.add('real')</script>
<style>{ff}{css}</style></head><body>
<a class="skip" href="#agence">Aller au contenu</a><div class="veil" style="position:fixed;inset:0;z-index:55;background:#071224;opacity:0;pointer-events:none"></div>
<svg width="0" height="0" style="position:absolute" aria-hidden="true"><filter id="ky" x="0" y="0" width="1" height="1" color-interpolation-filters="sRGB"><feColorMatrix values="1 0 0 0 0 0 1 0 0 0 0 0 1 0 0 14 0 -14 0 2.3"/></filter><filter id="rw" x="0" y="0" width="1" height="1" color-interpolation-filters="sRGB"><feColorMatrix values="1 0 0 0 0 1 0 0 0 0 1 0 0 0 .01 0 0 0 1 0"/><feComponentTransfer><feFuncR type="table" tableValues="0 .2 .4 .62 .88 .95 .96"/><feFuncG type="table" tableValues="0 .2 .4 .62 .88 .95 .96"/><feFuncB type="table" tableValues="0 .2 .4 .62 .88 .95 .97"/></feComponentTransfer></filter><filter id="kp" x="0" y="0" width="1" height="1" color-interpolation-filters="sRGB"><feColorMatrix values="1 0 0 0 0 0 1 0 0 0 0 0 1 0 0 12 0 -12 0 3.1"/></filter><filter id="lg" x="0" y="0" width="100" height="64" filterUnits="userSpaceOnUse" color-interpolation-filters="sRGB"><feGaussianBlur in="SourceGraphic" stdDeviation="3.2" result="b"/><feImage x="0" y="0" width="100" height="64" preserveAspectRatio="none" result="m"/><feDisplacementMap in="b" in2="m" scale="62" xChannelSelector="R" yChannelSelector="G"/></filter></svg>
<nav class="nav" data-on="dark" aria-label="Navigation principale"><div class="nav__bar"><div class="glass"></div><a class="logo" href="#haut" aria-label="ASECNA, retour en haut"><img src="{LOGO}" alt="" width="44" height="44" onerror="this.remove()"><span>ASECNA</span></a>
<div class="menuwrap"><ul class="menu"><span class="drop" aria-hidden="true"></span>{M}</ul></div>
<div class="tools"><button class="ic" data-search aria-label="Rechercher une rubrique">{search}</button><a class="ic only-d" href="https://www.asecna.aero/index.php/en/" hreflang="en" lang="en" aria-label="EN, English version">EN</a><button id="mode" class="sun" aria-pressed="false" aria-label="Passer en vision de nuit"><i></i></button><button class="ic burger" aria-expanded="false" aria-label="Ouvrir le menu"></button></div></div></nav>
<div class="voyage" id="haut" data-tone="dark"><div class="stage" aria-hidden="true"><div class="globe">{earth}</div><div class="shade"></div><div class="planew"><div class="plane"><div class="fb">{pair('plane')}</div>{AV}</div></div>
<div class="cl back fb"><div><div>{pair('cloud')}</div></div></div><div class="tower fb"><div class="in" style="position:absolute;inset:0"><img class="t d" src="{img('tower-day')}" alt="" loading="lazy"><img class="t n" src="{img('tower-night')}" alt="" loading="lazy"><div class="radar"><img class="d" src="{img('radar-day')}" alt="" loading="lazy"><img class="n" src="{img('radar-night')}" alt="" loading="lazy"></div>{bea}</div></div><div class="photo ph"><div class="in">{TOURI}<svg class="lum" viewBox="0 0 100 150" preserveAspectRatio="none"><defs><linearGradient id="g1" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#8fb9cf"/><stop offset=".45" stop-color="#e9b866"/><stop offset="1" stop-color="#8a5a22"/></linearGradient><linearGradient id="g2" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#ffd591"/><stop offset=".3" stop-color="#c98436"/><stop offset=".55" stop-color="#8d5823"/><stop offset=".62" stop-color="#e0a04c"/><stop offset="1" stop-color="#5f3a16"/></linearGradient></defs><path fill="url(#g1)" d="M31.8 20.4H61.2L59.2 31.2L33.8 31.8Z"/><path fill="url(#g2)" d="M21.3 38.2L47.1 35.7L72.4 38.2L67.3 57.6L47.1 56.3L26.4 58Z"/><path fill="url(#g2)" d="M29.2 61.2L47.1 59.6L65.5 61.2L61.8 69.5L47.1 68.1L31.8 69.9Z"/></svg><i class="halo"></i><i class="bea" style="left:43.2%;top:5.9%"></i><i class="bea" style="left:53.7%;top:5.9%;animation-delay:.6s"></i></div></div><div class="cl front fb"><div><div>{pair('cloud')}</div></div></div></div>
<div class="over"><header class="hero"><h1><span class="brand">ASECNA</span></h1><p class="slogan">Les routes du ciel, notre métier</p><p class="full">Agence pour la Sécurité de la Navigation Aérienne en Afrique et à Madagascar</p>
<div class="cta"><a class="btn" href="#metiers">Découvrir nos métiers</a><a class="btn gh" href="#ciel">Survoler notre ciel</a></div>
<div class="quick">{lk('Information aéronautique',AIM,'aim ais notam')}{lk('Appels d’offres',AO)}{lk('Postes vacants',VAC)}{lk('Espace connexion',B,'login identifiant')}</div></header>
<div role="region" aria-label="L’espace aérien et les États membres"><section class="step" id="ciel" data-nav="agence" data-off="-.35"><div><h2><span class="big"><span data-n="16127000">16&nbsp;127&nbsp;000</span>&nbsp;km²</span>de ciel sous une même veille</h2><p class="dk">C’est une fois et demie la superficie de l’Europe, un peu plus de la moitié de l’Afrique.</p><div class="duo"><div><b>6</b><span>régions d’information de vol</span></div><div><b>1959</b><span>l’année de la création, à Saint-Louis du Sénégal</span></div></div></div></section>
<section class="step" id="etats" data-nav="agence" data-off="-.1"><div><h2>19 États, un seul ciel</h2><p>Dix-huit pays africains et la France gèrent ensemble la sécurité de leur espace aérien. Choisissez un pays pour le repérer.</p><ul class="states">{states}<li><span>France (1959)</span></li></ul><p class="small">Les liaisons affichées sur la carte sont illustratives.</p></div></section></div></div></div>
<main class="sheet first" data-tone="light">
<section class="s" id="agence" data-nav="agence" data-off="0"><p class="manif">En 1959, les avions vont plus vite, plus haut, plus loin. Plutôt que de morceler leur ciel, des États choisissent de le veiller ensemble.</p>
<ol class="time" data-u><li><b>1959</b><p>La convention est signée le 12 décembre à Saint-Louis du Sénégal.</p></li><li><b>1974</b><p>Une nouvelle convention, à Dakar, redéfinit la vocation de l’agence.</p></li><li><b>2010</b><p>La Convention de Dakar révisée fixe le cadre actuel.</p></li><li><b>2024</b><p>Le Rwanda devient le 19e État membre.</p></li><span class="fill" aria-hidden="true"></span></ol></section>
<section id="metiers" data-nav="metiers" data-off="0" style="padding-top:calc(var(--sec)*.5)"><div style="padding:0 var(--pad)"><h2 data-l>Un vol, quatre services qui veillent</h2><p class="lead">Faites défiler pour découvrir ce que chaque métier apporte à l’équipage.</p></div>
<div class="met"><div class="scope tone-dark"><canvas class="fb" aria-hidden="true"></canvas><div class="shots ph"><figure class="on">{ph('dakar','Tour de contrôle d’aéroport au soleil couchant')}<figcaption>Tour de contrôle, aéroport de Stockholm-Arlanda</figcaption></figure><figure>{ph('orage','Cumulonimbus au-dessus de l’Afrique, vu de l’espace')}<figcaption>Orage au-dessus de l’Afrique, vu de la Station spatiale internationale</figcaption></figure><figure>{ph('radar','Antenne de radar de surveillance d’aéroport')}<figcaption>Antenne de radar de surveillance</figcaption></figure><figure>{ph('nuit','Avion de ligne à l’atterrissage, de nuit')}<figcaption>Approche de nuit, face au balisage de la piste</figcaption></figure></div></div><div>{servh}</div></div></section>
<section class="s" id="expertises" data-nav="expertises" data-off="0"><h2 data-l>L’expertise derrière la sécurité</h2><ul class="exp">{exph}</ul></section>
<section class="anga" id="anga" data-tone="dark" data-nav="metiers"><div><h2 data-l>ANGA, la précision venue du satellite</h2><p class="lead">Le programme de navigation augmentée pour l’Afrique corrige les signaux GPS et Galileo, pour des positions plus justes en Afrique et dans l’océan Indien.<span class="dk"> Le Rwanda accueillera son centre de contrôle de mission.</span></p><p style="margin-top:22px;display:flex;flex-wrap:wrap;gap:0 28px">{lk('Découvrir le programme ANGA',ANGA,'','go')}</p><p class="lead small dk" style="margin-top:10px">Il s’appuie sur le bureau conjoint JPO SatNav Africa.</p></div>
<div class="orbw"><svg class="orb" viewBox="0 0 600 600" role="img" aria-label="Schéma : un satellite relaie la position corrigée vers l’Afrique"><defs><clipPath id="disc"><circle cx="300" cy="300" r="158"/></clipPath></defs><g clip-path="url(#disc)"><image href="{img('earth-night')}" x="-49" y="95" width="614" height="416"/></g><circle cx="300" cy="300" r="158" fill="none" stroke="#4F8DFF" stroke-opacity=".7" stroke-width="2"/><circle class="o" cx="300" cy="300" r="222"/><circle class="o" cx="300" cy="300" r="280"/></svg><div class="spin" aria-hidden="true"><svg class="rays" viewBox="0 0 600 600"><path class="ray" d="M300 34 L232 168M300 34 L368 168M300 34 L300 146">{DASH(1.2)}</path></svg><svg class="sat" viewBox="-46 -9 92 18"><rect x="-9" y="-9" width="18" height="18" rx="3" fill="#fff"/><rect x="-46" y="-6" width="32" height="12" fill="#F5B83D"/><rect x="14" y="-6" width="32" height="12" fill="#F5B83D"/></svg></div></div></section>
<section class="s" id="equipe" data-nav="agence" data-off="0"><h2 data-l>Celles et ceux qui conduisent l’agence</h2>
<div class="team"><div class="dg">{por('PZ')}<h3>Prosper Zo’o Minto’o</h3><p><strong>Directeur général.</strong><span class="dk"> Nommé pour quatre ans, il assure la gestion de l’agence avec l’appui de six directeurs et d’un représentant dans chaque État membre.</span></p></div><ul class="dirs" data-u>{dirh}</ul></div>
<ul class="inst">{insth}</ul></section>
<section class="s" id="ecoles" data-nav="ecoles" data-off="0" style="padding-top:0"><h2 data-l>Apprendre le ciel</h2><p class="lead">Trois écoles et un centre de sûreté forment les professionnels de l’aviation civile africaine.</p><div class="duoph ph" data-u><figure>{ph("eamac","Entrée de l’EAMAC à Niamey")}<figcaption>L’entrée de l’EAMAC, à Niamey</figcaption></figure><figure class="dk">{ph("feu","Pompiers d’aéroport en exercice face aux flammes")}<figcaption>Exercice de pompiers d’aéroport (photo d’illustration)</figcaption></figure></div><ul class="sch">{schh}</ul></section>
<section class="s" id="actus" data-nav="medias" data-off="0" style="padding-top:0"><h2 data-l>En ce moment</h2><div class="news"><a class="une tone-dark" href="{B}"><div class="fb">{pair('plane')}</div>{ph('aibd','Aéroport international Blaise-Diagne de Dakar, de nuit')}<span class="when">12 décembre 2026</span><h3>L’ASECNA célèbre son anniversaire et dévoile son film institutionnel</h3><p>Une immersion dans ses métiers, ses technologies et son engagement quotidien.</p><span class="go">Lire l’actualité</span></a>
<div><ul class="nl">{newsh}</ul><p style="margin-top:14px;display:flex;flex-wrap:wrap;gap:0 28px">{lk('Toutes les actualités',PM+'actualite/a-la-une','','go')}{lk('Agenda et évènements',B+'reunions-evenements/agenda','','go')}</p></div></div></section>
<section class="s" id="ressources" data-nav="emploi" data-off="0" style="padding-top:0"><h2 data-l>Travailler avec l’ASECNA</h2><div class="res"><div><h3>Nous rejoindre</h3><p>Contrôle aérien, météo, technique, sécurité incendie, fonctions support.</p>{lk('Politique RH et valeurs',RH+'notre-politique-rh')}{lk('Formation et mobilité',EM+'carrieres/mobilite')}{lk('Candidatures et stages',EM+'nous-rejoindre/nous-rejoindre')}{lk('Voir les postes vacants',VAC,'','btn')}</div>
<div><h3>Appels d’offres</h3><p>Avis ouvert : constitution d’une base de données de bureaux d’études (études amont, TdR/CCTP, analyse des offres).</p>{lk('Coopération et partenaires',A+'cooperation')}{lk('ASECNA Services, la filiale',B+'expertises/gestion-aeroportuaire')}{lk('Consulter les avis',AO,'','btn')}</div>
<div><h3>Publications</h3>{lk('Rapports annuels',PM+'publications/rapports-annuels')}{lk('Bilan social',PM+'publications/bilan-social')}{lk('Communiqués',PM+'actualite/communiques')}{lk('Flash infos',PM+'publications/flash-infos')}{lk('Vidéothèque',PM+'mediatheque/videotheque')}{lk('Chaîne YouTube',YT)}</div></div></section>
</main>
<footer class="foot sheet" id="contacts" data-tone="dark" data-nav="contacts" data-off="0" style="background:#050C1B"><h2>Une question&nbsp;? Écrivez à <a href="mailto:contact@asecna.org">contact@asecna.org</a></h2>
<div class="cols"><div><h3>Siège</h3><p>Direction générale<br>Dakar, Sénégal</p><p style="margin-top:12px">{lk('Formulaire de contact',B+'contacts/ou-sommes-nous/nous-contacter')}</p></div><div><h3>Représentations</h3><ul class="reps">{''.join(f'<li>{r}</li>' for r in reps)}</ul></div><div><h3>Délégations</h3><ul><li>Paris</li><li>Montréal</li></ul></div>
<div><h3>Écoles</h3><ul><li>EAMAC : <a href="tel:+22720723662">+227 20 72 36 62</a></li><li>ERNAM : <a href="tel:+221338207104">+221 33 820 71 04</a></li><li>ERSI : <a href="tel:+23733372387">+237 33 37 23 87</a></li><li>AVSEC : <a href="tel:+221338204569">+221 33 820 45 69</a></li></ul></div></div>
<div class="end"><span>Concept de refonte non officiel. Les contenus proviennent du site public de l’agence, l’Afrique est une vue satellite NASA.</span><details><summary>Crédits photos</summary><ul>{crh}</ul></details>{lk('Site officiel : asecna.aero','https://www.asecna.aero/')}</div></footer>
<aside class="chip">Concept non officiel</aside>
<dialog aria-label="Recherche"><div class="sf"><label class="sr" for="q">Rechercher une rubrique</label><input id="q" type="search" placeholder="Que cherchez-vous ?" autocomplete="off"><button class="ic" id="qx" aria-label="Fermer la recherche">✕</button></div><div class="sr-l"></div></dialog>
{lib}<script>{open('src/app.js').read()}</script></body></html>'''
html=html.replace('<ul class="menu"><span class="drop" aria-hidden="true"></span>','<ul class="menu"><li class="drop" aria-hidden="true" role="presentation"></li>')
for f,inutile in(('ky',CUT['tour']),('rw',CUT['avion']),('kp',CUT['avion'])):  # filtres de détourage : seulement si une photo n'a pas pu être détourée au build
    if inutile: html,c=re.subn(rf'<filter id="{f}".*?</filter>','',html,count=1,flags=re.S); assert c==1
n=0
for sid in('agence','metiers','expertises','equipe','ecoles','actus','ressources'):
    html,c=re.subn(rf'(<section[^>]*id="{sid}"[^>]*>)',lambda m:m.group(1)+deco(n),html,count=1); assert c==1; n+=1
html=html.replace('<aside class="chip">','<p class="warn" role="status">Les vraies photos sont bloquées dans cet aperçu. Téléchargez le fichier et ouvrez-le dans Chrome, avec internet.</p><aside class="chip">')
def web(h):
    """Version à héberger, dist/web : médias en fichiers (plusieurs tailles pour les photos), scripts en fichiers différés."""
    d='dist/web'; shutil.rmtree(d,ignore_errors=True); h,files=md.web(h,d)
    def js(m):
        c=m.group(1)
        if len(c)<2000: return m.group(0)  # petit script de tête : reste dans la page
        n=f'media/{hashlib.sha1(c.encode()).hexdigest()[:12]}.js'; open(f'{d}/{n}','w',encoding='utf-8').write(c); files[n]=len(c.encode())
        return f'<script src="{n}" defer></script>'
    h=re.sub(r'<script>(.*?)</script>',js,h,flags=re.S)
    fonts=list(dict.fromkeys(re.findall(r'url\((media/[0-9a-f]+\.woff2)\)',h)))
    h=h.replace('<style>',''.join(f'<link rel="preload" href="{f}" as="font" type="font/woff2" crossorigin>' for f in fonts)+'<style>',1)
    h=h.replace('id="tphoto"','id="tphoto" fetchpriority="high"',1)
    open(f'{d}/index.html','w',encoding='utf-8').write(h); return h,files
def unique(h):
    """Fichier unique : une image répétée n'y est intégrée qu'une fois, ses copies la reprennent au chargement."""
    g={}
    for m in re.finditer(r'<(?:img|image)\b[^>]*?\b(?:src|href)="(data:[^"]+)"[^>]*>',h): g.setdefault(m.group(1),[]).append(m)
    rep={}
    for n,ms in enumerate(ms for ms in g.values() if len(ms)>1):
        keep=next((m for m in ms if re.search(r'\balt="[^"]+"',m.group(0))),ms[0])  # l'image porteuse de sens garde la donnée
        for m in ms: rep[m.start()]=(m.end(),re.sub(r'\b((?:src|href)="data:[^"]+")',rf'\1 data-orig="{n}"',m.group(0),count=1) if m is keep else re.sub(r'\b(?:src|href)="data:[^"]+"',f'data-same="{n}"',m.group(0),count=1))
    out,i=[],0
    for s in sorted(rep): e,t=rep[s]; out+=[h[i:s],t]; i=e
    h=''.join(out)+h[i:]
    js="document.querySelectorAll('[data-same]').forEach(e=>{const o=document.querySelector('[data-orig=\"'+e.dataset.same+'\"]'),a=x=>x.tagName=='IMG'?'src':'href';e.setAttribute(a(e),o.getAttribute(a(o)))})"
    return h.replace('</dialog>',f'</dialog><script>{js}</script>',1) if rep else h
if __name__=='__main__':
    md.TEXT[0]=html  # les polices ne gardent que les caractères de la page
    wh,files=web(html)
    one=unique(md.single(html,drop=SECOURS if LOCAL else ()))
    os.makedirs('dist',exist_ok=True); open('dist/index.html','w',encoding='utf-8').write(one)
    ko=lambda n:f'{n/1024:.0f} Ko'
    print(f'dist/index.html : {ko(len(one.encode()))}, photos locales : {sum(v.startswith("§") for v in P.values())}/{len(P)}, tour et avion détourés au build : {"oui" if all(CUT.values()) else "non"}, logo : {"oui" if LOGO.startswith("§") else "non"}, portraits : {sum(bool(local("portraits",i)) for i in ("PZ","JM","SK","AT","MT","MY","LA"))}/7')
    print(f'dist/web/ : index.html {ko(len(wh.encode()))}, {len(files)+1} fichiers, {ko(sum(files.values())+len(wh.encode()))} en tout (chaque visiteur ne charge que les tailles utiles)')
    manque=[n for n,ok in(('Pillow et numpy : photos WebP et détourage',md.Image),('fontTools et brotli : polices allégées',md.fsub)) if not ok]
    if manque: print('Fichiers plus lourds, il manque',', '.join(manque),': pip install -r requirements.txt, ou utiliser Docker')
