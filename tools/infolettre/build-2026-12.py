# Génère l'infolettre HTML de décembre 2026 (compatible e-mail : tableaux, styles en ligne, 600 px)
# Contenu : PDF d'Eric Saie « EN-COURS_WORKIN_Infolettre-Clients_Decembre-2026 », mis en page comme novembre.
import html, pathlib
NAVY='#29245c'; ROSE='#ea346f'; LILAS='#f1effa'; TXT='#1f1d3a'; GRIS='#6b6890'
IMG='https://workin-group.com/assets/infolettre'
FONT="font-family:'Poppins',Arial,Helvetica,sans-serif;"

def p(t,extra=''):
    return f'<p style="text-align:left;margin:0 0 14px;{FONT}font-size:15px;line-height:1.6;color:{TXT};{extra}">{t}</p>'
def callout(t):
    return f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:4px 0 14px;"><tr><td style="text-align:left;border-left:4px solid {ROSE};background:{LILAS};padding:14px 16px;{FONT}font-size:15px;line-height:1.6;color:{NAVY};font-weight:600;border-radius:0 8px 8px 0;">{t}</td></tr></table>'
def source(t):
    return f'<p style="text-align:left;margin:0;{FONT}font-size:11.5px;line-height:1.5;color:{GRIS};">Source{"s" if ";" in t else ""} : {t}</p>'
def section(n,kicker,title,body):
    return f'''<tr><td class="px" style="text-align:left;padding:30px 26px 0;">
<p style="text-align:left;margin:0 0 8px;{FONT}font-size:11px;letter-spacing:1.5px;text-transform:uppercase;font-weight:700;color:{ROSE};">{kicker}</p>
<table role="presentation" cellpadding="0" cellspacing="0" style="margin:0 0 14px;"><tr>
<td valign="top" width="30" style="width:30px;padding-top:1px;"><img src="{IMG}/num-{n}.png" width="30" height="30" alt="{n}" style="display:block;width:30px;height:30px;border:0;"></td>
<td valign="top" style="padding-left:12px;{FONT}font-size:20px;line-height:1.3;font-weight:700;color:{NAVY};">{title}</td></tr></table>
{body}</td></tr>'''
def button(label,href):
    return f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:6px 0 0;"><tr><td align="center" style="text-align:center;"><table role="presentation" cellpadding="0" cellspacing="0" align="center" style="margin:0 auto;"><tr><td align="center" style="text-align:center;background:{ROSE};border-radius:30px;"><a href="{href}" style="display:inline-block;padding:14px 28px;{FONT}font-size:15px;font-weight:700;color:#ffffff;text-decoration:none;text-align:center;">{label}</a></td></tr></table></td></tr></table>'
def chips(items,bg,fg_label,size=20,mw=178):
    return '<div style="font-size:0;line-height:0;margin:0 -5px 10px;">'+''.join(f'<div class="chip" style="display:inline-block;vertical-align:top;width:100%;max-width:{mw}px;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td style="padding:5px;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td style="text-align:left;background:{bg};border-radius:10px;padding:16px 14px;"><p style="text-align:left;margin:0 0 4px;{FONT}font-size:{size}px;font-weight:700;color:{ROSE};line-height:1.15;white-space:nowrap;">{a}</p><p style="text-align:left;margin:0;{FONT}font-size:12.5px;line-height:1.45;color:{fg_label};">{b}</p></td></tr></table></td></tr></table></div>' for a,b in items)+'</div>'
def secteur(t,body):
    return f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:0 0 14px;"><tr><td style="text-align:left;border:1px solid #e3e0f2;border-radius:10px;padding:18px 20px;"><p style="text-align:left;margin:0 0 6px;{FONT}font-size:16px;font-weight:700;color:{NAVY};">{t}</p><p style="text-align:left;margin:0;{FONT}font-size:14.5px;line-height:1.6;color:{TXT};">{body}</p></td></tr></table>'

jp_chips=chips([('2 000 places','disponibles, sur un quota de 2 000'),('« Positif »','Tout est au vert pour l’année 2027'),('18 janvier 2027','semaine de la première ronde de sélection')],'#38326f','#e3e1f3',17,165)
tarifs=chips([('+3,15 %','hausse générale des tarifs du ministère'),('141 $ → 192 $','exemple cité : évaluation comparative des études'),('01-01-2027','entrée en vigueur des nouveaux tarifs')],LILAS,NAVY,19)

