# Rapport TP Jour 4 — DAST, IAST et performance du pipeline

Nom(s) : DUBOIS Rémy, MEDJOU TALLA Audrey, LIAQAT Eman  
Dépôt : https://github.com/ReDxOps/vincitasks  

---

## Étape 1 — DAST avec OWASP ZAP

- [`zap-rules.tsv`](zap-rules.tsv) et [`.github/workflows/dast.yml`](.github/workflows/dast.yml) ajoutés (déclenchement après `CD` réussi ou via `workflow_dispatch`, scan `zap-baseline.py`, archivage des rapports HTML/JSON).

### Décisions sur les alertes ZAP (run `50374767870`)

| ID | Alerte | Décision | Justification (PSSI) |
| --- | --- | --- | --- |
| `10021` | *X-Content-Type-Options Header Missing* | `FAIL` | Bloquant : empêche le navigateur de deviner le type MIME des réponses (règle PSSI R9). |
| `10038` | *Content Security Policy (CSP) Header Not Set* | `WARN` | Avertissement : limite les risques XSS, non bloquant au départ pour une API JSON. |
| `10063` | *Permissions Policy Header Not Set* | `WARN` | Avertissement : bloque l'accès aux capteurs/API navigateur inutiles pour une API. |
| `90004` | *Cross-Origin-Resource-Policy Header Missing* | `WARN` | Avertissement : empêche le chargement cross-origin des réponses. |
| `10049` | *Storable and Cacheable Content* | `IGNORE` | Ignoré : normal sur les 404/routes publiques, géré via `Cache-Control: no-store`. |

![Résultat du scan ZAP avant correction des en-têtes](captures/dast-fail-entetes.png)

---

## Étape 2 — Corriger et protéger

- Ajout d'une fonction `@app.after_request` dans [`app/__init__.py`](app/__init__.py) pour renvoyer : `X-Content-Type-Options: nosniff`, `Content-Security-Policy: default-src 'none'`, `Cache-Control: no-store`, `Permissions-Policy: geolocation=(), microphone=(), camera=()` et `Cross-Origin-Resource-Policy: same-origin`.
- Ajout de [`tests/test_en_tetes.py`](tests/test_en_tetes.py) pour vérifier ces en-têtes sur `/health`, `/tasks`, `/tasks/search?q=test` et `/inexistant` (non-régression du DAST).
- Relance du DAST après merge (run `50376393505`, `1m40s`) : **succès**.

![Résultats verts après correction des en-têtes](captures/resultatsVerts.png)

---

## Étape 3 — IAST pédagogique

### Fonctionnement de `tests/test_iast.py`
Le test remplace `routes.get_db` par `SondeConnexion` pour intercepter chaque appel à `execute()` (le puits SQL). Les requêtes de test envoient un marqueur (`ZZTAINTZZ`) dans les entrées utilisateur. Si ce marqueur apparaît dans le texte SQL au lieu d'être dans les paramètres liés, la donnée a traversé le flux sans paramétrage : une injection est possible.

### Échec sur le code de départ (`4518af6`)
![Échec du test IAST sur le code initial](captures/testCasé.png)

```text
FAILED tests/test_iast.py::test_aucune_entree_utilisateur_dans_le_sql[get-/tasks/search?q=ZZTAINTZZ-None]
E AssertionError: Entrée non paramétrée détectée dans : ["SELECT * FROM tasks WHERE title LIKE '%ZZTAINTZZ%'"]
========================= 1 failed, 2 passed in 0.07s ==========================
```

### Succès sur le code corrigé
```text
tests/test_iast.py ...                                                   [100%]
============================== 3 passed in 0.05s ===============================
```

### Limites du test sur VinciTasks
- **Désérialisation YAML (`yaml.load` sur `/tasks/import`)** : ne passe pas par `execute()`, donc invisible pour la sonde SQL.
- **Contrôle d'accès / logique métier** : des requêtes SQL paramétrées peuvent quand même exposer des données sans authentification.
- **En-têtes HTTP et dépendances** : hors périmètre d'une sonde SQL.

---

## Étape 4 — Performance du pipeline

