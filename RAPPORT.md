# Rapport de TP – CI/CD M1

Nom(s) : Eman Fatima, Remy Dubois, Audrey
Dépôt : https://github.com/eman-fatimaaa/VINCITASKS/tree/feat/priorite-taches

## Jour 1 — Contrôle des changements et intégration continue

### TP 1A — Protection de la branche main

#### Règles de protection activées

| Règle | Justification |
|---|---|
| Restrict deletions | Empêche la suppression accidentelle de la branche principale. |
| Block force pushes | Protège l'intégrité de l'historique Git. |
| Require a pull request before merging | Garantit que les modifications passent par une Pull Request avant leur intégration. |
| Dismiss stale approvals | Évite qu'une approbation reste valide après de nouvelles modifications du code. |
| Require conversation resolution | Garantit que tous les commentaires sont traités avant la fusion. |
| Bypass list vide | Empêche le contournement des règles de protection. |

#### Vérification de la protection

Un push direct vers la branche `main` a été tenté afin de vérifier l'efficacité des règles de protection. Le push a été refusé par GitHub.

![Preuve du refus du push direct](captures/refus-push-main.png)

#### Ajout de la priorité des tâches

Le champ `priority` a été ajouté avec trois valeurs possibles : `basse`, `normale` et `haute`. La valeur par défaut est `normale`.

Deux tests permettent de vérifier la priorité par défaut et le rejet d'une priorité invalide.


## Jour 1 – Contrôle des changements et premier pipeline
- Règles de protection choisies et justification :
- Preuve du refus de push direct (capture) :
- Durée du pipeline avant / après cache :
- Difficultés rencontrées :

## Jour 2 – Build, versionnement et déploiement continu

## Jour 3 – Sécurité dans le pipeline (secrets, SAST, SCA)

## Jour 4 – DAST, non-régression, performance du pipeline
