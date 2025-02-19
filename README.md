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
1/2- On teste sur les instructions à l'aide de langage assembleur


▶ Originalité du projet (sujet, méthode, etc.).
Le projet fusionne l'apprentissage théorique de l'architecture LC3 avec sa mise en œuvre pratique sous forme de conception matérielle en utilisant un outil de generation de circuit comme nmigen
    

▶ Pourquoi ce n’est pas qu’un collage d’API ? 
Ce n'est pas un "collage d'API" car le projet nécessite de décrire chaque détail du matériel (comme l'ALU, les registres, ou l'unité de contrôle) en partant de zéro. De plus, il offre la possibilité d'ajouter ou de modifier des fonctionnalités, comme un pipeline ou des mécanismes d'interruption, en fonction des besoins.

▶ Calendrier/Jalons : les grandes étapes du projet et des dates (approximatives) pour chacune

Jalons 1  depuis la date de validation à fevrier : 
1-unité de controle :
    fonctionnalité :
                 - Decodage des instructions
                 - generation des signaux de controle pour les autres modules
                 - Gestion des etats ( fetch decode execute etc)
                 - support des interruption 
2- Chemin de donnes : (tout ce qui concerne la registre )
    resgistre +PC + IR + NZP


    

Jalons 2 : fevrier à mars : 
3- Memoire :
    adresse 16 bits 
    support de lecture/ecriture synchrone

4-unité de chargement :
    fonctionnalité :
        recuperer l'instruction et le stocker dans IR



jalons 3 : mars à avril 

5- Unité de decodage 
    fonctionnalité : distinguer le type d'instruction 
7- Interface Entree et sortie ( ecran & clavier)
    support d'insctruction IN & OUT


jalons 4 : avril à mai 

6- Unité de branchement et trap ( Branch and Trap Unit)
   fonctionnalité :
    Verifications des drapeaux NZP
    MAJ du PC en fonction des instructions (BR ,JMP ,TRAP)
    Gestion des adresses pour des traps 

    