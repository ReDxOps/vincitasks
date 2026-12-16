# Rapport de TP – CI/CD M1

Nom(s) : Remy Dubois
Dépôt : https://github.com/ReDxOps/vincitasks

## Jour 1 — Contrôle des changements et intégration continue

### TP 1A — Contrôle des changements

#### Étape 1 — Création du dépôt
- Création du dépôt GitHub et configuration de SSH.
- Configuration de l'environnement via venv.
- Vérification locale avec Pytest et Ruff.

#### Étape 2 — Règles de contribution
- Création du fichier `CODEOWNERS`.
- Création d'un modèle de Pull Request.
- Standardisation du processus de contribution.

#### Étape 3 — Protection de la branche main
- Configuration du ruleset de protection.
- Interdiction des push directs, des push forcés et de la suppression de main.
- Passage obligatoire par une Pull Request.
- Un push direct vers la branche `main` a été tenté afin de vérifier l'efficacité des règles de protection. Le push a été refusé par GitHub.

![Preuve du refus du push direct](captures/refus-push-main.png)

#### Étape 4 — Vérification de la protection
Tentative de push direct vers main. Le refus du push confirme
le bon fonctionnement des règles de protection.

#### Étape 5 — Fonctionnalité priorité
Ajout du champ `priority` avec trois valeurs possibles :
basse, normale et haute. Ajout de tests unitaires et
validation des modifications par une revue de code.

#### Étape 6 — Documentation
Documentation des règles de protection et des résultats
obtenus dans le fichier `RAPPORT.md`.

---

### TP 1B — Premier pipeline CI

#### Étape 7 — Création du workflow CI
Création du fichier `.github/workflows/ci.yml` pour
automatiser l'installation des dépendances, la vérification
du code avec Ruff et les tests avec Pytest.

#### Étape 8 — Observation du pipeline

| Mesure | Résultat |
|---|---|
| Durée totale du job | 10 s |
| Installation des dépendances | 3 s |
| Ruff | Succès |
| Pytest | Succès |

Une erreur d'indentation YAML a été identifiée et corrigée
avec le collaborateur.

#### Étape 9 — Échec volontaire d'un test
Modification du test `test_health` pour provoquer un échec.

- Durée du job : 15 secondes.
- Tests réussis : 8.
- Tests échoués : 1.
- Erreur : `AssertionError: assert 'ok' == 'ko'`.

La modification a ensuite été annulée avec `git revert`.
Cette expérience démontre la capacité du pipeline à détecter
automatiquement les anomalies.

---

### TP 1C — Industrialisation du pipeline

#### Étape 10 — Jobs et matrice Python
- Séparation du pipeline en deux jobs : `lint` et `test`.
- Dépendance entre les jobs avec `needs: lint`.
- Exécution des tests sur Python 3.11 et 3.12.
- Archivage des rapports JUnit XML sous forme d'artefacts.

#### Étape 11 — Cache des dépendances
Activation du cache pip pour réutiliser les packages
précédemment téléchargés et optimiser le temps d'installation.

| Exécution | Lint ruff | Test Python 3.11 | Test Python 3.12
|---|---|---|---|
| Sans cache | 18s | 10s | 22s |
| Avec cache | 16s | 11s | 9s |

#### Étape 12 — Pipeline obligatoire
Configuration des checks obligatoires avant la fusion :

- Lint (Ruff)
- Test (Python 3.11)
- Test (Python 3.12)

Une Pull Request dont les tests échouent ne peut pas
être fusionnée.

![Preuve](captures/testCasé.png)

#### Étape 13 — Badge CI et concurrency
- Ajout d'un badge CI dans le README.
- Annulation automatique des exécutions obsolètes.
- Optimisation de l'utilisation des ressources.

---

### Technologies utilisées

- Git et GitHub
- GitHub Actions
- Python 3.11 et 3.12
- Flask
- Pytest
- Ruff

### Conclusion

Ce TP permet de mettre en place une chaîne d'intégration
continue sécurisée, automatisée et optimisée, garantissant
la qualité du code avant son intégration dans la branche main.


## Jour 2 – Build, versionnement et déploiement continu

### TP 2A — Construire et publier l'image

#### Étape 1 — Écriture du Dockerfile
- Création d'un `Dockerfile` multi-stage basé sur `python:3.12-slim` (installation des dépendances dans `/install` puis copie dans l'image finale).
- Exécution sous l'utilisateur non-root `10001`, serveur `gunicorn` sur le port `8000`, base SQLite dans `/tmp/vincitasks.db`, variable `APP_VERSION` et `HEALTHCHECK` sur `/health`.
- Ajout de `.dockerignore` (`.git`, `.venv`, `tests`, `*.db`).

#### Étape 2 — Test en local
- Vérification du endpoint `/health` (`{"status":"ok","version":"0.0.1-local"}`) et de l'UID (`uid=10001`).

![Test local du conteneur](<captures/Capture d’écran 2026-12-16 à 13.32.04.png>)

Comparaison des tailles d'images :

| Image de base | Taille (disk) | Taille compressée |
|---|---|---|
| `python:3.12-slim` | 222 MB | 47.6 MB |
| `python:3.12` | 1.64 GB | 411 MB |

![Comparaison des tailles d'images](<captures/Capture d’écran 2026-12-16 à 13.57.38.png>)

#### Étape 3 — Publication de l'image depuis le pipeline
- Création de `.github/workflows/cd.yml` déclenché sur `push` vers `main` et les tags `v*.*.*`.
- Configuration des permissions (`contents: read`, `packages: write`), Buildx, connexion à `ghcr.io`, calcul des tags (`sha`, `semver`), passage de `APP_VERSION` et cache GitHub Actions (`type=gha,mode=max`).
- Fusion via une Pull Request avec passage de la CI.

#### Étape 4 — Première version (`v1.0.0`)
- Création et push du tag `v1.0.0`, publication des tags `1.0.0` et `sha-5a2e819` sur GHCR en visibilité publique.
- Digest de l'image `1.0.0` : `sha256:59cfd7bf0599e12f84196ea13f8661e8d32770f951f8325069fa7fd415df78a8`

Un tag est un alias lisible et mutable qui peut être réaffecté à une nouvelle image au fil du temps (comme `latest` ou `1.0.0`). Un digest (`sha256:...`) est l'empreinte cryptographique immuable d'un manifeste d'image précis, garantissant de déployer exactement le même contenu à chaque fois.

![Package GHCR vincitasks](<captures/Capture d’écran 2026-12-16 à 14.37.20.png>)

## Jour 3 – Sécurité dans le pipeline (secrets, SAST, SCA)

## Jour 4 – DAST, non-régression, performance du pipeline
