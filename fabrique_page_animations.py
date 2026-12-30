"""Fabrique Physique/Animations-cours.md, la page des animations des notes de cours.

Pour ajouter une vidéo : copier le fichier mp4 dans Physique/animations/, ajouter
sa ligne dans animations_cours.csv, puis lancer ce script. Une image du même nom
(jpg), facultative, sert d'aperçu avant la lecture. Pour prendre la dernière image :
    ffmpeg -sseof -1 -i X.mp4 -frames:v 1 -vf scale=960:-2 X.jpg

Les notes de cours en pdf pointent vers Animations-cours.html#nom_du_fichier : ne
pas renommer une vidéo ni la page une fois le pdf distribué.
"""
import csv
import os

from fabrique_sous_pages import lecture_chap

DOSSIER = 'Physique/animations'


def video(nom, titre):
    apercu = ''
    if os.path.exists('{}/{}.jpg'.format(DOSSIER, nom)):
        apercu = ' poster="animations/{}.jpg"'.format(nom)
    # cadre 16/9 imposé : la page ne bouge pas pendant le chargement, le lien tombe juste
    return """<div id="{0}" style="text-align:center">
<p><strong>{1}</strong></p>
<video controls preload="metadata" playsinline style="width:100%; max-width:800px; aspect-ratio:16/9; background:white; border:1px solid #ccc"{2} src="animations/{0}.mp4"></video>
<p><a href="animations/{0}.mp4">Ouvrir la vidéo seule</a></p>
</div>

""".format(nom, titre, apercu)


if __name__ == '__main__':
    chapitres = lecture_chap('chapitres_physique.csv')
    with open('animations_cours.csv', newline='') as f:
        animations = list(csv.DictReader(f, delimiter=';'))

    for a in animations:
        if not os.path.exists('{}/{}.mp4'.format(DOSSIER, a['Fichier'])):
            raise SystemExit('Vidéo absente : {}/{}.mp4'.format(DOSSIER, a['Fichier']))

    s = '# Animations des notes de cours\n\n'
    s += 'Ces vidéos accompagnent les figures des [notes de cours](pdf.html) en pdf.\n\n'
    for chap in sorted({a['Chapitre'] for a in animations}, key=lambda c: chapitres[c]['Ordre']):
        s += '## {}, {}\n\n'.format(chap, chapitres[chap]['Titre'])
        for a in animations:
            if a['Chapitre'] == chap:
                s += video(a['Fichier'], a['Titre'])

    with open('Physique/Animations-cours.md', 'w') as f:
        f.write(s)
