"""
Fabrication de la page concernant les CapNum (Capacités Numériques)

* on lit le fichier capnum.csv qui donne les informations sur les vidéos

* le numéro de la CapNum (le 08 de CapNum08) correspond au rang du dossier
dans le fichier progression_jj.txt, ce qui permet de trouver le notebook

* on copie le notebook (l'énoncé, pas le corrigé) et les données dans
Physique/CapNum/CapNum??/. Le notebook est préfixé par le code de la CapNum
mais les données gardent leur nom car les notebooks font un
"from donnees import *" (et donnees.py lit "donnees.txt").

* on écrit la page Physique/CapNum.md

À lancer depuis la racine du dépôt.
"""

import csv
import os
import re
import shutil

from fabrique_sous_pages import embedded_video

base = os.path.expanduser('~/CapNum_phys_CPGE_Kleber/')

# Lecture des infos pour les vidéos
CAPNUM = []
with open('capnum.csv', newline='') as f:
    for ligne in csv.reader(f):
        # On ignore les lignes vides ou qui commencent par un commentaire
        if len(ligne) == 0 or ligne[0].strip() == '' or ligne[0].strip()[0] == '#': continue
        # Sinon, on lit les six infos sur la ligne
        # (si le titre contient une virgule, il faut l'entourer de guillemets dans le csv)
        code, CN, episode, titre, lien, duree = [x.strip() for x in ligne]
        CAPNUM.append({'code': code, 'lien': lien, 'duree': int(duree),
                       'titre': '{}, épisode {}: {}'.format(CN, episode, titre)})

# Lecture des noms de dossiers, dans l'ordre de la progression
DOSSIERS = []
with open(base + 'progression_jj.txt') as f:
    for line in f:
        # On ignore les lignes vides ou qui commencent par un commentaire
        if len(line.strip()) == 0 or line.strip()[0] == '#': continue
        DOSSIERS.append(line.strip().rstrip('/'))

def trouve_dossier(code):
    """ 'CapNum08' -> nom du 8e dossier de la progression """
    numero = int(re.findall(r'\d+', code)[0])
    if not (1 <= numero <= len(DOSSIERS)):
        raise ValueError("{}: pas de ligne {} dans progression_jj.txt".format(code, numero))
    return DOSSIERS[numero-1]

def copie_fichiers(code):
    """ Copie notebook et données et renvoie la liste des couples
    (texte du lien, chemin relatif à Physique/) des fichiers copiés """
    dossier = trouve_dossier(code)
    # Les triplets (nom d'origine, nom de la copie, texte du lien)
    a_copier = [(dossier + '.ipynb', '{}_{}.ipynb'.format(code, dossier), 'notebook'),
                ('donnees.py', 'donnees.py', 'donnees.py'),
                ('donnees.txt', 'donnees.txt', 'donnees.txt')]
    os.makedirs('Physique/CapNum/' + code, exist_ok=True)
    liens = []
    for origine, copie, texte in a_copier:
        source = base + 'sources_jj/' + dossier + '/' + origine
        if os.path.exists(source):
            chemin = 'CapNum/{}/{}'.format(code, copie)
            shutil.copy(source, 'Physique/' + chemin)
            liens.append((texte, chemin))
        elif texte == 'notebook':
            print('ATTENTION, notebook introuvable pour {}: {}'.format(code, source))
    print('{} -> {}: {}'.format(code, dossier, ', '.join(texte for texte, _ in liens)))
    return liens

def telechargements(liens):
    """ Les liens en Markdown, l'attribut "download" force le téléchargement """
    return ', '.join('[{}]({}){{: download="{}"}}'.format(texte, chemin, os.path.basename(chemin))
                     for texte, chemin in liens)

for c in CAPNUM:
    c['fichiers'] = telechargements(copie_fichiers(c['code']))

with open('Physique/CapNum.md', 'w') as f:
    f.write('# CapNum (Capacités Numériques)\n\n')
    f.write('Pour travailler sur un notebook, téléchargez-le ainsi que ses fichiers de données et mettez le tout dans un même dossier (un dossier par CapNum) sans changer le nom des fichiers de données.\n\n')
    f.write('## Liens vers Youtube et téléchargements\n\n')
    for c in CAPNUM:
        f.write('* {}, [{}]({}) ({} min {:02d} s)\n'.format(c['code'], c['titre'], c['lien'], c['duree']//60, c['duree']%60))
        if c['fichiers']:
            f.write('    * À télécharger: {}\n'.format(c['fichiers']))
    f.write('\n\n## Vidéos incluses dans la page\n\n')
    for c in CAPNUM:
        f.write('* {}, {}\n{}\n\n'.format(c['code'], c['titre'], embedded_video(c['lien'])))