conseils=[
 ('Un besoin de recrutement pour 2027 ?','C’est le bon moment pour nous en parler, pendant que le bassin Jeunes professionnels vient de rouvrir.'),
 ('Une démarche à déposer au ministère ?','Faites-le avant le 31 décembre pour profiter des tarifs 2026.'),
 ('Un poste à bas salaire à Montréal ou Laval ?','Vérifiez avec nous avant de lancer un recrutement : le dossier attendra la levée de la pause.'),
 ('Un permis fermé qui arrive à échéance autour du 31 décembre ?','Écrivez-nous dès maintenant plutôt que d’attendre janvier.'),
 ('Une EIMT à venir et 25 employés ou plus ?','Vérifiez votre dossier de francisation avec nous avant de déposer.')]
ref=''.join(f'<tr><td valign="top" width="42" style="width:42px;padding:0 0 14px;"><img src="{IMG}/etape-{i}.png" width="28" height="28" alt="{i}" style="display:block;width:28px;height:28px;border:0;"></td><td style="text-align:left;padding:3px 0 14px;{FONT}font-size:15px;line-height:1.6;color:{TXT};"><strong style="color:{NAVY};">{a}</strong> {b}</td></tr>' for i,(a,b) in enumerate(conseils,1))

body=f'''<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="x-apple-disable-message-reformatting"><meta name="format-detection" content="telephone=no,date=no,address=no,email=no">
<title>L’actu Workin et immigration · Décembre 2026</title>
<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@400;600;700&display=swap" rel="stylesheet">
<style>
body{{margin:0;padding:0;background:#eeecf6;}} a{{color:{NAVY};}}
a[x-apple-data-detectors]{{color:inherit!important;text-decoration:none!important;font-size:inherit!important;font-family:inherit!important;font-weight:inherit!important;line-height:inherit!important;}}
@media (max-width:620px){{ .chip{{display:block!important;max-width:100%!important;}} .wrap{{width:100%!important;}} .px{{padding-left:20px!important;padding-right:20px!important;}} .stack{{display:block!important;width:100%!important;}} .hide-m{{display:none!important;}} .card-m{{max-width:100%!important;}} .logo-m{{max-width:100%!important;text-align:center!important;}} .logo-t{{float:none!important;margin:0 auto!important;}} .logo-c{{text-align:center!important;}} .logo-i{{margin:0 auto!important;}} .center-m{{text-align:left!important;padding-top:14px!important;padding-left:0!important;border-left:0!important;}} }}
</style></head>
<body style="margin:0;padding:0;background:#eeecf6;">
<!--email_off-->
<div style="display:none;max-height:0;overflow:hidden;opacity:0;">Le bassin France Jeunes professionnels 2027 est ouvert. Ce qui change au 31 décembre et au 1er janvier, et nos vœux pour 2027.</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#eeecf6;"><tr><td align="center" style="padding:16px 8px;">
<table role="presentation" class="wrap" width="100%" align="center" cellpadding="0" cellspacing="0" style="text-align:left;width:100%;max-width:600px;margin:0 auto;background:#ffffff;border-radius:14px;overflow:hidden;">

<!-- EN-TÊTE -->
<tr><td class="px" style="text-align:left;background:{NAVY};padding:24px 26px 18px;">
<div style="font-size:0;line-height:0;text-align:center;">
<div class="logo-m" style="display:inline-block;vertical-align:middle;width:100%;max-width:256px;padding:0 0 18px;text-align:center;">
<table class="logo-t" role="presentation" cellpadding="0" cellspacing="0" align="center" style="margin:0 auto;"><tr><td class="logo-c" align="center" style="text-align:center;padding:0;"><img class="logo-i" src="{IMG}/logo-workin-blanc-v2.png" width="150" alt="Workin Group" style="display:block;width:150px;height:auto;border:0;margin:0 auto;"></td></tr></table>
</div><div class="card-m" style="display:inline-block;vertical-align:middle;width:100%;max-width:280px;padding:0 0 4px;text-align:left;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="width:100%;"><tr><td style="text-align:left;background:#38326f;border:1px solid #4d4789;border-radius:14px;padding:14px 14px;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="width:100%;margin:0 0 12px;"><tr>
<td valign="middle" width="58" style="width:58px;padding-right:10px;"><img src="{IMG}/loic-rond.png" width="58" height="58" alt="Loïc Spyckerelle" style="display:block;width:58px;height:58px;border:0;"></td>
<td valign="middle" style="text-align:left;"><p style="text-align:left;margin:0;{FONT}font-size:14px;font-weight:700;line-height:1.3;color:#ffffff;">Loïc Spyckerelle</p><p style="text-align:left;margin:2px 0 0;{FONT}font-size:11.5px;line-height:1.4;color:#d9d6f0;">Fondateur de Workin Group</p></td>
</tr></table><table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="width:100%;margin:0 0 0;"><tr>
<td valign="middle" width="58" style="width:58px;padding-right:10px;"><img src="{IMG}/eric-saie-rond.png" width="58" height="58" alt="Eric Saie" style="display:block;width:58px;height:58px;border:0;"></td>
<td valign="middle" style="text-align:left;"><p style="text-align:left;margin:0;{FONT}font-size:14px;font-weight:700;line-height:1.3;color:#ffffff;">Eric Saie</p><p style="text-align:left;margin:2px 0 0;{FONT}font-size:11.5px;line-height:1.4;color:#d9d6f0;">Consultant réglementé en immigration canadienne</p></td>
</tr></table>
</td></tr></table>
</div></div>
<div style="height:20px;line-height:20px;font-size:0;border-top:1px solid #443e7e;margin-top:14px;">&nbsp;</div>
<p style="text-align:left;margin:0 0 6px;{FONT}font-size:18px;line-height:1.3;font-weight:700;color:#ffffff;">L’actu Workin et immigration · Décembre 2026</p>

<div style="height:16px;line-height:16px;font-size:0;">&nbsp;</div>
<div style="font-size:0;line-height:0;text-align:left;"><div style="display:inline-block;vertical-align:top;margin:0 8px 8px 0;"><table role="presentation" width="116" cellpadding="0" cellspacing="0" style="width:116px;"><tr><td align="center" style="text-align:center;background:{ROSE};border-radius:20px;padding:7px 0;{FONT}font-size:10.5px;letter-spacing:1px;font-weight:700;line-height:1.3;color:#ffffff;white-space:nowrap;">DÉCEMBRE 2026</td></tr></table></div><div style="display:inline-block;vertical-align:top;margin:0 8px 8px 0;"><table role="presentation" width="172" cellpadding="0" cellspacing="0" style="width:172px;"><tr><td align="center" style="text-align:center;border:1px solid #ffffff;border-radius:20px;padding:6px 0;{FONT}font-size:10.5px;letter-spacing:.3px;font-weight:600;line-height:1.3;color:#ffffff;white-space:nowrap;">CRIC R533143 · CIIQ 11929</td></tr></table></div></div>

</td></tr>
<tr><td style="text-align:left;height:6px;background:{ROSE};font-size:0;line-height:0;">&nbsp;</td></tr>

<!-- INTRO -->
<tr><td class="px" style="text-align:left;padding:30px 26px 0;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:0;"><tr><td style="text-align:left;background:{LILAS};border-radius:10px;padding:18px 22px;">
<p style="text-align:left;margin:0 0 8px;{FONT}font-size:13px;font-weight:700;color:{NAVY};text-transform:uppercase;letter-spacing:1px;">Au sommaire</p>
<p style="text-align:left;margin:0;{FONT}font-size:14.5px;line-height:1.8;color:{TXT};">1. Jeunes professionnels : le bassin France 2027 est ouvert<br>2. Une hausse des tarifs du ministère de l’Immigration au 1<sup>er</sup> janvier<br>3. EIMT à bas salaire : Montréal et Laval restent en pause jusqu’au 31 décembre<br>4. Permis fermés au Québec : une mesure qui protège vos employés expire le 31 décembre<br>5. Programme de l’expérience québécoise : pas de nouvelle période de dépôt<br>6. Francisation : un rappel pour vos EIMT si vous avez 25 employés ou plus<br>7. Ce que ça change pour vous d’ici la fin de l’année</p>
</td></tr></table></td></tr>

<!-- 1. À LA UNE / NOTRE SPÉCIALITÉ -->
<tr><td class="px" style="text-align:left;padding:32px 26px 0;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td style="text-align:left;background:{NAVY};border-radius:14px;padding:26px 26px 24px;">
<p style="text-align:left;margin:0 0 8px;{FONT}font-size:11px;letter-spacing:1.5px;text-transform:uppercase;font-weight:700;color:{ROSE};">À la une · Notre spécialité</p>
<table role="presentation" cellpadding="0" cellspacing="0" style="margin:0 0 14px;"><tr>
<td valign="top" width="30" style="width:30px;padding-top:1px;"><img src="{IMG}/num-1.png" width="30" height="30" alt="1" style="display:block;width:30px;height:30px;border:0;"></td>
<td valign="top" style="padding-left:12px;{FONT}font-size:20px;line-height:1.3;font-weight:700;color:#ffffff;">Jeunes professionnels : le bassin France 2027 est ouvert</td></tr></table>
<p style="text-align:left;margin:0 0 12px;{FONT}font-size:14.5px;line-height:1.6;color:#e3e1f3;"><strong style="color:#ffffff;">Bonne nouvelle :</strong> après deux mois de fermeture, le bassin France pour la catégorie Jeunes professionnels a rouvert le 14 décembre 2026, pour la saison 2027.</p>
{jp_chips}
<p style="text-align:left;margin:0 0 12px;{FONT}font-size:14.5px;line-height:1.6;color:#e3e1f3;">Chaque dossier en attente chez Workin a été ajouté au bassin dès la semaine dernière.</p>
<p style="text-align:left;margin:0 0 12px;{FONT}font-size:14.5px;line-height:1.6;color:#e3e1f3;"><strong style="color:#ffffff;">Workin vous accompagne à chaque étape :</strong> inscription, offre au Portail des employeurs, montage complet du dossier.</p>
<div style="height:6px;line-height:6px;font-size:0;">&nbsp;</div>
{button('Une embauche à prévoir pour 2027 ? Prenez rendez-vous','https://calendly.com/d/dz7s-42t-6vt/appel-strategique-rh-immigration-workin')}
<p style="text-align:left;margin:16px 0 0;{FONT}font-size:11px;line-height:1.5;color:#b9b5dc;">Source : Immigration, Réfugiés et Citoyenneté Canada, « Expérience internationale Canada : sélections », France — Jeunes professionnels, page modifiée le 14-12-2026, lue le 14-12-2026.</p>
</td></tr></table></td></tr>

{section(2,'À connaître','Une hausse des tarifs du ministère de l’Immigration au 1<sup>er</sup> janvier',
 p('Le ministère de l’Immigration et de l’Intégration du Québec augmente ses tarifs de 3,15 % à compter du 1<sup>er</sup> janvier 2027, pour suivre la hausse du coût de la vie. Un exemple donné par le ministère : les frais d’évaluation comparative des études effectuées hors du Québec passent de 141 $ à 192 $.')+
 tarifs+
 callout('Un dossier à déposer en immigration ? C’est le moment d’y penser : les tarifs 2027 s’appliquent dès le 1<sup>er</sup> janvier.')+
 source('Québec, communiqué « Majoration des droits exigibles pour les services du ministère de l’Immigration et de l’Intégration (MII) », publié le 21-12-2026, lu le 23-12-2026.'))}

{section(3,'À surveiller','EIMT à bas salaire : Montréal et Laval restent en pause jusqu’au 31 décembre',
 p('Depuis quelques semaines, le gouvernement fédéral ne reçoit plus de nouvelles demandes d’EIMT à bas salaire pour des postes situés à Montréal ou à Laval. Cette pause est annoncée jusqu’au 31 décembre 2026, et rien n’indique pour l’instant qu’elle sera prolongée au-delà.')+
 callout('Un poste à bas salaire à pourvoir sur l’île de Montréal ou à Laval ? Le dossier ne peut pas être déposé tant que cette pause tient. Nous suivons la situation de près et vous préviendrons dès qu’elle bouge.')+
 source('Emploi et Développement social Canada, page « Embaucher des travailleurs étrangers temporaires au Québec », modifiée le 30-11-2026, relue le 21-12-2026.'))}

{section(4,'À surveiller','Permis fermés au Québec : une mesure qui protège vos employés expire le 31 décembre',
 p('Une mesure fédérale permet, sous certaines conditions, à des travailleurs à permis fermé déjà invités à une sélection permanente au Québec de continuer à travailler pendant que leur dossier avance. Cette mesure expire le 31 décembre 2026.')+
 p('Québec a demandé à Ottawa de la prolonger et de l’élargir à d’autres candidats, mais rien n’est confirmé à ce jour.')+
 p('<strong>Concrètement, certains de vos employés pourraient se retrouver en interdiction de travailler.</strong>')+
 callout('L’un de vos employés est dans cette situation ? Dites-le-nous avant le 31 décembre : nous regardons son dossier pendant qu’il en est encore temps.')+
 source('Immigration, Réfugiés et Citoyenneté Canada, politique publique temporaire « work-permits-qc-pr-2026-2 », datée du 05-06-2026 ; ministère de l’Immigration et de l’Intégration du Québec, communiqué du 15-12-2026 ; lus le 21-12-2026.'))}

{section(5,'À connaître','Programme de l’expérience québécoise : pas de nouvelle période de dépôt',
 p('Québec l’a annoncé : il n’y aura pas de deuxième période de réception de demandes pour le Programme de l’expérience québécoise (PEQ). Les dossiers déjà reçus seront traités sur plusieurs années, en priorité pour ceux qui répondent aux besoins des régions. Le prochain Plan d’immigration du Québec doit être déposé à l’Assemblée nationale début février.')+
 callout('Un employé qui visait le PEQ ? Son dossier déjà déposé suit son cours, mais aucune nouvelle demande n’est reçue pour l’instant.')+
 source('Québec, communiqué « Informations sur le Programme de l’expérience québécoise et le dépôt du Plan d’immigration 2027 », publié le 11-12-2026, lu le 11-12-2026.'))}

{section(6,'À connaître','Francisation : un rappel pour vos EIMT si vous avez 25 employés ou plus',
 p('Depuis le 17 décembre 2025, toute demande d’EIMT d’une entreprise de 25 employés ou plus doit respecter les étapes de francisation prévues par la Charte de la langue française, sans quoi elle est refusée. La même règle s’applique à une validation d’offre au PSTQ. L’employeur s’engage aussi, dans sa demande, à informer ses travailleurs étrangers temporaires des services de francisation offerts.')+
 callout('Votre entreprise compte 25 employés ou plus ? Vérifiez avec nous que votre dossier de francisation est à jour avant de déposer une EIMT.')+
 source('Québec, « Modifications réglementaires au Règlement sur l’immigration au Québec », mise à jour le 19-11-2025, en vigueur depuis le 17-12-2025, lu le 14-12-2026.'))}

<tr><td class="px" style="text-align:left;padding:30px 26px 0;">
<p style="text-align:left;margin:0 0 8px;{FONT}font-size:11px;letter-spacing:1.5px;text-transform:uppercase;font-weight:700;color:{ROSE};">Conseils pratiques</p>
<table role="presentation" cellpadding="0" cellspacing="0" style="margin:0 0 14px;"><tr>
<td valign="top" width="30" style="width:30px;padding-top:1px;"><img src="{IMG}/num-7.png" width="30" height="30" alt="7" style="display:block;width:30px;height:30px;border:0;"></td>
<td valign="top" style="padding-left:12px;{FONT}font-size:20px;line-height:1.3;font-weight:700;color:{NAVY};">Ce que ça change pour vous d’ici la fin de l’année</td></tr></table>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{ref}</table>
</td></tr>

<!-- VŒUX 2027 -->
<tr><td class="px" style="text-align:left;padding:30px 26px 0;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="width:100%;border-collapse:collapse;"><tr><td style="padding:0 !important;margin:0;font-size:0;line-height:0;background:#000000;border-radius:14px 14px 0 0;overflow:hidden;">
<img src="{IMG}/voeux-2027-feux.jpg" width="548" alt="Feux d’artifice pour la nouvelle année" style="display:block;width:100%;min-width:100%;height:auto;border:0;margin:0;padding:0;border-radius:14px 14px 0 0;">
</td></tr></table>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="width:100%;border-collapse:collapse;background:#29245c;border-radius:0 0 14px 14px;"><tr><td style="text-align:center;padding:26px 26px 28px;">
<p style="text-align:center;margin:0 0 6px;{FONT}font-size:11px;letter-spacing:2px;text-transform:uppercase;font-weight:700;color:{ROSE};">Meilleurs vœux</p>
<p style="text-align:center;margin:0 0 10px;{FONT}font-size:54px;line-height:1;font-weight:700;letter-spacing:-1px;color:#ffffff;">202<span style="color:{ROSE};">7</span></p>
<p style="text-align:center;margin:0 0 12px;{FONT}font-size:19px;line-height:1.35;font-weight:700;color:#ffffff;">Toute l’équipe Workin vous souhaite une belle et heureuse année 2027.</p>
<p style="text-align:center;margin:0;{FONT}font-size:14.5px;line-height:1.6;color:#e3e1f3;">Qu’elle soit portée par des recrutements qui permettront à votre entreprise d’atteindre de nouveaux sommets.</p>
</td></tr></table>
</td></tr>

<!-- ON RECRUTE -->
<tr><td class="px" style="text-align:left;padding:24px 26px 0;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td style="text-align:left;background:{LILAS};border-radius:14px;padding:24px 26px;">
<p style="text-align:left;margin:0 0 6px;{FONT}font-size:11px;letter-spacing:1.5px;text-transform:uppercase;font-weight:700;color:{ROSE};">Chez Workin</p>
<p style="text-align:left;margin:0 0 10px;{FONT}font-size:20px;line-height:1.3;font-weight:700;color:{NAVY};">L’équipe Workin s’agrandit</p>
<p style="text-align:left;margin:0 0 16px;{FONT}font-size:14.5px;line-height:1.6;color:{TXT};">Nous recrutons des passionnés et des experts en immigration pour nous rejoindre en 2027. Vous connaissez la bonne personne ? Parlez-lui de nous.</p>
{button('Contactez Loïc par mail','mailto:loic%40workin-group.com?subject=Rejoindre%20l%27%C3%A9quipe%20Workin')}
</td></tr></table>
</td></tr>

<!-- SIGNATURE -->
<tr><td class="px" style="text-align:left;padding:24px 26px 30px;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="border-top:1px solid #e3e0f2;"><tr><td style="text-align:left;padding-top:22px;">
{p('Une question sur l’un de vos dossiers ou sur un recrutement à venir ? Nous restons à votre disposition par courriel.','margin-bottom:20px;')}
<table role="presentation" cellpadding="0" cellspacing="0" style="margin:0 0 18px;"><tr>
<td valign="top" style="padding-right:14px;"><img src="{IMG}/eric-saie-rond-petit.png" width="56" height="56" alt="Eric Saie" style="display:block;width:56px;height:56px;border:0;"></td>
<td valign="top">
<p style="text-align:left;margin:0;{FONT}font-size:15px;font-weight:700;color:{NAVY};">Eric Saie</p>
<p style="text-align:left;margin:0;{FONT}font-size:13px;line-height:1.5;color:{TXT};">Responsable du Pôle Immigration — CRIC #R533143 · CIIQ #11929<br>
<a href="tel:+15149450070" style="color:{TXT};text-decoration:none;">+1 514 945-0070</a> · <a href="mailto:eric%40workin-group.com" style="color:{NAVY};">eric&#64;workin-group.com</a></p>
</td></tr></table>
<table role="presentation" cellpadding="0" cellspacing="0" style="margin:0 0 18px;"><tr>
<td valign="top" style="padding-right:14px;"><img src="{IMG}/loic-rond-petit.png" width="56" height="56" alt="Loïc Spyckerelle" style="display:block;width:56px;height:56px;border:0;"></td>
<td valign="top">
<p style="text-align:left;margin:0;{FONT}font-size:15px;font-weight:700;color:{NAVY};">Loïc Spyckerelle</p>
<p style="text-align:left;margin:0;{FONT}font-size:13px;line-height:1.5;color:{TXT};">Fondateur de Workin Group<br>
<a href="mailto:loic%40workin-group.com" style="color:{NAVY};">loic&#64;workin-group.com</a></p>
</td></tr></table>
<p style="text-align:left;margin:0;{FONT}font-size:13px;line-height:1.5;color:{TXT};">Montréal, Canada et Lille, France · <a href="https://workin-group.com/" style="color:{ROSE};font-weight:600;">workin-group.com</a></p>
<p style="text-align:center;margin:26px 0 0;{FONT}font-size:18px;font-style:italic;font-weight:600;color:{ROSE};">Notre engagement, Votre succès</p>

</td></tr></table></td></tr>

<!-- MENTION -->
<tr><td class="px" style="text-align:left;background:{LILAS};padding:18px 26px;">
<p style="text-align:left;margin:0;{FONT}font-size:11.5px;line-height:1.55;color:{GRIS};">Cette infolettre fournit une information générale à jour au 23 décembre 2026. Elle ne constitue pas un avis sur votre situation particulière : chaque dossier s’examine au cas par cas.</p>
</td></tr>
</table>
</td></tr></table>
<!--/email_off-->
</body></html>'''
out=pathlib.Path(__file__).parent/'infolettre-2026-12.html'
out.write_text(body,encoding='utf-8'); print(out, len(body))
