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

### TP 3A — Chasse aux secrets et durcissement

#### Étape 1 — Inventaire des secrets

| Fichier et ligne | Règle gitleaks | Vrai secret ou faux positif ? | Justification |
|---|---|---|---|
| `app/config.py:10` | `generic-api-key` | Vrai secret | Clé `STORAGE_SECRET_ACCESS_KEY` en dur |

![Résultat gitleaks](<captures/Capture d’écran 2026-12-17 à 12.01.33.png>)
![Secrets dans app/config.py](<captures/Capture d’écran 2026-12-17 à 12.03.48.png>)

- **Comparaison avec `bandit -r app wsgi.py`** : Bandit remonte `B105` sur `app/config.py:8` (`SECRET_KEY`) et `app/config.py:10` (`STORAGE_SECRET_ACCESS_KEY`), alors que Gitleaks ne détecte que la ligne 10. Gitleaks cherche des formats connus (comme `ghp_...` pour un jeton GitHub) ou des chaînes qui paraissent aléatoires : des valeurs lisibles comme `vinci-super-secret-key-2026` ou `AKIAZ7VINCITASKS0001` passent donc sous son radar, tandis que Bandit repère directement les noms de variables sensibles (`SECRET`, `PASSWORD`, etc.) dans le code Python.

![Alertes Bandit B104 et B105](<captures/Capture d’écran 2026-12-17 à 12.15.37.png>)
![Alertes Bandit B608 et B506](<captures/Capture d’écran 2026-12-17 à 12.15.50.png>)

#### Étape 2 — Procédure de remédiation
En cas de fuite de secrets réels :
1. **Révocation et rotation en priorité** : prévenir les **administrateurs** pour révoquer immédiatement les clés exposées et en générer de nouvelles.
2. **Alerte sécurité** : prévenir le **RSSI** pour évaluer les risques et l'impact de la fuite.
3. **Correction du code** : prévenir les **développeurs** pour externaliser les secrets hors du code (`os.environ.get(...)`) et injecter les nouvelles valeurs via les variables d'environnement.
4. **Vérification d'usage frauduleux** : analyser avec les administrateurs les **logs du stockage** (et journaux d'accès) depuis la date du commit pour détecter toute activité suspecte.
5. **Historique Git** : **ne pas réécrire l'historique Git**. Conserver l'historique est utile pour l'audit et la traçabilité, et une réécriture (`force push`) risque de casser le dépôt partagé. De plus, le code ayant déjà été poussé sur GitHub, le secret est compromis (clones, caches possibles) : seule la révocation protège réellement.

#### Étape 3 — Externalisation des secrets
- Remplacement des valeurs en dur dans `app/config.py` par `os.environ.get(...)`.
- Ajout du secret d'environnement `SECRET_KEY` dans `production` et passage via `-e SECRET_KEY` dans `scripts/deploy.sh`.

![Externalisation dans app/config.py](<captures/Capture d’écran 2026-12-17 à 12.19.13.png>)

#### Étape 4 — Gitleaks en CI et pre-commit
- Ajout du job `secrets` dans `.github/workflows/security.yml` avec `fetch-depth: 0`. Le job échoue encore après retrait des secrets dans `app/config.py` car Gitleaks scanne tout l'historique Git (`4518af6e...`). Création de `.gitleaksignore` avec l'empreinte du secret révoqué.
- Ajout de `.pre-commit-config.yaml` : tentative de commit d'un faux jeton `ghp_` refusée par le hook Gitleaks.
- Activation de **Secret scanning** et **Push protection** sur GitHub.

![Blocage pre-commit](<captures/Capture d’écran 2026-12-17 à 14.12.08.png>)

#### Étape 5 — Durcissement des workflows
- `permissions: {}` par défaut et droits minimaux par job.
- `persist-credentials: false` sur les `actions/checkout`.
- Épinglage des actions par SHA complet avec la version en commentaire.
- Aucune interpolation directe de `${{ github.event... }}` dans les `run:`.

#### Étape 6 — Dependabot
- Ajout de `.github/dependabot.yml` (`github-actions`, `pip`, `docker`, fréquence hebdomadaire).

![PR ouvertes par Dependabot](<captures/Capture d’écran 2026-12-17 à 14.28.43.png>)

---

### TP 3B — Pipeline de sécurité

#### Étape 7 — Pipeline `security.yml`
- Déclencheurs : `push` et `pull_request` sur `main`, `schedule` hebdomadaire (`0 6 * * 1`), `workflow_dispatch`.
- Jobs en parallèle : `secrets` (Gitleaks), `sast` (Semgrep + upload SARIF), `bandit`, `sca` (`pip-audit` + Trivy `fs`), `image` (build + Trivy `image` + SBOM CycloneDX archivé 90 jours).

#### Étape 8 — Contrôles obligatoires et constats
- Ajout de `Secrets (gitleaks)`, `Bandit`, `Sca (pip-audit and trivy)` et `Image and SBOM scan` aux status checks requis de `main`.

![Status checks obligatoires](<captures/Capture d’écran 2026-12-17 à 15.12.09.png>)
![Échec des contrôles sur PR](<captures/Capture d’écran 2026-12-17 à 15.12.59.png>)

Problèmes détectés sur le code actuel (run `50072374913`) :
- **Bandit** :
  - `B104` (Medium) dans `wsgi.py:6` : écoute sur `0.0.0.0`.
  - `B608` (Medium) dans `app/routes.py:68` : construction de requête SQL par concaténation.
  - `B506` (Medium) dans `app/routes.py:76` : utilisation non sécurisée de `yaml.load(..., Loader=yaml.Loader)`.
- **pip-audit** (`requirements.txt`) :
  - `requests 2.31.0` : `PYSEC-2026-1873`, `PYSEC-2026-1872`, `PYSEC-2026-2275` (corrigés en `2.33.0`).
