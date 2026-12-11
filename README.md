# Architecture Cloud Résiliente avec PRA Automatisé (Groupe 6 — Master IGOV)

**Université Mohammed V de Rabat — Faculté des Sciences**  
**Module :** Cloud Computing (Encadrante : Pr. Sara DIOUANI)  
**Équipe (Groupe 6) :** Rachid EL ABID, Mohcine ESSOUNNI, Omar MRHAR, Amine FJER

---

## Présentation et architecture des services
Ce projet met en œuvre une infrastructure Cloud conteneurisée dotée d'un **Plan de Reprise d'Activité (PRA) automatisé**. L'architecture s'articule autour de quatre services Docker isolés sur deux réseaux (`reseau_frontal` et `reseau_donnees`) :

- **`pra_nginx`** : proxy inverse exposant le portail applicatif sur le port `8080`.
- **`pra_web`** : application web Python / Flask permettant de consulter la base clients, d'ajouter de nouveaux enregistrements et de vérifier la continuité de service après sinistre.
- **`pra_postgres`** : base de données relationnelle PostgreSQL (`igov_prod`).
- **`pra_minio`** : stockage objet compatible S3 conservant les sauvegardes chiffrées (**AES-256**) et leurs empreintes d'intégrité (**SHA-256**) dans `coffre_s3/`.

---

## Démarrage rapide (étape par étape)

### Prérequis
- **Docker** et **Docker Compose** (v2) installés et actifs.
- **Git** et un terminal **Bash** (Linux, macOS ou Windows via WSL).

### 1. Cloner le dépôt et préparer la configuration
Récupérez le code source depuis GitHub et créez le fichier d'environnement `.env` à partir du modèle `.env.example` :
```bash
git clone [https://github.com/rachidel7/pra-cloud-resilient-igov.git](https://github.com/rachidel7/pra-cloud-resilient-igov.git)
cd pra-cloud-resilient-igov
cp .env.example .env
