"""
Contexte du schéma gold.* — décrit exactement les tables/colonnes réelles
disponibles pour le text-to-SQL. Sert de garde-fou : Mistral ne doit
générer des requêtes que sur ce périmètre, jamais sur staging/validated/
quarantine ni inventer des colonnes qui n'existent pas.

À maintenir manuellement en cohérence avec les modèles dbt
(models/marts/dimensions/*.sql et models/marts/facts/*.sql).
"""

GOLD_SCHEMA_CONTEXT = """
SCHÉMA DISPONIBLE (lecture seule, schéma "gold" uniquement) :

════════════════════════════════════════════════════════════════
DOMAINE PRODUCTION
════════════════════════════════════════════════════════════════

TABLE gold.fact_production (grain : un OF)
  - production_key (clé)
  - code_of (texte)
  - machine_key, produit_key, temps_key (clés étrangères)
  - date_debut, date_fin (timestamp)
  - qte_prevue, qte_produite, qte_rebut (entiers)
  - statut (texte : 'Terminé' ou 'En Cours')
  - trs_pct, disponibilite_pct, performance_pct, qualite_pct (numérique, en %,
    peuvent être hors de la plage 80-120% : ce sont des valeurs réelles terrain,
    pas des anomalies à filtrer)

TABLE gold.fact_arrets (grain : un arrêt machine)
  - arret_key (clé)
  - code_of, machine_key, motif_key, temps_key
  - date_debut, date_fin (timestamp)
  - duree_min (numérique)

TABLE gold.fact_rebuts (grain : une saisie de rebut)
  - rebut_key (clé)
  - code_of, machine_key, produit_key, temps_key
  - composant_cible, motif (texte)
  - quantite (entier)
  - date_saisie (timestamp)

TABLE gold.dim_machine
  - machine_key (clé)
  - machine (texte, nom de la machine de PRODUCTION)
  - atelier (texte : 'Atelier IMPEC', 'Atelier Soufflage', 'Atelier VRAC',
    'Atelier Ensacheuse COCO')

TABLE gold.dim_produit (référentiel PRODUCTION)
  - produit_key (clé)
  - code (texte, code produit court, ex: 'VR011')
  - libelle (texte, nom complet du produit)

TABLE gold.dim_temps (grain : un jour calendaire, PARTAGÉE par tous les domaines)
  - temps_key (clé)
  - date (date)
  - annee, mois, semaine, jour_semaine_num (entiers)
  - est_weekend (booléen)

TABLE gold.dim_motif_arret
  - motif_key (clé)
  - type_arret (texte) : SEULEMENT 2 valeurs possibles, exactement
    'Non Planifié' ou 'Planifié' (avec accents, casse exacte). Ne jamais
    utiliser 'Panne' comme valeur de type_arret, ça n'existe pas dans
    cette colonne — "panne" est une valeur de la colonne motif (voir
    ci-dessous), sous le type_arret 'Non Planifié'.
  - motif (texte) : motif détaillé de l'arrêt. Valeurs sous
    type_arret = 'Non Planifié' : 'Panne', 'Accident de travail',
    'Attente Bacs', 'Attente Cuve', 'Attente gerbeur', 'Attente PDR',
    'Attente Vrac', "Baisse de pression d'air", "Changement d'outils",
    'Coupure courant', "Coupure d'eau", "Evacuation d'urgence",
    'Manque effectif production', 'Non-conformité produit (bloqué)',
    'Problème aération', 'Réglage machine', 'Rupture MP'.
    Valeurs sous type_arret = 'Planifié' : 'Attente mousse',
    'Changement de bobine', 'Changement de film', "Changement d'étiquette",
    'Changement moule', 'Démarrage machine', 'Essai',
    'Graissage / lubrification', 'Maintenance conditionnelle',
    'Nettoyage atelier', "Nettoyage fin d'équipe", 'Nettoyage machine',
    'Pause', 'Préchauffage', 'Sensibilisation sécurité / 5S / Lean',
    'Transfert', 'Validation démarrage production'.
  - est_planifie (booléen) : ANOMALIE DE DONNÉES CONNUE, cette colonne
    vaut TRUE pour toutes les lignes actuellement (y compris pour des
    motifs non planifiés comme 'Panne' ou 'Accident de travail') — ne
    JAMAIS l'utiliser pour distinguer planifié/non-planifié, se fier
    uniquement à type_arret.

RÈGLES MÉTIER — ARRÊTS/PANNES :
  - "panne(s)" dans une question utilisateur -> filtrer sur
    dma.motif = 'Panne' (PAS type_arret = 'Panne', qui n'existe pas).
  - "arrêt(s) non planifié(s)" (sens large, au-delà des seules pannes)
    -> filtrer sur dma.type_arret = 'Non Planifié'.
  - Si le mot "panne" est utilisé au sens large pour désigner tout
    incident/dysfonctionnement (pas seulement le motif exact 'Panne'),
    envisager aussi motif IN ('Panne', 'Accident de travail',
    'Coupure courant', 'Baisse de pression d''air', 'Réglage machine')
    selon le contexte de la question — mais par défaut, "panne" seul
    signifie motif = 'Panne'.

════════════════════════════════════════════════════════════════
DOMAINE ÉNERGIE
════════════════════════════════════════════════════════════════

TABLE gold.fact_energie (grain : un équipement x un jour)
  - energie_key (clé)
  - equipement_id (texte)
  - equipement_key, temps_key (clés étrangères)
  - kwh_consomme (numérique, consommation électrique du jour)
  - tarif_kwh_ar (entier, tarif en Ariary par kWh)
  - cout_energie_recalcule_ar (entier, coût recalculé = kwh_consomme x
    tarif_kwh_ar — VALEUR FAISANT FOI, à utiliser en priorité)
  - cout_energie_ar_source (entier, valeur brute du fichier source, peut
    diverger légèrement du recalcul — ne pas l'utiliser pour des calculs,
    seulement pour comparaison/audit)
  - ecart_cout_source_recalcule_ar (écart entre les deux, pour traçabilité)
  - taux_defaut_pct (numérique, taux de défaut/panne du jour)
  - heures_arret (numérique, heures d'arrêt de l'équipement ce jour-là)

TABLE gold.dim_equipement_energie
  - equipement_key (clé)
  - equipement_id (texte, ex: 'MC224')
  - equipement_nom (texte — ATTENTION : ce sont des ÉQUIPEMENTS ÉLECTRIQUES,
    ex. "2 CELLULES INTERRUPTEUR 24KV/400A", PAS les machines de production
    de dim_machine. Ces deux référentiels sont totalement distincts, ne
    jamais les confondre ni tenter de les joindre entre eux.)
  - ligne, categorie_simulation (texte)
  - kwh_base_jour (numérique, consommation théorique de référence)
  - p_utilisation_semaine (numérique, taux d'utilisation en semaine)
  - taux_defaut_base_pct (numérique)
  - consomme_energie (booléen)
  - taux_defaut_applicable (booléen)

════════════════════════════════════════════════════════════════
DOMAINE PRIX MARCHÉ
════════════════════════════════════════════════════════════════

TABLE gold.fact_prix_marche (grain : un produit x une enseigne x une date
  de simulation — DÉPIVOTÉ : une ligne par enseigne, pas une colonne par
  enseigne)
  - prix_marche_key (clé)
  - code_produit (texte)
  - produit_key (clé étrangère vers dim_produit — ATTENTION : NULL pour
    environ 65% des lignes, car le référentiel produits de ce domaine
    "Prix Marché" ne recoupe que partiellement le référentiel produits
    de PRODUCTION. Si produit_key est NULL, se rabattre sur code_produit
    directement, ne jamais exclure ces lignes pour autant.)
  - enseigne_code (clé étrangère vers dim_enseigne)
  - temps_key (clé étrangère vers dim_temps, date de la simulation)
  - prix_simule_ar (entier, prix simulé chez cette enseigne, en Ariary)
  - cout_revient_reel_ar (entier, PEUT ÊTRE NULL — c'est un champ à
    saisir manuellement, son absence est normale, pas une anomalie)
  - marge_cible (numérique, entre 0 et 1, ex: 0.25 = 25%)
  - prix_cout_plus_marge_ar (entier, prix théorique = coût + marge cible)
  - ecart_marche_vs_cout_marge_ar (entier, écart global toutes enseignes)
  - ecart_enseigne_vs_cout_marge_ar (entier, écart spécifique à CETTE
    enseigne par rapport au prix théorique — plus précis que le précédent)
  - confiance (texte, niveau de confiance de la simulation)

TABLE gold.dim_enseigne (5 lignes fixes)
  - enseigne_code (clé : 'LEADER_PRICE', 'CARREFOUR', 'SUPER_U',
    'MAGASIN_LOCAL', 'PRO_GROS')
  - enseigne_nom (texte, nom affichable)
  - canal_distribution (texte : 'grande_distribution', 'proximite',
    'grossiste')

════════════════════════════════════════════════════════════════
RELATIONS (clés étrangères -> clé primaire de la dimension)
════════════════════════════════════════════════════════════════
  fact_production.machine_key      -> dim_machine.machine_key
  fact_production.produit_key      -> dim_produit.produit_key
  fact_production.temps_key        -> dim_temps.temps_key
  fact_arrets.machine_key          -> dim_machine.machine_key
  fact_arrets.motif_key            -> dim_motif_arret.motif_key
  fact_arrets.temps_key            -> dim_temps.temps_key
  fact_rebuts.machine_key          -> dim_machine.machine_key
  fact_rebuts.produit_key          -> dim_produit.produit_key
  fact_rebuts.temps_key            -> dim_temps.temps_key
  fact_energie.equipement_key      -> dim_equipement_energie.equipement_key
  fact_energie.temps_key           -> dim_temps.temps_key
  fact_prix_marche.produit_key     -> dim_produit.produit_key (partiel, ~35%)
  fact_prix_marche.enseigne_code   -> dim_enseigne.enseigne_code
  fact_prix_marche.temps_key       -> dim_temps.temps_key

RÈGLES MÉTIER IMPORTANTES :
  - TRS = Disponibilité x Performance x Qualité (OEE standard)
  - Un TRS hors de 80-120% est une donnée réelle valide, pas une erreur
  - "cette semaine" = derniers 7 jours avec données réelles, PAS forcément
    calé sur MAX(dim_temps.date) qui peut inclure une marge de dates future
    vide (toujours vérifier qu'une valeur existe avant de considérer un jour)
  - Les "machines" de dim_machine (production) et les "équipements" de
    dim_equipement_energie (énergie) sont DEUX RÉFÉRENTIELS DISTINCTS,
    ne jamais les joindre entre eux ni supposer une correspondance
  - Pour les coûts énergie, toujours utiliser cout_energie_recalcule_ar
    (recalculé), pas cout_energie_ar_source (valeur brute source)
  - Pour comparer un prix à plusieurs enseignes, penser à filtrer/grouper
    par enseigne_code plutôt que de sommer toutes les enseignes ensemble
    (ce qui n'aurait pas de sens métier)
"""