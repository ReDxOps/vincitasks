# Rapport TP Jour 4 — DAST, IAST et performance du pipeline

Nom(s) : Remy Dubois  
Dépôt : https://github.com/ReDxOps/vincitasks  

---

## Étape 1 — DAST avec OWASP ZAP

### Configuration mise en place
- [`zap-rules.tsv`](zap-rules.tsv) : fichier de règles ZAP (colonnes séparées par de vraies tabulations `\t`).
- [`.github/workflows/dast.yml`](.github/workflows/dast.yml) : déclenché après le workflow `CD` (`workflow_run`, `types: [completed]`) si celui-ci a réussi (`conclusion == 'success'`), ainsi que manuellement (`workflow_dispatch`).
  - Construit l'image Docker locale, démarre le conteneur, attend `/health`, crée une tâche de test via `POST /tasks`, exécute `zap-baseline.py` (`ghcr.io/zaproxy/zaproxy:2.17.1`), puis archive `zap-rapport.html` et `zap-rapport.json` avec `if: always()`.

### Analyse des alertes ZAP (run `50374767870`)

| ID | Alerte ZAP | Décision | Justification (lien PSSI) |
| --- | --- | --- | --- |
| `10021` | *X-Content-Type-Options Header Missing* | `FAIL` | Bloquant : empêche le *MIME sniffing* côté navigateur (règle PSSI R9, durcissement des réponses HTTP). |
| `10038` | *Content Security Policy (CSP) Header Not Set* | `WARN` | Avertissement : limite l'exécution de ressources non autorisées (XSS). À corriger pour une API (`default-src 'none'`), non bloquant au départ pour une API JSON pure. |
| `10063` | *Permissions Policy Header Not Set* | `WARN` | Avertissement : restreint l'accès aux API navigateur sensibles (caméra, micro, géolocalisation). |
| `90004` | *Cross-Origin-Resource-Policy Header Missing* | `WARN` | Avertissement : protège contre l'inclusion de ressources cross-origin (Spectre / fuites). |
| `10049` | *Storable and Cacheable Content* | `IGNORE` | Ignoré : comportement attendu sur les routes publiques ou en 404, complété par `Cache-Control: no-store` sur les réponses applicatives. |

*(Emplacement capture : `zap-rapport.html` archivé dans l'artefact `zap-rapport` du run `50374767870`.)*

---

## Étape 2 — Corriger et protéger

### Corrections applicatives
Ajout d'une fonction `@app.after_request` (`add_security_headers`) dans [`app/__init__.py`](app/__init__.py) pour injecter les en-têtes sur toutes les réponses HTTP :
- `X-Content-Type-Options: nosniff`
- `Content-Security-Policy: default-src 'none'`
- `Cache-Control: no-store`
- `Permissions-Policy: geolocation=(), microphone=(), camera=()`
- `Cross-Origin-Resource-Policy: same-origin`

### Test de non-régression
Ajout de [`tests/test_en_tetes.py`](tests/test_en_tetes.py) : test paramétré vérifiant la présence et la valeur exacte de ces 5 en-têtes sur `/health`, `/tasks`, `/tasks/search?q=test` et `/inexistant` (404).
- Exécution locale : `16 passed` (`pytest`) et `ruff check .` OK.
- Relance du workflow DAST (run `50376393505`, `1m40s`) : **succès (vert)** après fusion de la PR #27.

---

## Étape 3 — IAST pédagogique

### Fonctionnement de `tests/test_iast.py` (≤ 5 lignes)
Pendant les tests fonctionnels, `SondeConnexion` enveloppe la connexion SQLite retournée par `routes.get_db` afin d'instrumenter le puits `execute()`. Les requêtes HTTP injectent un marqueur unique (`ZZTAINTZZ`) dans les entrées utilisateur. Si ce marqueur se retrouve directement dans la chaîne `sql` passée à `execute()` (au lieu d'être isolé dans `params`), la donnée utilisateur a suivi un flux non paramétré jusqu'au puits SQL : une alerte d'injection est levée.

### Preuve d'échec sur le code de départ (`4518af6`)
```text
============================= test session starts ==============================
tests/test_iast.py .F.                                                   [100%]
FAILED tests/test_iast.py::test_aucune_entree_utilisateur_dans_le_sql[get-/tasks/search?q=ZZTAINTZZ-None]
E AssertionError: Entrée non paramétrée détectée dans : ["SELECT * FROM tasks WHERE title LIKE '%ZZTAINTZZ%'"]
========================= 1 failed, 2 passed in 0.07s ==========================
```

### Preuve de succès sur le code corrigé
```text
============================= test session starts ==============================
tests/test_iast.py ...                                                   [100%]
============================== 3 passed in 0.05s ===============================
```

### Limites : quelles failles de VinciTasks ce test ne pourrait-il pas détecter ?
- **Désérialisation YAML non sécurisée (`yaml.load` sur `/tasks/import`)** : le payload ne passe pas par le puits `conn.execute()` mais par le parseur YAML ; la sonde SQL ne le voit pas.
- **Failles de logique métier / contrôle d'accès (IDOR, absence d'authentification)** : les requêtes SQL restent paramétrées, donc légitimes du point de vue syntaxique.
- **En-têtes de sécurité HTTP manquants ou mauvaise configuration serveur** : le test n'inspecte pas les réponses HTTP ni la configuration Flask/Gunicorn.
- **Vulnérabilités dans les dépendances tierces ou l'image Docker** : hors périmètre d'une sonde sur `sqlite3.Connection.execute`.

---

## Étape 4 — Performance du pipeline

