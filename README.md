# ACC Cameo - Plateforme d'Analyse Energetique

> Outil d'analyse et d'optimisation pour les operations d'autoconsommation collective (ACC), developpe en collaboration avec le **Master Energie de l'Universite de Montpellier**.

---

## Sommaire

1. [Presentation generale](#1--presentation-generale)
2. [Comment utiliser la plateforme](#2--comment-utiliser-la-plateforme)
3. [Architecture du code - Guide pour modifier](#3--architecture-du-code--guide-pour-modifier)
4. [Deploiement sur Streamlit Cloud](#4--deploiement-sur-streamlit-cloud)
5. [FAQ et Ressources](#5--faq-et-ressources)

---

## 1 — Presentation generale

### A quoi sert cette plateforme ?

Cette plateforme permet d'analyser les donnees energetiques d'une operation d'**autoconsommation collective** (ACC). Elle prend en entree des fichiers CSV fournis par Enedis et propose :

- **Un bilan energetique** : courbes de charge, profils de consommation/production, repartition HP/HC, synthese par site
- **Des predictions annuelles** : a partir d'un mois de donnees, la plateforme extrapole la consommation et la production sur 12 mois grace a des facteurs saisonniers
- **Une etude de dimensionnement** : simulation de l'impact d'un changement de capacite PV, calcul du retour sur investissement sur 25 ans

### Format des donnees attendu

La plateforme accepte les fichiers CSV au format Enedis avec 4 colonnes separees par des points-virgules :

| Colonne | Description | Exemple |
|---------|-------------|---------|
| `Instant` | Date et heure (pas de 15 min) | `01/09/2025 00:00` |
| `PRM` | Identifiant du compteur | `ACC00000669` |
| `Valeur` | Puissance moyenne en Watts | `26476` |
| `Type` | Type de mesure | `Consommation` |

Les types possibles sont : `Consommation`, `Production`, `Autoconsommation`, `Surplus`, `Complement`.

> **Note** : La conversion en kWh se fait automatiquement : `kWh = Valeur / 4000`

---

## 2 — Comment utiliser la plateforme

### Etape 1 : Charger vos donnees

Dans le **panneau lateral gauche**, cliquez sur "Browse files" ou glissez-deposez vos fichiers CSV. Vous pouvez charger **plusieurs fichiers** (par exemple un par mois) — ils seront automatiquement combines.

### Etape 2 : Configurer la tarification

Toujours dans le panneau lateral, ajustez :

- **Tarif HP** (Heures Pleines) : prix du kWh en periode de pointe
- **Tarif HC** (Heures Creuses) : prix du kWh en heures creuses
- **Tarif de vente** : prix de revente du surplus au reseau
- **Plages HC** : choisissez entre Nuit (22h-6h), Midi+Nuit, ou personnalise

### Etape 3 : Naviguer entre les onglets

La plateforme comporte **3 onglets** :

| Onglet | Contenu |
|--------|---------|
| **Bilan** | Courbes de charge, heatmaps, profils horaires HP/HC, synthese par site, tendance multi-mois |
| **Predictions** | Extrapolation annuelle avec facteurs saisonniers, projection mensuelle, analyse par saison |
| **Strategie** | Simulation avec facteur k, courbe de charge simulee, ROI 25 ans, comparaison de scenarios |

### Etape 4 : Exporter les resultats

Chaque onglet propose un **bouton "Exporter CSV"** pour telecharger les resultats sous forme de tableur.

---

## 3 — Architecture du code — Guide pour modifier

Le code est contenu dans un **seul fichier** : `streamlit_acc_platform.py`. Il est organise en **5 grandes sections** que nous detaillons ci-dessous avec les numeros de lignes pour s'y retrouver facilement.

### Vue d'ensemble

```
streamlit_acc_platform.py (environ 1 640 lignes)
│
├── SECTION 1 : Configuration & Constantes ........... lignes 1 → 70
├── SECTION 2 : Styles visuels (CSS) ................. lignes 72 → 472
├── SECTION 3 : Fonctions utilitaires ................ lignes 475 → 665
├── SECTION 4 : Fonctions de calcul .................. lignes 667 → 762
├── SECTION 5 : Interface utilisateur ................ lignes 764 → fin
│   ├── Panneau lateral (sidebar) .................... lignes 774 → 848
│   ├── Chargement des donnees ....................... lignes 851 → 932
│   ├── Onglet 1 : Bilan ............................ lignes 941 → 1145
│   ├── Onglet 2 : Predictions ...................... lignes 1148 → 1269
│   └── Onglet 3 : Strategie ........................ lignes 1270 → 1600
└── Footer ........................................... dernières lignes
```

---

### SECTION 1 : Configuration & Constantes (lignes 1 → 70)

**Ce que ca fait** : Definit les parametres generaux de l'application.

**Ce qu'on peut modifier facilement** :

| Element | Ligne(s) | Description |
|---------|----------|-------------|
| `COLORS` | 30-52 | Couleurs de l'interface (codes hexadecimaux). Changez ici pour modifier le theme |
| `PROD_FACTORS` | 55-58 | Facteurs saisonniers de production PV par mois (1.0 = maximum en ete) |
| `CONSO_FACTORS` | 60-63 | Facteurs saisonniers de consommation par mois (1.35 = maximum en hiver) |
| `DAYS_IN_MONTH` | 68 | Nombre de jours par mois (utile si annee bissextile) |

> **Exemple** : Pour adapter les facteurs saisonniers a une autre region que le sud de la France, modifiez `PROD_FACTORS` et `CONSO_FACTORS`.

---

### SECTION 2 : Styles visuels / CSS (lignes 72 → 472)

**Ce que ca fait** : Definit l'apparence visuelle de la plateforme (couleurs, polices, taille des elements).

**Faut-il y toucher ?** Rarement. Cette section force un theme clair et personnalise les composants Streamlit. Si vous souhaitez changer les couleurs globales, preferez modifier le fichier `.streamlit/config.toml` plutot que le CSS.

---

### SECTION 3 : Fonctions utilitaires (lignes 475 → 665)

**Ce que ca fait** : Contient les fonctions qui chargent et preparent les donnees.

| Fonction | Ligne | Role |
|----------|-------|------|
| `metric_card()` | 479 | Genere une carte de KPI visuelle (HTML) |
| `apply_style()` | 488 | Applique le style uniforme aux graphiques Plotly |
| `get_season()` | 523 | Determine la saison a partir du mois |
| `is_heure_creuse()` | 530 | Verifie si une heure est en HC (gere les plages qui traversent minuit) |
| `parse_single_file()` | 542 | Lit un fichier CSV et verifie les colonnes |
| `process_dataframe()` | 558 | Convertit les dates, calcule les kWh, ajoute les colonnes derivees |
| `load_data()` | 586 | Charge un fichier unique (avec cache) |
| `load_multiple_files()` | 599 | Charge et combine plusieurs fichiers, supprime les doublons |

> **Pour ajouter un nouveau format de CSV** : Modifiez `parse_single_file()` pour accepter d'autres separateurs ou noms de colonnes.

---

### SECTION 4 : Fonctions de calcul (lignes 667 → 762)

**Ce que ca fait** : Contient la logique metier — les calculs energetiques et financiers.

| Fonction | Ligne | Role |
|----------|-------|------|
| `extrapolate_annual()` | 671 | Extrapole les donnees d'un mois sur 12 mois en utilisant les facteurs saisonniers |
| `calculate_roi_25_years()` | 736 | Calcule le retour sur investissement sur 25 ans avec degradation PV (-0.5%/an) et inflation electricite (+2%/an) |

> **Pour changer le taux de degradation PV** : Modifiez le parametre `degradation_pv=0.005` dans `calculate_roi_25_years()` (ligne 736). `0.005` = 0.5% par an.

> **Pour changer l'inflation electricite** : Modifiez `inflation_elec=0.02` (2% par an par defaut).

---

### SECTION 5 : Interface utilisateur (lignes 764 → fin)

C'est la section la plus longue. Elle construit les pages visibles par l'utilisateur.

#### Panneau lateral / Sidebar (lignes 774 → 848)

Contient : chargement des fichiers, tarifs HP/HC, plages horaires, parametres d'installation (capacite kWc, investissement).

> **Pour ajouter un nouveau parametre** (ex: taux d'actualisation) : Ajoutez un `st.number_input()` dans cette section.

#### Chargement et KPIs principaux (lignes 851 → 932)

Apres le chargement des fichiers, cette section calcule les **4 KPIs principaux** affiches en haut de page :

- Consommation totale du site
- Production totale
- Taux d'autoconsommation / autosuffisance
- Economies realisees

#### Onglet 1 — Bilan (lignes 941 → 1145)

Contient :

- **Filtres** (sites, periode, types) — lignes 943-953
- **Courbes de charge** — lignes 957-971
- **Profils** (heatmap + profil horaire en HP/HC) — lignes 975-1064
- **Synthese par site** — lignes 1065-1104 : tableau detaillant chaque compteur PRM
- **Tendance multi-mois** — lignes 1106-1145 : apparait automatiquement si les donnees couvrent plusieurs mois

#### Onglet 2 — Predictions (lignes 1148 → 1269)

Contient :

- Selection du mois source et affichage des facteurs saisonniers
- Bouton "Generer les predictions" qui appelle `extrapolate_annual()`
- Graphique de projection mensuelle (barres + ligne autoconsommation)
- Analyse par saison (ete, automne, hiver, printemps)
- **Bouton d'export CSV**

#### Onglet 3 — Strategie (lignes 1270 → 1600)

Contient :

- **Slider du facteur k** — ligne 1280 : multiplie la production PV (k=2 = doublement)
- **Courbe de charge simulee** — lignes 1309-1370 : superpose consommation reelle et production modifiee
- **Metriques sur la periode** — lignes 1373-1410
- **Projection annuelle** — lignes 1412-1448 : extrapolation avec facteurs saisonniers
- **ROI sur 25 ans** — lignes 1450-1505 : graphique du benefice cumule
- **Comparaison multi-scenarios** — lignes 1507-1600 : tableau comparatif pour k = 0.5 a 2.5
- **Bouton d'export CSV**

---

## 4 — Deploiement sur Streamlit Cloud

### Premier deploiement

1. Allez sur [share.streamlit.io](https://share.streamlit.io)
2. Connectez-vous avec votre **compte GitHub**
3. Cliquez sur **"New app"**
4. Remplissez les champs :
   - **Repository** : `HafsiH/acc-cameo-platform`
   - **Branch** : `master`
   - **Main file path** : `streamlit_acc_platform.py`
5. Cliquez sur **"Deploy"**
6. Attendez 2-3 minutes — votre application sera accessible via une URL publique

### Re-deploiement apres modification

Si vous modifiez le code sur GitHub, Streamlit Cloud **detecte automatiquement** les changements et redéploie. Sinon :

1. Allez sur votre tableau de bord Streamlit Cloud
2. Trouvez votre application
3. Cliquez sur les **3 points** (menu) → **"Reboot app"**

### Modifier le code directement sur GitHub

Si vous n'etes pas a l'aise avec Git en ligne de commande :

1. Allez sur [github.com/HafsiH/acc-cameo-platform](https://github.com/HafsiH/acc-cameo-platform)
2. Cliquez sur le fichier `streamlit_acc_platform.py`
3. Cliquez sur l'icone **crayon** (Edit this file)
4. Faites vos modifications
5. En bas de la page, cliquez sur **"Commit changes"**
6. Streamlit Cloud redéploiera automatiquement

### Tutoriels video recommandes

Pour aller plus loin, voici des tutoriels utiles :

- **Deployer une app Streamlit** : Recherchez sur YouTube `"How to deploy Streamlit app on Streamlit Cloud"` — de nombreux tutoriels de 5-10 min existent
- **Modifier du code Python sur GitHub** : Recherchez `"Edit files directly on GitHub tutorial"`
- **Comprendre Streamlit** : La documentation officielle est tres accessible → [docs.streamlit.io](https://docs.streamlit.io)

---

## 5 — FAQ et Ressources

### Questions frequentes

**Q : Mon fichier CSV n'est pas reconnu, que faire ?**
Verifiez que votre fichier contient bien les 4 colonnes : `Instant`, `PRM`, `Valeur`, `Type`, separees par des points-virgules (`;`).

**Q : Puis-je charger plusieurs mois de donnees ?**
Oui. Glissez-deposez plusieurs fichiers CSV en meme temps. La plateforme les combine automatiquement et affiche une tendance mensuelle.

**Q : Comment changer les tarifs HP/HC ?**
Directement dans le panneau lateral gauche de la plateforme. Les modifications sont appliquees en temps reel.

**Q : Les predictions sont-elles fiables ?**
Elles sont basees sur des facteurs saisonniers moyens pour la France metropolitaine. Pour plus de precision, ajustez les facteurs `PROD_FACTORS` et `CONSO_FACTORS` dans le code (Section 1) en fonction de votre localisation.

**Q : Que signifie le facteur k dans l'onglet Strategie ?**
C'est un multiplicateur de la capacite PV actuelle. Par exemple, `k=1.5` simule une augmentation de 50% de la capacite de production solaire.

### Structure des fichiers du projet

```
acc-cameo-platform/
├── streamlit_acc_platform.py    ← Le code principal (tout est ici)
├── requirements.txt             ← Liste des librairies Python necessaires
├── .streamlit/
│   └── config.toml              ← Configuration du theme visuel
├── .gitignore                   ← Fichiers ignores par Git
└── README.md                    ← Ce document
```

### Technologies utilisees

| Technologie | Role |
|-------------|------|
| **Python** | Langage de programmation |
| **Streamlit** | Framework pour creer l'interface web |
| **Pandas** | Manipulation des donnees CSV |
| **Plotly** | Graphiques interactifs |
| **NumPy** | Calculs numeriques |

---

<p align="center">
<b>CAMEO</b>, en collaboration avec le <b>Master Energie de l'Universite de Montpellier</b>
</p>
