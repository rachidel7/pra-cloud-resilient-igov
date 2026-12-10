# Architecture Cloud Résiliente avec PRA Automatisé (Groupe 6 — Master IGOV)

**Université Mohammed V de Rabat — Faculté des Sciences**  
**Module :** Cloud Computing (Encadrante : Pr. Sara DIOUANI)  
**Équipe (Groupe 6) :** Rachid EL ABID, Mohcine ESSOUNNI, Omar MRHAR, Amine FJER

## Démarrage rapide
1. Copier `.env.example` vers `.env`
2. Démarrer l'infrastructure : `docker compose up -d --wait`
3. Exécuter une sauvegarde chiffrée : `bash scripts/sauvegarde.sh`
4. Simuler un sinistre (1 à 4) et restaurer : `bash scripts/simulation_sinistre.sh 3 && bash scripts/restauration.sh`
