# Rapport de TP – CI/CD M1

Nom(s) : Eman Fatima, Remy Dubois, Audrey
Dépôt : https://github.com/eman-fatimaaa/VINCITASKS/tree/feat/priorite-taches

## Jour 1 — Contrôle des changements et intégration continue

### TP 1A — Contrôle des changements

#### Étape 1 — Création du dépôt
- Création du dépôt GitHub et configuration de SSH.
- Configuration de l'environnement Python 3.12.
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

| Exécution | Python 3.11 | Python 3.12 |
|---|---|---|
| Sans cache | 3 s | 6 s |
| Premier passage | À compléter | À compléter |
| Second passage | À compléter | À compléter |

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
- YAML
- JUnit XML

### Conclusion

Ce TP permet de mettre en place une chaîne d'intégration
continue sécurisée, automatisée et optimisée, garantissant
la qualité du code avant son intégration dans la branche main.


## Jour 2 – Build, versionnement et déploiement continu

## Jour 3 – Sécurité dans le pipeline (secrets, SAST, SCA)

## Jour 4 – DAST, non-régression, performance du pipeline