- **Trivy (`image`)** :
  - 11 vulnérabilités `HIGH` dans les paquets Debian de l'image de base (`libc-bin`, `libssl3t64`, `libzstd1`, `login.defs`, `openssl`, `openssl-provider-legacy`, `passwd`).

---

### TP 3C — Remédiation, non-régression et conformité

#### Étape 9 — Correction du code et tests de non-régression
- Ajout de `tests/test_security.py` avec 3 tests ciblant l'injection SQL (`/tasks/search`), le chargement YAML dangereux (`/tasks/import`) et la configuration de `wsgi.py`.
- **Échec constaté avant correction** (`pytest` : `3 failed`, dont exécution de `echo pwned` via YAML et retour de la tâche sur `' OR '1'='1`).
- **Corrections appliquées** dans `app/routes.py` (requête SQL paramétrée, `yaml.safe_load` avec retour `400` sur erreur/type invalide) et `wsgi.py` (`host="127.0.0.1"`, `debug=False`).
- **Succès après correction** : `12 passed` (`pytest`), `All checks passed!` (`ruff`), `No issues identified` (`bandit`).

#### Étape 10 — Mise à jour des dépendances
- Mise à jour de `requirements.txt` (`Flask==3.1.3`, `Werkzeug==3.1.9`, `Jinja2==3.1.6`, `requests==2.33.0`) : `pip-audit -r requirements.txt` ne remonte plus aucune vulnérabilité.
- Ajout de `apt-get update && apt-get upgrade -y` dans `Dockerfile` : le job `Image and SBOM scan` passe au vert sur la PR #15.

#### Étape 11 — Exception Trivy
- Création de `.trivyignore` avec un exemple d'exception commentée conforme à la règle R8 (identifiant, justification, validation RSSI, expiration `exp:2027-01-16` limitée à 30 jours).

#### Étape 12 — Matrice de conformité PSSI

| Règle | Contrôle automatisé | Où dans le pipeline | Preuve produite | Limite ou risque résiduel |
|---|---|---|---|---|
| **R1** (Secrets) | Gitleaks (`fetch-depth: 0`), pre-commit, Secret scanning + Push protection | `security.yml` (`secrets`), local (`.pre-commit-config.yaml`), GitHub Settings | Statut check `Secrets (gitleaks)`, artefact `gitleaks-results.sarif`, `.gitleaksignore` | Les secrets « lisibles » à faible entropie peuvent échapper à Gitleaks ; la révocation reste manuelle. |
| **R2** (Revue & approbation) | Ruleset `main` (PR + 1 approbation + Code Owners), environnement `production` (`Required reviewers` + `Prevent self-review`) | GitHub Ruleset, `cd.yml` (`deploy-production`) | Historique des PR et approbations d'environnement | L'efficacité dépend de la rigueur de relecture du binôme. |
| **R3** (Vulnérabilités High/Critical) | `pip-audit`, Trivy (`fs` et `image`, `ignore-unfixed: true`, `exit-code: '1'`), Dependabot | `security.yml` (`sca`, `image`), `.github/dependabot.yml` | Statut checks `Sca` et `Image and SBOM scan` | Les CVE sans correctif (`unfixed`) ne bloquent pas ; les CVE `MEDIUM`/`LOW` ne sont pas bloquantes. |
| **R4** (Analyse statique ≥ Medium) | Bandit (`--severity-level medium`), Semgrep (`p/python`, `p/owasp-top-ten`) | `security.yml` (`bandit`, `sast`) | Statut check `Bandit`, rapport SARIF Semgrep | Semgrep est configuré en mode rapport (non bloquant) ; les règles ne couvrent pas toute la logique métier. |
| **R5** (Images minimales & non-root) | `Dockerfile` (`python:3.12-slim` + `apt-get upgrade`, `USER 10001`), Trivy `image` | `Dockerfile`, `security.yml` (`image`), `cd.yml` | Digest immuable GHCR, `docker exec id` (`uid=10001`), check `Image and SBOM scan` | La présence de `USER 10001` n'est pas vérifiée automatiquement par un linter Dockerfile (ex. Hadolint). |
| **R6** (SBOM) | Trivy (`format: cyclonedx`) | `security.yml` (`image`) | Artefact `trivy-sbom-report` (`results.sbom.json`) | Produit sur `push`/`pull_request` dans `security.yml`, mais pas rattaché directement aux GitHub Releases de `cd.yml`. |
| **R7** (Moindre privilège & secrets) | `permissions: {}` par défaut, droits par job, `persist-credentials: false`, SHA pinning, secrets d'environnement | Tous les workflows (`.github/workflows/*.yml`), `Settings › Environments` | Fichiers YAML des workflows, logs de déploiement | La rotation des secrets d'environnement reste manuelle. |
| **R8** (Dérogations ≤ 30 j) | `.trivyignore` (format `exp:YYYY-MM-DD`, validation RSSI) | `.trivyignore` | Fichier `.trivyignore` versionné dans Git | Pas de contrôle automatisé bloquant la durée ≤ 30 jours ou l'approbation RSSI dans le fichier. |
| **R9** (Tests dynamiques en recette) | **Non couverte** | — | — | **Proposition** : lancer un scanner dynamique (DAST) sur l'application démarrée en `recette` pour tester a chaud. |
| **R10** (Rétention ≥ 90 j) | `upload-artifact` (`retention-days: 90`), logs GitHub Actions (90 jours par défaut) | `security.yml` (`image`) | Artefact `trivy-sbom-report` conservé 90 jours, historique Actions | Vérifier périodiquement les paramètres de rétention au niveau du dépôt/organisation. |

## Jour 4 – DAST, non-régression, performance du pipeline
