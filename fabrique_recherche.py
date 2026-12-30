"""
Fabrique recherche.json, la liste des vidéos utilisée par le champ de recherche
(voir assets/site.js), à partir de donnees_videos.csv, capnum.csv,
animations_cours.csv et de la page Physique/TP-express.md.

fabrique_sous_pages.py le lance déjà. À relancer à la main si on n'a modifié
que les CapNum, les TP-express ou les animations des notes de cours.
"""
import csv
import json
import re

from fabrique_sous_pages import ASSOC_TYPES, AUTRES_TYPES, HORS_CHAPITRE, identifiant, lecture_chap, lecture_donnees


def fabrique_recherche():
    chapitres = lecture_chap('chapitres_physique.csv')
    videos = {}

    def ajoute(cle, titre, lien, chapitre, type):
        """ Une vidéo rangée dans plusieurs chapitres ou types n'apparaît qu'une fois """
        v = videos.setdefault(cle, {'titre': titre, 'lien': lien, 'chapitres': [], 'types': []})
        if chapitre and chapitre not in v['chapitres']:
            v['chapitres'].append(chapitre)
        if type not in v['types']:
            v['types'].append(type)

    for v in lecture_donnees('donnees_videos.csv')[0]:
        ajoute(identifiant(v['Lien']), v['Titre'], v['Lien'], v['Chapitre'], v['Type'])

    with open('capnum.csv', newline='') as f:
        for ligne in csv.reader(f):
            if len(ligne) == 0 or ligne[0].strip() == '' or ligne[0].strip()[0] == '#': continue
            code, _, _, titre, lien, _ = [x.strip() for x in ligne]
            ajoute(identifiant(lien), '{}, {}'.format(code, titre), lien, None, 'CapNum')

    with open('Physique/TP-express.md') as f:
        for code, titre, lien in re.findall(r'^\* (TP\d+), \[(.+?)\]\((http\S+?)\)', f.read(), re.M):
            ajoute(identifiant(lien), '{}, {}'.format(code, titre), lien, None, 'TP-express')

    with open('animations_cours.csv', newline='') as f:
        for a in csv.DictReader(f, delimiter=';'):
            ajoute(a['Fichier'], a['Titre'], 'Physique/Animations-cours.html#' + a['Fichier'],
                   a['Chapitre'], 'Animations-cours')

    donnees = {'types': {**ASSOC_TYPES, **AUTRES_TYPES, **HORS_CHAPITRE},
               'chapitres': {c: {'titre': d['Titre'].strip(), 'bloc': d['Bloc']} for c, d in chapitres.items()},
               'videos': list(videos.values())}
    with open('recherche.json', 'w') as f:
        json.dump(donnees, f, ensure_ascii=False, indent=0)
    print('{} vidéos dans recherche.json'.format(len(videos)))


if __name__ == '__main__':
    fabrique_recherche()
