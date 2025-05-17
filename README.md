## Presentation du projet 

▶ À quel problème répond-t-il ?
1- Comment concevoir et implémenter un processeur LC3 à l'aide d'un outil de génération de circuits comme nMigen, dans le but d'explorer son fonctionnement, ses capacités, et d'analyser les limites inhérentes à l'approche basée sur la génération de circuits ?
2- Comment relaiser un programme semblable à logisim ( en C++) ?


    
▶ Quels sont les objectifs (pincipal, intermédiaires, supplémentaires) ?

1- Principe Objectif : Créer un processeur LC3 complet et fonctionnel en utilisant nMigen.
Principe Intermédiaire : Diviser la conception en modules (chemin de données, unité de contrôle, mémoire) et les tester séparément.
Principe Supplémentaire : Améliorer le design (optimisation, pipeline) et l’étendre (interruptions, périphériques), puis valider sur FPGA.


2- Principal	Créer un simulateur graphique de circuits logiques semblable à Logisim.
Intermédiaires	Interface graphique, composants logiques, moteur de simulation, gestion des projets.
Supplémentaires	Optimisation, extensions avancées, portabilité, fonctionnalités collaboratives.




▶ Testabilité : comment tester si le projet est réussi ? proposer des protocoles de test (de préférence automatiques, CI, . . . )
1/2- On teste sur les instructions à l'aide de langage assembleu.On écrit des programme en langage d'assembleur à l'aide un script qui transferer les programmes en langage binaire puis on les teste dans le processus implémenté . 


▶ Originalité du projet (sujet, méthode, etc.).
Le projet fusionne l'apprentissage théorique de l'architecture LC3 avec sa mise en œuvre pratique sous forme de conception matérielle en utilisant un outil de generation de circuit comme nmigen , qui est une librairie de python 
    

▶ Pourquoi ce n’est pas qu’un collage d’API ? 
Ce n'est pas un "collage d'API" car le projet nécessite de décrire chaque détail du matériel (comme l'ALU, les registres, ou l'unité de contrôle) en partant de zéro. De plus, il offre la possibilité d'ajouter ou de modifier des fonctionnalités, comme un pipeline ou des mécanismes d'interruption, en fonction des besoins.

▶ Calendrier/Jalons : les grandes étapes du projet et des dates (approximatives) pour chacune

Jalons 1  depuis la date de validation à fevrier : 
1-unité de controle :
    fonctionnalité :
                 - Decodage des instructions . Un module prend en entrée l'instruction IR 
                 puis le decode afin de génerer des signaux permettant d'informer les modules responsable à l'étatpe d'execution. 

                 - generation des signaux de controle pour les autres modules : 

                 - Gestion des etats ( fetch decode execute etc): 
                 - support des interruption ( !!!!! ne peut pas implementer sans materiel)
2- Chemin de donnes : (tout ce qui concerne la registre )
    resgistre +PC + IR + NZP : Il existe 8 registres generaux dans 


Test : 
    Sur un benchmark, si à chaque front d'horloge l'état du circuit alterne entre fetch et execute, alors :

    - À chaque fetch, le décodeur lit l'entrée IR fournie par la mémoire principale, puis la décode et génère les signaux en fonction de la famille d'opérations (arithmétique, JUMP, LOAD, STORE).

    - Pour la partie registres, il doit être capable de lire les registres demandés par le circuit et de les fournir en sortie.
    De plus, certaines instructions effectuent des écritures dans les registres. Le module de registres doit écrire dans le registre désigné par l'instruction une donnée fournie en entrée.

    

Jalons 2 : fevrier à mars : 
3- Memoire :
    adresse 16 bits 
    support de lecture/ecriture synchrone





4-unité de chargement :
    fonctionnalité :
        recuperer l'instruction et le stocker dans IR



Test : 
    Pour la partie mémoire , la mémoire  est capable de fournir en sortie le donnée d'une memoire à l'adresse donée en entréee et la memoire est capable d'ecrire une donnée fourni en entrée et l'écrire à l'adresse indiquée. 




jalons 3 : mars à avril 

5- Unité de decodage 
    fonctionnalité : distinguer le type d'instruction 
7- Interface Entree et sortie ( ecran & clavier)  ( !!!! ne peut pas implementer sans materiel)
    support d'insctruction IN & OUT


jalons 4 : avril à mai 

6- Unité de branchement et trap ( Branch and Trap Unit)
   fonctionnalité :
    Verifications des drapeaux NZP
    MAJ du PC en fonction des instructions (BR ,JMP ,TRAP)
    Gestion des adresses pour des traps 
## Pré-requis pour l'utilisation du logiciel
Avant d'utiliser le logiciel, il est nécessaire de préparer l'environnement. Pour cela, exécutez la commande suivante :

./demarrage.sh

Cette commande prépare l’environnement nécessaire au bon fonctionnement du logiciel.

## Lancement du projet

Une fois l’environnement prêt, lancez le projet avec la commande suivante :

./start.sh

## Video 
 https://youtu.be/jWT6HLYRfN0
