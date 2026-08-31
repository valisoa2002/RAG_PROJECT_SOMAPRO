# PRISM Knowledge Document - Maintenance, fiabilité et disponibilité

## Document purpose
Référence générale pour les questions liées aux arrêts, à la maintenance préventive, à la fiabilité et à la disponibilité des équipements.

## 1. Types de maintenance
- corrective : intervention après apparition d'une défaillance ;
- préventive : intervention planifiée destinée à réduire le risque de défaillance ;
- conditionnelle : intervention basée sur l'état observé ;
- prédictive : utilisation de mesures et modèles pour anticiper les défaillances.

## 2. Indicateurs
Des indicateurs peuvent inclure :
- disponibilité ;
- MTBF ;
- MTTR ;
- fréquence des pannes ;
- durée cumulée d'arrêt ;
- taux de maintenance préventive réalisée ;
- taux de maintenance corrective ;
- récurrence des défaillances.

## 3. Analyse d'une panne
Une analyse sérieuse doit distinguer :
- symptôme ;
- événement ;
- mode de défaillance ;
- cause probable ;
- cause racine ;
- conséquence ;
- action corrective ;
- action préventive.

## 4. Outils
- 5 Why ;
- Ishikawa ;
- Pareto ;
- AMDEC/FMEA ;
- analyse des tendances ;
- analyse de récurrence ;
- inspection ;
- maintenance préventive planifiée.

## 5. Lien avec le TRS
Les arrêts de maintenance affectent généralement la disponibilité. Une cause de perte de performance peut toutefois aussi être liée à l'état de l'équipement sans provoquer un arrêt complet.

## 6. Règle de diagnostic PRISM
Le système RAG doit distinguer :
- cause documentée ;
- hypothèse technique ;
- cause confirmée par données ;
- recommandation générale.

Exemple :
"Une courroie usée peut provoquer des pertes" = connaissance générale.
"Le rapport maintenance du 12/06 confirme une courroie usée sur M03" = fait documenté.

## Source de référence
ISO 14224:2016 - Petroleum, petrochemical and natural gas industries - Collection and exchange of reliability and maintenance data for equipment.
https://www.iso.org/standard/64076.html

Syntegon - Preventive Maintenance Kits and maintenance guidance.
https://www.syntegon.com/services/parts/preventive-maintenance-kits/

## Authority
Norme internationale / constructeur industriel.

## Usage RAG
Priorité élevée pour les questions générales de maintenance. Les historiques de panne internes doivent être indexés séparément et avoir priorité lorsqu'une machine réelle est demandée.
