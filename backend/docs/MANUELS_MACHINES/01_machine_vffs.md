# PRISM Knowledge Document - Machines VFFS / Ensacheuses verticales

## Document purpose
Knowledge de référence générale sur les machines Vertical Form-Fill-Seal (VFFS), destinée au RAG PRISM pour les questions d'exploitation, de performance, de réglage, de qualité et de maintenance.

## Scope
Ce document décrit les principes généraux d'une ensacheuse verticale VFFS. Il ne remplace pas le manuel du constructeur ni les paramètres propres à une machine installée chez le client.

## 1. Fonctionnement général
Une machine VFFS réalise généralement plusieurs opérations dans une séquence continue ou intermittente :
1. déroulage et guidage du film ;
2. formation du tube ;
3. dosage du produit ;
4. remplissage du sachet ;
5. soudure longitudinale et/ou transversale ;
6. découpe ;
7. évacuation du sachet ;
8. contrôle et rejet éventuel.

Les architectures peuvent varier selon le produit, le débit, le format de sachet et la technologie de dosage.

## 2. Sous-systèmes principaux
- dérouleur de film et contrôle de tension ;
- système de formage ;
- mâchoires ou systèmes de soudure ;
- convoyeurs et entraînements ;
- doseur ;
- capteurs de position et de présence ;
- système pneumatique ;
- automate PLC ;
- interface HMI ;
- systèmes d'alarme et de sécurité.

## 3. Facteurs influençant la cadence
La cadence réelle dépend notamment :
- de la vitesse des mouvements ;
- du temps de soudure ;
- de la précision et de la vitesse du doseur ;
- de la disponibilité du film ;
- de la stabilité du produit ;
- des changements de format ;
- des micro-arrêts ;
- des alarmes ;
- des réglages opérateur ;
- des limites mécaniques de la machine.

Une machine peut avoir une cadence nominale élevée sans atteindre cette cadence en production réelle.

## 4. Causes typiques de pertes de performance
Exemples à investiguer :
- film mal guidé ;
- tension de film instable ;
- mauvais réglage de soudure ;
- accumulation de produit dans la zone de soudure ;
- capteur encrassé ou mal positionné ;
- défaut pneumatique ;
- dérive du système de dosage ;
- mauvais réglage du format ;
- changement de rouleau ;
- bourrage ;
- défaut d'évacuation ;
- arrêts de sécurité.

Ces causes sont générales. Un diagnostic réel doit utiliser les alarmes et historiques de la machine concernée.

## 5. Lien avec le TRS
Pour PRISM, les pertes VFFS peuvent être classées selon les composantes du TRS :
- Disponibilité : pannes, arrêts de réglage, attente, changement de bobine, maintenance ;
- Performance : vitesse réduite, micro-arrêts, cadence réelle inférieure à la cadence de référence ;
- Qualité : mauvais scellage, poids hors tolérance, sachets défectueux, défaut d'impression.

## 6. Questions adaptées au RAG
- Quelles sont les causes fréquentes d'une baisse de cadence sur une VFFS ?
- Quels sous-systèmes peuvent provoquer des micro-arrêts ?
- Quels contrôles effectuer avant d'accuser une perte de performance ?
- Quels événements affectent la disponibilité ?
- Quels défauts peuvent dégrader la qualité du sachet ?

## Source de référence
Siemens, "Vertical Form Fill Seal Machine V1.0", application machine, Industry Online Support.
https://cache.industry.siemens.com/dl/files/389/109989389/att_1331716/v1/109989389_VerticalFormFillSealMachine_DOC_V1_0_en.pdf

Siemens, "Automation of Form, Fill and Seal machines with SIMATIC S7-1500T".
https://cache.industry.siemens.com/dl/files/904/109770904/att_1083509/v1/LFFS_SIMATIC_V1_0_en.pdf

## Authority
Constructeur / documentation technique industrielle.

## Usage RAG
Priorité élevée pour les questions générales concernant VFFS. Pour une machine client, préférer en priorité le manuel OEM et les documents internes de la machine.
