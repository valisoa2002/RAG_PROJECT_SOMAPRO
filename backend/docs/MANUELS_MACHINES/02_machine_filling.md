# PRISM Knowledge Document - Remplisseuses automatiques

## Document purpose
Connaissances générales sur les systèmes de remplissage automatique, utiles pour le raisonnement RAG sur les performances, la précision du dosage, la qualité et les causes de pertes.

## 1. Fonction d'une remplisseuse
Une remplisseuse automatique a pour fonction de doser et introduire une quantité déterminée de produit dans un contenant. Selon le produit et le procédé, le dosage peut être volumétrique, massique/pondéral, à piston, à pompe, par vis ou par une autre technologie.

## 2. Variables importantes
Les variables à considérer comprennent :
- type de produit ;
- viscosité ;
- densité ;
- température ;
- volume ou masse cible ;
- tolérance de dosage ;
- vitesse de ligne ;
- nombre de têtes ;
- pression ou alimentation du produit ;
- stabilité de l'alimentation ;
- état des buses et conduites.

## 3. Causes générales d'un mauvais dosage
- variation des propriétés du produit ;
- alimentation irrégulière ;
- buse partiellement obstruée ;
- pression instable ;
- mauvais calibrage ;
- usure mécanique ;
- erreur de recette ;
- changement de format ;
- température hors plage ;
- perturbation de l'alimentation produit.

## 4. Effet sur la performance industrielle
Un mauvais réglage de remplissage peut provoquer :
- surconsommation de matière ;
- sous-dosage et non-conformité ;
- rebuts ;
- arrêts de réglage ;
- nettoyage supplémentaire ;
- baisse de cadence ;
- augmentation du coût par unité.

## 5. Lien avec les données PRISM
Pour analyser une remplisseuse, le Data Warehouse peut être croisé avec :
- quantité produite ;
- quantité bonne ;
- quantité rebutée ;
- cadence ;
- temps d'arrêt ;
- taux de défaut ;
- consommation matière ;
- consommation énergétique ;
- historique des changements de format.

## 6. Diagnostic RAG
Le RAG doit distinguer une connaissance générale d'une cause réellement observée.
Exemple :
- connaissance générale : "une obstruction de buse peut perturber le dosage" ;
- preuve client : "le rapport de maintenance du 17 juin indique une obstruction de la buse M03".

Le modèle ne doit pas transformer une cause générale en fait observé.

## Source de référence
Siemens, documentation d'application pour machines de remplissage et de conditionnement :
https://support.industry.siemens.com/cs/attachments/109983738/109983738_LinearLiquidFillingMachine_DOC_V1_1_en.pdf

## Authority
Constructeur / documentation technique industrielle.

## Usage RAG
Priorité élevée pour les questions générales sur les remplisseuses. Le manuel spécifique à la machine du client doit avoir une priorité supérieure.