Optimisations appliquées :
1. `paths-ignore` (`["**.md", "captures/**"]`) sur `ci.yml` et `security.yml`.
2. `concurrency` (`cancel-in-progress: true`) sur `security.yml` et `dast.yml`.
3. `timeout-minutes` sur chaque job (`ci.yml`, `security.yml`, `dast.yml`) et cache Docker `type=gha` sur `dast.yml`.

| Workflow | Durée avant | Optimisation | Durée après |
| --- | --- | --- | --- |
| CI (`ci.yml`) | ~39–43 s | `paths-ignore` + `timeout-minutes: 10` | **0 s** sur docs (`10–14 s`/job hors file runner) |
| Security (`security.yml`) | ~46–54 s | `paths-ignore` + `concurrency` + `timeout-minutes: 10` | **0 s** sur docs (`~54–58 s` sinon) |
| CD (`cd.yml`) | ~58–86 s | Cache Docker GHA déjà en place | ~58–86 s |
| DAST (`dast.yml`) | ~100 s | `concurrency` + `timeout-minutes: 15` + cache Docker GHA | **96 s** (`1m36s`, 1er run avec cache) |

---

## Étape 5 — Indicateurs DORA et SLO

### Indicateurs DORA (7 derniers jours)

| Indicateur | Valeur mesurée |
| --- | --- |
| Fréquence de déploiement | 10 déploiements (1,43 / jour) |
| Délai de mise en production | Médiane 7,6 min |
| Taux d'échec des changements | 18 % (1 rollback) |
| Temps de restauration (rollback) | Médiane 0,6 min |

### Performance de la CI (54 exécutions)

| Indicateur | Valeur mesurée |
| --- | --- |
| Durée médiane / p95 | 0,6 min / 1,0 min |
| Taux de succès | 98 % |
| SLO (95 % des CI < 10 min) | **Respecté** |

### Critique des hypothèses
- **Déploiement = `CD` réussi** : compte aussi les merges de docs ou de CI qui ne livrent pas de nouvelle version en prod.
- **Échec = `CD` en échec ou `rollback.yml`** : un échec avant la prod (recette) n'est pas un incident en prod, et un correctif sans rollback n'est pas compté.
- **Délai (`headSha` → fin `CD`)** : ignore le temps de dev, de revue de PR et d'attente d'approbation.
- **Restauration = durée du workflow `rollback.yml`** : ignore le temps de détection et de diagnostic humain.
- **Pour une vraie équipe** : ne compter que les vrais déploiements prod, lier les échecs/MTTR aux incidents de prod réels, et mesurer le délai depuis l'ouverture de la PR ou du ticket.

---

## Étape 6 — Analyse de cause d'un échec

1. **Symptôme** : workflow `DAST` (`dast.yml`), job `dast`, étape `Scan baseline` (run `50374767870`) :  
   `FAIL-NEW: X-Content-Type-Options Header Missing [10021] x 1` (`exit code 1`).

   ![Échec du scan DAST sur les en-têtes manquants](captures/dast-fail-entetes.png)

2. **Composant défaillant** : **Code applicatif** ([`app/__init__.py`](app/__init__.py)).
3. **Cinq pourquoi** :
   1. *Pourquoi le scan DAST a-t-il échoué ?* ZAP a détecté une règle `FAIL` (`10021`) sur `/tasks`.
   2. *Pourquoi cette règle `10021` s'est-elle déclenchée ?* L'en-tête HTTP `X-Content-Type-Options: nosniff` était absent des réponses.
   3. *Pourquoi était-il absent ?* Flask ne l'ajoute pas par défaut et aucun hook `after_request` ne l'injectait.
   4. *Pourquoi n'était-il pas encore implémenté ?* Le durcissement des en-têtes HTTP n'avait pas été prévu lors de l'écriture initiale de l'API.
   5. *Pourquoi ne l'avoir détecté qu'en DAST ?* Les tests unitaires existants ne vérifiaient pas les en-têtes de sécurité des réponses HTTP.
4. **Correction et contrôle ajouté** : ajout de `@app.after_request` dans [`app/__init__.py`](app/__init__.py) (PR #27) et ajout du test de non-régression [`tests/test_en_tetes.py`](tests/test_en_tetes.py) exécuté en CI à chaque PR pour bloquer toute régression avant même le DAST.
