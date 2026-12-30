import csv

import glob
import html
import os
import re

# L'ordre de cette liste est celui des rubriques dans les pages de chapitre
ASSOC_TYPES = {'Essentiel': "L'essentiel du cours",
               'DiaN': 'Démos in a Nutshell',
               'Animation': 'Animations',
               'Cours': 'Vidéos de cours',
               'PrepaTD': 'PrépaTD',
               'TD': 'Exercices de TD',
               'Savoir-faire': 'Savoir-faire',
               'PM': 'Points méthode',
               'Pardef': 'Par définition',
               'TP': 'Savoir-faire de TP',
               'Expérience': 'Expériences amusantes'}

# Les pages qui ne viennent pas de donnees_videos.csv
AUTRES_TYPES = {'Animations-cours': 'Animations des notes de cours',
                'TP-express': 'TP-express',
                'CapNum': 'CapNum (capacités numériques)'}

# Les vidéos hors des chapitres de physique, à mettre dans donnees_videos.csv avec un
# chapitre vide. Elles remplacent {TYPE} dans les modèles informatique.txt et prepa.txt
HORS_CHAPITRE = {'Python': 'Python',
                 'Informatique': 'Algorithmique et bases de données',
                 'Prépa': 'La prépa au lycée Kléber',
                 'Conférence': 'Conférences'}

# Couleur de chaque bloc sur la page d'accueil
COULEURS = {'Outils transversaux': '#5b6470', 'Optique': '#b45309', 'Electricité': '#1d6fa8',
            'Electricité & Mécanique': '#0f766e', 'Mécanique': '#b3362b', 'Induction': '#7446b8',
            'Thermodynamique': '#c2410c', 'Phénomènes ondulatoires': '#3b4fb8'}

def lecture_chap(fichier):
    DICO = {}
    ordre = []
    with open(fichier, newline='') as csvfile:
        reader = csv.DictReader(csvfile, delimiter=';')
        for row in reader:
            numero = row['Numéro']
            titre = row['Titre']
            lien = row['Lien']
            bloc = row['Bloc']
            ordre= float(row['Ordre'])
            DICO[numero] = {'Titre': titre, 'Lien': lien, 'Bloc': bloc, 'Ordre': ordre}
        return DICO

def lecture_donnees(fichier):
    types = set()
    matieres = set()
    videos = []
    with open(fichier, newline='') as csvfile:
        reader = csv.DictReader(csvfile, delimiter=';')
        for row in reader:
            types.add(row['Type'])
            matieres.add(row['Matière'])
            videos.append(row)
        return videos, matieres, types



def embedded_video(lien):
    lien = lien.replace('youtube.com/shorts/', 'youtu.be/')
    video_inline = lien.replace('https://youtu.be/', 'https://www.youtube.com/embed/')
    return """<div style="text-align:center">
<iframe width="560" height="315" src="{}" title="YouTube video player" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe>
</div>
""".format(video_inline)

def embedded_playlist(lien):
    video_inline = lien.replace('https://youtube.com/playlist?', 'https://www.youtube.com/embed/videoseries?')
    return """<div style="text-align:center">
<iframe width="560" height="315"
src="{}"
title="YouTube video player" frameborder="0" allow="accelerometer; autoplay;
clipboard-write; encrypted-media; gyroscope; picture-in-picture"
allowfullscreen></iframe>
</div>
""".format(video_inline)

def identifiant(lien):
    """ Le code de la vidéo: https://youtu.be/XXXX?feature=share -> XXXX """
    return lien.split('?')[0].rstrip('/').split('/')[-1]

def vignette(video):
    """
    Une image cliquable, remplacée par le lecteur au clic (voir assets/site.js).
    On prend assets/miniatures/CODE.jpg si elle existe, sinon l'image de YouTube.
    """
    code = identifiant(video['Lien'])
    image = 'assets/miniatures/{}.jpg'.format(code)
    if os.path.exists(image):
        image = "{{ '/" + image + "' | relative_url }}"
    else:
        image = 'https://i.ytimg.com/vi/{}/mqdefault.jpg'.format(code)
    # Une adresse en ?t=541 commence la lecture à 541 secondes
    debut = re.search(r'[?&]t=(\d+)', video['Lien'])
    debut = ' data-debut="{}"'.format(debut.group(1)) if debut else ''
    classe = 'video short' if '/shorts/' in video['Lien'] else 'video'
    return ('<div class="{}"><a href="{}" data-video="{}"{}><img src="{}" alt="" loading="lazy">'
            '<span>{}</span></a></div>\n').format(classe, html.escape(video['Lien']), code, debut, image,
                                               html.escape(video['Titre']))

def grille(videos, classe='grille'):
    return '<div class="{}">\n{}</div>\n\n'.format(classe, ''.join(vignette(v) for v in videos))

