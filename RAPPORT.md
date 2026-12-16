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
Configuration du ruleset sur `main` :
- **Require a pull request before merging** (1 approbation obligatoire, revue par le binôme `@eman-fatimaaa`) : évite les modifications directes sans relecture.
- **Require review from Code Owners** : garantit la validation des propriétaires désignés sur les fichiers sensibles (comme `.github/workflows/`).
- **Restrict deletions** : empêche la suppression accidentelle de la branche principale.
- **Block force pushes** : évite la réécriture ou la perte de l'historique sur `main`.
- **Dismiss stale pull request approvals when new commits are pushed** : garantit que la validation porte bien sur le dernier code poussé.
- **Require conversation resolution before merging** : assure que toutes les remarques de revue ont été traitées avant la fusion.
- **Bypass list vide** : personne ne peut contourner ces règles.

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
Avoir un retour en 15 secondes permet de détecter une erreur tout de suite, avant de passer à autre chose, sans bloquer le reste de l'équipe sur des PR cassées.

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

| Exécution (`pip install`) | Lint ruff | Test Python 3.11 | Test Python 3.12 |
|---|---|---|---|
| Sans cache | 3s | 4s | 3s |
| Avec cache (1er passage, cache miss) | 3s | 3s | 4s |
| Avec cache (2e passage, cache hit) | 5s | 4s | 4s |

Les durées de `pip install` bougent très peu (entre 3s et 5s) car `requirements-dev.txt` contient peu de dépendances : le gain du cache est négligeable sur un petit projet par rapport au temps de restauration et de sauvegarde du cache. Sur un projet avec plus de paquets, l'écart serait beaucoup plus net.

![Résultats CI au vert](captures/resultatsVerts.png)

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

---

### TP 2B — Déploiement continu en recette et en production

#### Étape 5 — Création des environnements
- `recette` : aucune règle de blocage, branches/tags autorisés `main` et `v*`.
- `production` : `Required reviewers` (`@eman-fatimaaa`), `Prevent self-review` activé, branches/tags autorisés `main` et `v*`.

![Configuration environnement recette](<captures/Capture d’écran 2026-12-16 à 14.42.35.png>)
![Configuration environnement production](<captures/Capture d’écran 2026-12-16 à 14.46.50.png>)

#### Étape 6 — Jobs de déploiement
- Ajout de `.gitattributes` (`*.sh text eol=lf`), `scripts/deploy.sh` et `scripts/smoke-test.sh`.
- Exposition des outputs `version` et `reference` (par digest) dans le job `image`.
- Ajout des jobs `deploy-recette` et `deploy-production` (déploiement par digest, smoke test, résumé dans `$GITHUB_STEP_SUMMARY`).

#### Étape 7 — Déroulement du processus complet
- Fusion de la PR #3 sur `main` : exécution de `image`, déploiement automatique en `recette`, puis mise en attente d'approbation pour `production`.
- Approbation par le binôme et exécution du déploiement en `production`.

![Attente d'approbation en production](<captures/Capture d’écran 2026-12-16 à 15.51.27.png>)
![Résumé du déploiement en production](<captures/Capture d’écran 2026-12-16 à 15.55.52.png>)

---

### TP 2C — Release versionnée et retour arrière

#### Étape 8 — Release automatique (`v1.1.0`)
- Ajout du job `release` dans `.github/workflows/cd.yml` (`needs: deploy-production`, `if: startsWith(github.ref, 'refs/tags/v')`, `contents: write`) avec `gh release create --generate-notes --verify-tag`.
- Publication de `v1.1.0` : il s'agit d'un incrément **mineur** (SemVer) car le champ `priority` ajoute une nouvelle fonctionnalité rétrocompatible, sans casser l'existant.

![Release GitHub v1.1.0](<captures/Capture d’écran 2026-12-16 à 16.48.34.png>)

#### Étape 9 — Workflow de retour arrière
- Création de `.github/workflows/rollback.yml` (`workflow_dispatch` avec l'entrée obligatoire `version`, environnement `production`).
- Pull de `ghcr.io/<depot>:<version>` avec échec explicite si l'image n'existe pas, déploiement et smoke test.

#### Étape 10 — Exercice d'incident (`1.1.0` → `1.0.0`)
- Heure de décision : `20:05` → Test de fumée réussi : `20:06`.
- **Temps de restauration mesuré : 1 minute** (les étapes les plus longues étant la validation manuelle post-incident et le `docker pull`).
- Pistes pour le réduire :
  1. **Rollback automatique** si le smoke test échoue lors du déploiement, afin d'éviter l'attente d'approbation manuelle.
  2. **Pré-téléchargement de l'image précédente** (`docker pull` en avance sur la cible) pour supprimer le temps de transfert réseau lors de la restauration.

## Jour 3 – Sécurité dans le pipeline (secrets, SAST, SCA)

## Jour 4 – DAST, non-régression, performance du pipeline