### Optimisations appliquées
1. **Filtres `paths-ignore`** sur [`ci.yml`](.github/workflows/ci.yml) et [`security.yml`](.github/workflows/security.yml) (`["**.md", "captures/**"]`) : évite de relancer toute la CI et la sécurité sur des commits purement documentaires.
2. **`concurrency` avec `cancel-in-progress: true`** sur [`security.yml`](.github/workflows/security.yml) et [`dast.yml`](.github/workflows/dast.yml) : annule les exécutions obsolètes lors de pushes successifs.
3. **`timeout-minutes`** sur chaque job (`10` min sur CI/Security, `15` min sur DAST) : évite qu'un job bloqué consomme des minutes de runner indéfiniment.
4. **Cache des couches Docker (`cache-from`/`cache-to: type=gha`)** dans [`dast.yml`](.github/workflows/dast.yml) via `docker/build-push-action`.

### Mesures avant / après

| Workflow | Durée avant | Optimisation appliquée | Durée après |
| --- | --- | --- | --- |
| CI (`ci.yml`) | ~39–43 s | `paths-ignore` + `timeout-minutes: 10` | *À mesurer après merge (0 s sur docs)* |
| Security (`security.yml`) | ~46–54 s | `paths-ignore` + `concurrency` + `timeout-minutes: 10` | *À mesurer après merge (0 s sur docs)* |
| CD (`cd.yml`) | ~58–86 s | Cache Docker GHA déjà actif | ~58–86 s |
| DAST (`dast.yml`) | ~100 s | `concurrency` + `timeout-minutes: 15` + cache Docker GHA | *À mesurer après merge* |

---

## Étape 5 — Indicateurs DORA et SLO

### Sortie de `python scripts/dora.py --jours 7`
```text
=== Indicateurs DORA sur 7 jours ===
Fréquence de déploiement : 10, soit 1.43 par jour
Délai de mise en production : médiane 7.6 min
Taux d'échec des changements : 18 % (1 rollback(s))
Temps de restauration (rollback) : médiane 0.6 min

=== Performance de la CI (54 exécutions) ===
Durée médiane : 0.6 min, p95 : 1.0 min
Taux de succès : 98 %
SLO 95 % des CI < 10 min : respecté
```

### Critique des hypothèses du script
1. **Déploiement = exécution réussie de `CD`** : surestime la fréquence réelle si `CD` tourne sur des merges de documentation/CI ou sans approbation effective en production.
2. **Échec de changement = échec de `CD` ou `rollback.yml`** : un échec de `CD` en recette avant même d'atteindre la production n'est pas un incident en production ; à l'inverse, un bug corrigé par un hotfix avant-arrière sans `rollback.yml` n'est pas compté comme rollback.
3. **Délai de mise en production (`headSha` → fin `CD`)** : ne mesure que le temps entre le dernier commit et la fin du `CD`, ignorant le temps de développement sur la branche, les revues de PR et l'attente d'approbation.
4. **Temps de restauration = durée de `rollback.yml`** : ignore le temps de détection (MTTD), de diagnostic et de décision humaine avant de lancer le rollback.
5. **Pour une vraie équipe** : il faudrait ne compter que les déploiements effectifs en production (tag/environment prod), corréler le CFR et le MTTR avec les incidents réels de production (monitoring/ticketing), et mesurer le *Lead Time* depuis la création du commit initial de la PR ou du ticket.

---

## Étape 6 — Analyse de cause d'un échec (5 pourquoi)

1. **Symptôme** :
   - **Workflow** : `DAST` ([`.github/workflows/dast.yml`](.github/workflows/dast.yml)), **job** : `dast`, **étape** : `Scan baseline` (run `50374767870`).
   - **Message** : `Failed to load config file /zap/wrk/zap-rules.tsv Unexpected number of tokens on line - there should be at least 3, tab separated: 10021   FAIL    (X-Content-Type-Options Header Missing)` (`exit code 3`).
2. **Composant défaillant** : **Configuration** ([`zap-rules.tsv`](zap-rules.tsv)).
3. **Cinq pourquoi** :
   1. *Pourquoi `Scan baseline` a-t-il échoué avec le code 3 ?* Parce que `zap-baseline.py` n'a pas réussi à parser `zap-rules.tsv`.
   2. *Pourquoi `zap-baseline.py` n'a-t-il pas réussi à parser le fichier ?* Parce qu'il n'a trouvé qu'un seul token par ligne au lieu d'au moins 3 tokens séparés par des tabulations.
   3. *Pourquoi n'y avait-il pas de tabulations entre les colonnes ?* Parce que les colonnes étaient séparées par des espaces multiples.
   4. *Pourquoi des espaces ont-ils été utilisés dans un fichier `.tsv` ?* Parce que l'éditeur ou le copier-coller a converti les tabulations en espaces lors de la création du fichier.
   5. *Pourquoi cette erreur n'a-t-elle pas été détectée avant l'exécution sur GitHub Actions ?* Parce qu'aucun contrôle local ni hook de validation de format `.tsv` n'était en place avant le commit.
4. **Correction et contrôle ajouté** :
   - **Correction** : remplacement des espaces par de vraies tabulations (`\t`) dans [`zap-rules.tsv`](zap-rules.tsv) (PR #26), vérifié avec `cat -t`.
   - **Contrôle ajouté** : vérification systématique du format (`cat -t zap-rules.tsv` montrant `^I`) et exécution réelle du workflow DAST en CI ; en complément, ajout d'un hook `pre-commit` ou d'un test vérifiant la présence de `\t` sur chaque ligne non vide de `zap-rules.tsv`.
