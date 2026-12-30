// Recherche et lecture des vidéos. Sans JavaScript, les vignettes mènent à YouTube.
{
  const page = document.getElementById('page');
  const resultats = document.getElementById('resultats');
  const formulaire = document.getElementById('recherche');
  const mots = document.getElementById('mots');
  const type = document.getElementById('type');
  const base = document.body.dataset.base;

  // Un clic sur une vignette la remplace par le lecteur
  page.addEventListener('click', e => {
    const lien = e.target.closest('a[data-video]');
    if (!lien || e.ctrlKey || e.metaKey || e.shiftKey) return;
    e.preventDefault();
    const lecteur = document.createElement('iframe');
    lecteur.src = 'https://www.youtube.com/embed/' + lien.dataset.video + '?autoplay=1' +
      (lien.dataset.debut ? '&start=' + lien.dataset.debut : '');
    lecteur.title = lien.textContent.trim();
    lecteur.allow = 'accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture';
    lecteur.allowFullscreen = true;
    lien.parentNode.classList.add('lu');
    lien.querySelector('img').remove();
    lien.before(lecteur);
    lien.removeAttribute('data-video');
  });

  // Sans accents ni majuscules
  const simplifie = s => s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '')
    .replace(/œ/g, 'oe').replace(/[^a-z0-9.]+/g, ' ');
  // Le mot cherché doit commencer un mot du texte ; le « s » du pluriel ne compte pas
  const contient = (texte, mot) => (' ' + texte).includes(' ' + (mot.length > 3 ? mot.replace(/s$/, '') : mot));

  const cherche = donnees => {
    const demande = simplifie(mots.value).split(' ').filter(Boolean);
    const actif = demande.length > 0 || type.value !== '';
    page.hidden = actif;
    resultats.hidden = !actif;
    if (!actif) return;
    const note = v => demande.filter(m => contient(v.dansTitre, m)).length;
    const trouvees = donnees.videos
      .filter(v => (!type.value || v.types.includes(type.value)) && demande.every(m => contient(v.partout, m)))
      .map(v => [note(v), v]).sort((a, b) => b[0] - a[0]).map(x => x[1]);
    const n = trouvees.length;
    resultats.querySelector('h2').textContent =
      n === 0 ? 'Aucune vidéo trouvée' : n === 1 ? '1 vidéo trouvée' : n + ' vidéos trouvées';
    resultats.querySelector('ul').replaceChildren(...trouvees.map(v => {
      const ligne = document.createElement('li');
      const lien = document.createElement('a');
      const detail = document.createElement('small');
      lien.textContent = v.titre;
      lien.href = v.lien.startsWith('http') ? v.lien : base + v.lien;
      detail.textContent = [...v.types.map(t => donnees.types[t]),
        ...v.chapitres.map(c => c + ' ' + donnees.chapitres[c].titre)].join(', ');
      ligne.append(lien, detail);
      return ligne;
    }));
    scrollTo(0, 0);
  };

  fetch(base + 'recherche.json?v=' + document.body.dataset.version).then(r => r.json()).then(donnees => {
    for (const v of donnees.videos) {
      v.dansTitre = simplifie(v.titre);
      v.partout = simplifie([v.titre,
        ...v.chapitres.flatMap(c => [c, donnees.chapitres[c].titre, donnees.chapitres[c].bloc]),
        ...v.types.flatMap(t => [t, donnees.types[t]])].join(' '));
    }
    for (const [cle, nom] of Object.entries(donnees.types)) type.add(new Option(nom, cle));
    formulaire.hidden = false;
    mots.addEventListener('input', () => cherche(donnees));
    type.addEventListener('change', () => cherche(donnees));
    formulaire.addEventListener('submit', e => e.preventDefault());
    // Un lien du menu vers la page déjà ouverte referme la recherche
    document.querySelector('header nav').addEventListener('click', () => {
      formulaire.reset();
      cherche(donnees);
    });
  });
}
