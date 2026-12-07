# Mail d'invitation Communauté Workin (décembre 2026) — HTML e-mail : tableaux, styles en ligne, 600 px
import pathlib
BX = '#6e1a2a'; OR = '#f2b544'; FONCE = '#4a1019'; CREME = '#f7efe4'; TXT = '#2b1a1e'; GRIS = '#7a6468'
IMG = 'https://workin-group.com/assets/infolettre/communaute'
FONT = "font-family:'Poppins',Arial,Helvetica,sans-serif;"
FORM = 'https://forms.gle/RDFhcyieiheQ24X78'

def p(t, extra=''):
    return f'<p style="text-align:left;margin:0 0 16px;{FONT}font-size:15.5px;line-height:1.65;color:{TXT};{extra}">{t}</p>'

def date_card(jour, heure, pour):
    return f'''<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:0 0 12px;"><tr>
<td style="text-align:left;background:{CREME};border-left:5px solid {OR};border-radius:0 12px 12px 0;padding:16px 18px;">
<p style="text-align:left;margin:0 0 2px;{FONT}font-size:17px;font-weight:700;color:{BX};line-height:1.3;">📅 {jour}</p>
<p style="text-align:left;margin:0 0 6px;{FONT}font-size:14.5px;font-weight:600;color:{FONCE};line-height:1.4;">{heure}</p>
<p style="text-align:left;margin:0;{FONT}font-size:14px;line-height:1.55;color:{TXT};">{pour}</p></td></tr></table>'''

def button(label, href):
    return f'''<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:8px 0 6px;"><tr><td align="center">
<table role="presentation" cellpadding="0" cellspacing="0" align="center"><tr><td align="center" style="background:{OR};border-radius:30px;">
<a href="{href}" style="display:inline-block;padding:15px 34px;{FONT}font-size:16px;font-weight:700;color:{FONCE};text-decoration:none;">{label}</a></td></tr></table></td></tr></table>'''

html = f'''<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="x-apple-disable-message-reformatting">
<title>La communauté Workin est lancée : rejoins-nous !</title>
<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@400;600;700&display=swap" rel="stylesheet">
<style>body{{margin:0;padding:0;background:#f3ebe6;}} @media (max-width:620px){{ .px{{padding-left:20px!important;padding-right:20px!important;}} }}</style></head>
<body style="margin:0;padding:0;background:#f3ebe6;">
<div style="display:none;max-height:0;overflow:hidden;opacity:0;">Un espace Discord pour les candidats Workin, et deux webinaires de lancement : le 16 décembre et le 20 janvier.</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#f3ebe6;"><tr><td align="center" style="padding:16px 8px;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="width:100%;max-width:600px;margin:0 auto;background:#ffffff;border-radius:14px;overflow:hidden;">

<tr><td style="padding:0;"><a href="{FORM}"><img src="{IMG}/entete-decembre-2026.jpg" width="600" alt="Communauté Workin · Vous êtes au Québec ? Ne passez pas les fêtes seul. Webinaire de lancement le mercredi 16 décembre à 19 h (heure du Québec)" style="display:block;width:100%;max-width:600px;height:auto;border:0;"></a></td></tr>

<tr><td class="px" style="text-align:left;padding:32px 34px 8px;">
{p('Bonjour à toi,')}
{p('On a une belle nouvelle à t’annoncer : <strong style="color:' + BX + ';">la communauté Workin est née</strong> 🙂')}
{p('C’est un espace en ligne, sur Discord, qui réunit les candidats Workin installés au Canada et celles et ceux qui préparent leur départ. Pour se retrouver, s’entraider, poser ses questions, partager ses bons plans et organiser des rencontres près de chez soi. Bref, pour vivre l’aventure à plusieurs plutôt que seul(e).')}
<p style="text-align:left;margin:8px 0 14px;{FONT}font-size:17px;line-height:1.45;font-weight:700;color:{BX};">👉 On t’explique tout lors de nos webinaires de lancement en ligne<br><span style="font-weight:600;font-size:14.5px;color:{GRIS};">45 min · sur Google Meet</span></p>
{date_card('Mercredi 16 décembre', '19 h (heure du Québec)', 'Réservé aux candidats installés au Canada. On parlera aussi de comment ne pas passer les fêtes seul(e) et rencontrer du monde près de chez toi.')}
{date_card('Mercredi 20 janvier', '18 h 30 (heure de France) · 12 h 30 (heure du Québec)', 'Un deuxième rendez-vous ouvert à tous et toutes.')}
</td></tr>

<tr><td class="px" style="text-align:left;padding:14px 34px 6px;">
{p('Pour t’inscrire, remplis ce court formulaire (2 minutes), <strong>au moins 24 heures avant le webinaire</strong> :')}
{button('Je m’inscris au webinaire', FORM)}
<p style="text-align:center;margin:10px 0 22px;{FONT}font-size:13px;line-height:1.5;color:{GRIS};">Tu recevras ensuite le lien du webinaire par courriel.<br>Même si tu ne peux pas être présent(e), inscris-toi : tu recevras le replay 😉</p>
</td></tr>

<tr><td class="px" style="text-align:left;padding:0 34px 30px;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="border-top:1px solid #eadcd6;"><tr>
<td width="120" valign="middle" style="width:120px;padding:22px 16px 0 0;"><img src="{IMG}/claire-bulle.png" width="110" alt="Claire" style="display:block;width:110px;height:auto;border:0;"></td>
<td valign="middle" style="text-align:left;padding:22px 0 0;">
<p style="text-align:left;margin:0 0 4px;{FONT}font-size:15.5px;line-height:1.5;color:{TXT};">Hâte de te retrouver avec tout le monde !</p>
<p style="text-align:left;margin:0;{FONT}font-size:15.5px;line-height:1.5;color:{TXT};">Au plaisir ☀️<br><strong style="color:{BX};">Claire</strong> · Communauté Workin</p></td></tr></table>
</td></tr>

<tr><td style="background:{BX};padding:22px 20px;text-align:center;">
<img src="{IMG}/logo-workin-bulle.png" width="120" alt="Workin Group" style="display:inline-block;width:120px;height:auto;border:0;">
<p style="margin:10px 0 0;{FONT}font-size:12px;line-height:1.5;color:{CREME};">Workin Group · Votre succès, notre engagement.</p></td></tr>

</table></td></tr></table></body></html>'''

out = pathlib.Path(__file__).with_name('communaute-2026-12.html')
out.write_text(html, encoding='utf-8')
print(out, len(html))