def par_bloc(chapitres):
    """ Les chapitres dans l'ordre de progression, regroupés par bloc: {bloc: [chapitres]} """
    blocs = {}
    for c in sorted(chapitres, key=lambda c: chapitres[c]['Ordre']):
        blocs.setdefault(chapitres[c]['Bloc'], []).append(c)
    return blocs

def pdf_du_chapitre(chapitre):
    """ Les pdf existants: {'cours': 'pdf/xxx.pdf', 'enonce': ..., 'indications': ..., 'corrige': ...} """
    C = chapitre
    if 'S' in chapitre and len(chapitre) < 3:
        C = chapitre[0] + '0' + chapitre[1]
    pdfs = {}
    # S'il y a deux versions du cours, on prend la version légère
    liste = sorted(glob.glob('Physique/pdf/{}*.pdf'.format(C)), key=lambda f: ('leger' not in f, f))
    nom = ''
    if len(liste) > 0:
        pdfs['cours'] = liste[0].replace('Physique/', '')
        nom = os.path.basename(liste[0])[:-len('.pdf')]
    for genre in ['enonce', 'indications', 'corrige']:
        # S'il y a plusieurs TD, on prend celui qui porte le même nom que le cours
        liste = sorted(glob.glob('Physique/pdf/td{}*{}.pdf'.format(C, genre)),
                       key=lambda f: ('td{}_{}.pdf'.format(nom, genre) not in f, f))
        if len(liste) > 0:
            pdfs[genre] = liste[0].replace('Physique/', '')
    return pdfs

def fabrique_page_chapitre(chapitre, matiere='Physique'):
    chap = CHAP[matiere][chapitre]
    fichier = '{}/{}.md'.format(matiere, chapitre)
    titre = '{}, {}'.format(chapitre, chap['Titre'].strip())
    # Les vidéos associées à ce chapitre
    videos = [v for v in DONNEES_VIDEOS if v['Chapitre'] == chapitre and v['Matière'] == matiere]
    rubriques = [(t, [v for v in videos if v['Type'] == t]) for t in ASSOC_TYPES]
    rubriques = [(t, vids) for t, vids in rubriques if len(vids) > 0]
    pdfs = pdf_du_chapitre(chapitre) if matiere == 'Physique' else {}

    s = '---\ntitle: "{}"\n---\n'.format(titre)
    # Le bandeau: titre, pdf et playlist
    s += '<div class="bandeau">\n<p><a href="../">Accueil</a> › <a href="../#chapitres">{}</a></p>\n'.format(
        html.escape(chap['Bloc']))
    s += '<h1>{}</h1>\n<div class="liens">\n'.format(html.escape(titre))
    for genre, nom in [('cours', 'Notes de cours'), ('enonce', 'TD, énoncés'),
                       ('indications', 'TD, indications'), ('corrige', 'TD, corrigés partiels')]:
        if genre in pdfs:
            s += '<a href="{}">{}</a>\n'.format(pdfs[genre], nom)
    s += '<a href="{}">Playlist YouTube</a>\n</div>\n</div>\n\n'.format(html.escape(chap['Lien']))
    # Le sommaire puis les vidéos
    s += '<nav class="sommaire" aria-label="Sommaire">\n'
    for t, vids in rubriques:
        s += '<a href="#{}">{} <small>{}</small></a>\n'.format(t, ASSOC_TYPES[t], len(vids))
    s += '</nav>\n\n'
    for t, vids in rubriques:
        s += '<h2 id="{}">{}</h2>\n\n'.format(t, ASSOC_TYPES[t]) + grille(vids)
    # Les chapitres voisins dans la progression
    ordre = sorted(CHAP[matiere], key=lambda c: CHAP[matiere][c]['Ordre'])
    i = ordre.index(chapitre)
    s += '<nav class="voisins" aria-label="Chapitres voisins">\n'
    for j, classe, nom in [(i-1, 'precedent', 'Chapitre précédent'), (i+1, 'suivant', 'Chapitre suivant')]:
        if 0 <= j < len(ordre):
            s += '<a class="{}" href="{}.html"><small>{}</small>{}, {}</a>\n'.format(
                classe, ordre[j], nom, ordre[j], html.escape(CHAP[matiere][ordre[j]]['Titre'].strip()))
    s += '</nav>\n'
    with open(fichier, 'w') as f:
        f.write(s)

def fabrique_page_type(type, matiere='Physique'):
    """ La page qui rassemble toutes les vidéos d'un même type """
    chapitres = CHAP[matiere]
    videos = [v for v in DONNEES_VIDEOS if v['Type'] == type and v['Matière'] == matiere]
    if len(videos) == 0: return
    s = '# {} en {}\n\n'.format(ASSOC_TYPES[type], matiere)
    for bloc, chaps in par_bloc(chapitres).items():
        chaps = [c for c in chaps if any(v['Chapitre'] == c for v in videos)]
        if len(chaps) > 0:
            s += '## {}\n\n'.format(bloc)
        for c in chaps:
            s += '### [{}, {}]({}.html)\n\n'.format(c, chapitres[c]['Titre'].strip(), c)
            s += grille([v for v in videos if v['Chapitre'] == c])
    with open('{}/{}.md'.format(matiere, type), 'w') as f:
        f.write(s)

