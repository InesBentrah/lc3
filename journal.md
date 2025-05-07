# Journal de suivi du projet

## 22/11/2024, Degorre

[ ] préciser le sujet comme demandé dans l'issue

Comment s'y prendre : il faut isoler *une* problématique spécifique. 
Isoler comment on résout *un* problème bien précis, dans *ce* contexte précis et original (par exemple : "comment trouver un chemin, en sachant qu'on est suivi par un humain aveugle, susceptible de donner des nouvelles instructions à tout moment... ". Est-ce que résoudre ce problème dans ce cas de figure donne lieu à des développments originaux ?).

## 6/12/24, Degorre

Les deux sujets sont intéressants (le 1er semble risqué en terme d'adéquation avec les attendus pédagogiques de PProg, mais les deux on l'air réalisables). 

[ ] choisir sujet entre les deux
[ ] écrire le sujet sous la bonne forme
[ ] justifier l'originalité
[ ] intégrer les liens vers toute la documentation technique pertinente
[ ] commencer le projet (architecture logicielle ?)

Avertissement : si premier sujet, faire un essai de conception de circuit simple pour voir si c'est vraiment de la programmation.

Pour le 2e, définir précisément le périmètre du logiciel.

## 5/2/25, Degorre

Fait :

- Choix : processeur LC3
- Un peu de code Python (découpage d'instructions)
- Contrôle d'état (petit exemple avec horloge et lecture d'instructions)
    -> exemple minimal python avec exécution sur FPGA

À faire :

[ ] merger le vrai projet dans main
[ ] mieux expliquer les objectifs et la méthodologie (notamment rôle de Python vs. description nMigen, expliquer que tout ça va être compilé pour FPGA)
[ ] ajouter critères de réussite (tests, benchmarks, ...)

... et continuer selon jalons (qu'il faut découper plus précisément)

## 9/4/25

Fait :

- ~2/3 des instructions de LC3 déjà implémentées

À faire :

[ ] finir les autres instructions
[ ] finir l'implémentation de l'assembleur en python (-> pourvoir lire de l'assembleur et l'exécuter dans le simulateur, mais aussi lire code binaire déjà assemblé)
[ ] tests
[ ] visualisation (penser à la soutenance)

Bonus :
[ ] pipelines et autres optimisation
[ ] interruptions ?

## 5/5/25 Degorre

Fait :

[X] finir les autres instructions
[X] finir l'implémentation de l'assembleur en python (-> pourvoir lire de l'assembleur et l'exécuter dans le simulateur, mais aussi lire code binaire déjà assemblé)
[X] tests
[X] visualisation (penser à la soutenance)
[x] interruptions ? (en fait : interrompre le simulateur. Il ne s'agissait pas de gérer les interruptions du matériel simulé)

À faire :

[ ] vrais programmes à exécuter dans le simulateur
[ ] observation de la mémoire dans le visualisateur ?
[ ] préparer la soutenance
