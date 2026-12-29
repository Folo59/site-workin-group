import sys; sys.path.insert(0,'.')
from hook import *
O='/mnt/user-data/outputs/tests-hooks/'
from PIL import Image
_l=Image.open('/home/claude/site-workin-group/assets/infolettre/logo-workin-blanc-v2.png').convert('RGBA')
_l=_l.resize((300,int(_l.height*300/_l.width)))
_c=Image.new('RGBA',(W,H),(0,0,0,0)); _c.paste(_l,((W-300)//2,300),_l)
LOGO=np.array(_c); os.makedirs(O,exist_ok=True)
tests=[
 ('1-temoignage-romain-hook-phrase-choc.mp4', R+'16-01-romain-morceaux-viande.mp4', [(21.85,25.6),(3.0,29.21)],
   [dict(start=0,end=3.75,dim=0.72,blur=1,punch=1,layer=text_layer(['« Ça fait mal','à l’ego »'],118,('l’ego','»'),0.42)),
    dict(start=0.25,end=3.75,layer=text_layer(['Romain, boucher installé au Québec'],40,(),0.58))]),
 ('2-temoignage-romain-hook-question.mp4', R+'16-01-romain-morceaux-viande.mp4', [(3.0,29.21)],
   [dict(start=0,end=1.9,dim=0.72,blur=1,punch=1,layer=text_layer(['Boucher en France.','Au Québec, il a dû','réapprendre','son métier.'],92,('réapprendre','son','métier.'),0.45))]),
 ('3-conseil-fromage-hook-curiosite.mp4', R+'15-03-florian-taxes-nourriture.mp4', [(0,28.8)],
   [dict(start=0,end=1.9,dim=0.8,blur=1,punch=1,layer=text_layer(['Le produit','qui va te ruiner','au Québec'],104,('ruiner',),0.45))]),
 ('4-conseil-fromage-hook-erreur.mp4', R+'15-03-florian-taxes-nourriture.mp4', [(0,28.8)],
   [dict(start=0,end=2.0,dim=0.78,blur=1,punch=1,layer=text_layer(['L’erreur de budget','des Français','au Québec'],104,('erreur',),0.45))]),
 ('5-avis-florian-hook-phrase-choc.mp4', R+'15-08-florian-pas-un-piege-sms.mp4', [(13.1,15.5),(0,25.67)],
   [dict(start=0,end=2.4,dim=0.78,blur=1,punch=1,layer=text_layer(['« On n’est','pas là pour','vous piéger »'],110,('piéger','»'),0.45))]),
 ('6-avis-florian-hook-question.mp4', R+'15-08-florian-pas-un-piege-sms.mp4', [(0,25.67)],
   [dict(start=0,end=2.0,dim=0.78,blur=1,punch=1,layer=text_layer(['Une agence','pour partir','au Québec,','c’est un piège ?'],100,('piège',),0.45))]),
]
only=sys.argv[1:] 
for name,src,segs,ov in tests:
    if only and name[0] not in only: continue
    ov=ov+[dict(start=0,end=max(o['end'] for o in ov),layer=LOGO,fadeout=True)]
    cut(src,segs,'/tmp/_cat.mkv'); render('/tmp/_cat.mkv',O+name,ov,(0.0,)); print('ok',name)