def fabrique_accueil(matiere='Physique'):
    """
    Fabrique index.md en complétant index.txt avec les nouveautés (nouveautes.csv, une
    adresse par ligne, à prendre dans donnees_videos.csv), les chapitres et les types
    """
    chapitres = CHAP[matiere]
    par_code = {identifiant(v['Lien']): v for v in DONNEES_VIDEOS}
    with open('nouveautes.csv', newline='') as f:
        codes = [identifiant(row['Lien']) for row in csv.DictReader(f, delimiter=';')]
    nouveautes = grille([par_code[c] for c in codes], 'nouveautes')

    blocs = '<div class="blocs">\n'
    for bloc, chaps in par_bloc(chapitres).items():
        blocs += '<section class="bloc" style="--couleur:{}">\n<h3>{}</h3>\n<ul>\n'.format(
            COULEURS.get(bloc, '#5b6470'), html.escape(bloc))
        for c in chaps:
            nombre = len({v['Lien'] for v in DONNEES_VIDEOS if v['Chapitre'] == c and v['Matière'] == matiere})
            blocs += '<li><a href="{}/{}.html"><b>{}</b><span>{}</span><small>{}</small></a></li>\n'.format(
                matiere, c, c, html.escape(chapitres[c]['Titre'].strip()), nombre)
        blocs += '</ul>\n</section>\n'
    blocs += '</div>'

    types = '<div class="liens">\n'
    for t, nom in {**ASSOC_TYPES, **AUTRES_TYPES}.items():
        types += '<a href="{}/{}.html">{}</a>\n'.format(matiere, t, nom)
    types += '</div>'

    with open('index.txt') as f:
        s = f.read()
    s = s.replace('{NOUVEAUTES}', nouveautes.strip()).replace('{CHAPITRES}', blocs).replace('{TYPES}', types)
    with open('index.md', 'w') as f:
        f.write(s)

def fabrique_page_hors_chapitre(nom):
    """ Fabrique nom.md en remplaçant {Python}, {Conférence}, etc dans nom.txt par les vidéos """
    with open('{}.txt'.format(nom)) as f:
        s = f.read()
    for type in HORS_CHAPITRE:
        s = s.replace('{' + type + '}', grille([v for v in DONNEES_VIDEOS if v['Type'] == type]).strip())
    with open('{}.md'.format(nom), 'w') as f:
        f.write(s)

if __name__ == '__main__':

    CHAP_PHYS = lecture_chap('chapitres_physique.csv')

    CHAP = {'Physique': CHAP_PHYS}

    DONNEES_VIDEOS, MATIERES, TYPES = lecture_donnees('donnees_videos.csv')

    # Création des différents répertoires
    for matiere in CHAP:
        if not os.path.exists(matiere):
            os.mkdir(matiere)
            print('Création du répertoire {}/'.format(matiere))


    # Exécution proprement dite
    for matiere in CHAP:
        for chap in CHAP[matiere]:
            fabrique_page_chapitre(chap, matiere)


    # On fabrique aussi les pages principales de chaque matière en complétant le
    # fichier .txt déjà présent avec la liste des chapitres disponibles

    for matiere in CHAP:
        mat = matiere.lower()
        s = ''
        with open('{}.txt'.format(mat)) as f:
            for r in f:
                s += r
        generic = '* [{}]({}/{}.html) \n'
        with open('{}.md'.format(mat), 'w') as f:
            try:
                chapitres = CHAP[matiere]
                chaps = list(chapitres.keys())
                print(chaps)
                chaps.sort(key=lambda c: chapitres[c]['Ordre'])
                bloc = None
                for c in chaps:
                    if not(bloc) or bloc != chapitres[c]['Bloc']:
                        bloc = chapitres[c]['Bloc']
                        s += '\n\n### {}\n\n'.format(bloc)
                    print(c)
                    s+= generic.format(chapitres[c]['Titre'], matiere, c)
                s += '\n\n'
            except :
                raise
            f.write(s)
        # Pour chaque matière, on regarde aussi les pages spécifiques pour chaque type de vidéo
        for type in ASSOC_TYPES:
            fabrique_page_type(type, matiere)

    fabrique_accueil()
    fabrique_page_hors_chapitre('informatique')
    fabrique_page_hors_chapitre('prepa')

    # Et pour finir, la liste des vidéos pour le champ de recherche
    from fabrique_recherche import fabrique_recherche
    fabrique_recherche()
