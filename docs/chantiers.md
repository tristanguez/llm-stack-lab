# Chantiers — llm-stack-lab

**But.** Savoir administrer une pile Grafana LGTM autour de composants d'inférence IA, et pouvoir le démontrer.

**Règles.**
- Dépôt personnel : aucun code, donnée, secret ou infrastructure d'un employeur ou d'un client.
- Les chantiers « à la main » (modèle « — ») ne se délèguent pas : c'est là que la compétence s'acquiert.
- Un chantier est ✅ quand son critère est constaté, pas quand le code est écrit.

## 1. Table d'avancement

| Chantier | Bilan | Description | Modèle | Effort | Dépend de | État |
|----------|-------|-------------|--------|--------|-----------|------|
| **A** | §3 | **Découverte (étape 1)** : `make explore`, retrouver une même requête en métriques, journaux et trace. À la main. | — | — | — | ✅ 2026-12-25 |
| **B** | §4 | **Pile séparée (étape 2)** : `make up`, `make smoke`, puis navigation journal ↔ trace dans Grafana. À la main. | — | — | A | ✅ 2026-12-25 |
| **C** | §5 | **Tableau de bord** : latence par étape, erreurs, tokens, santé des composants ; JSON versionné. À la main. | — | — | B | ✅ 2026-12-25 |
| **D** | §6 | **Trois alertes** utiles, provisionnées par fichier et déclenchées pour de vrai. À la main. | — | — | C | ✅ 2026-12-27 |
| **I** | §7 | **Publication** : relecture des secrets, licence, captures d'écran, dépôt GitHub public. | Sonnet | low | D | 🔲 |
| **E** | §8 | **Pannes et runbooks** : provoquer, détecter, diagnostiquer, réparer, rédiger. À la main. | — | — | D | 🔲 |
| **F** | §9 | **Banc d'essai** reproductible `chat` contre `chat-small`. | Opus | medium | B | 🔲 |
| **G** | §10 | **CI** : installer la pile et passer `make smoke` avec `tests/fake_ollama.py`. | Sonnet | medium | B | 🔲 |
| **H** | §11 | **Sauvegarde, mise à jour, retour arrière**, exécutés et vérifiés. | Opus | medium | G | 🔲 |

## 2. Ordre recommandé

1. **A**, puis
2. **B**, puis
3. **C**, puis
4. **D**, puis
5. **I**
6. **E**
7. **F**
8. **G**
9. **H**

## 3. Chantier A — Découverte

1. `make env && make models && make explore && make ingest`
2. Poser cinq questions avec `make ask`, noter un `trace_id`.
3. Dans Explore, retrouver cette requête dans Tempo, puis ses journaux dans Loki.

** Raccourcis :**

1. La trace

[Ouvrir tes questions dans Tempo] (http://localhost:3000/explore?schemaVersion=1&panes=%7B%22v1m%22%3A%7B%22datasource%22%3A%22tempo%22%2C%22queries%22%3A%5B%7B%22refId%22%3A%22A%22%2C%22datasource%22%3A%7B%22type%22%3A%22tempo%22%2C%22uid%22%3A%22tempo%22%7D%2C%22queryType%22%3A%22traceql%22%2C%22query%22%3A%22%7Bresource.service.name%3D%5C%22rag-api%5C%22+%26%26+name%3D%5C%22POST+%2Fask%5C%22%7D%22%2C%22limit%22%3A20%2C%22tableType%22%3A%22traces%22%7D%5D%2C%22range%22%3A%7B%22from%22%3A%22now-6h%22%2C%22to%22%3A%22now%22%7D%2C%22compact%22%3Afalse%7D%7D&orgId=1)

Tu devrais voir un tableau, avec une ligne par question posée.
Clique sur l'identifiant bleu de la première ligne.
Des barres horizontales s'affichent : chaque barre est une étape, et sa longueur est sa durée.
Cherche la plus longue parmi rag.embed, rag.search et rag.generate.
2. Le journal

[Ouvrir les journaux dans Loki] (http://localhost:3000/explore?schemaVersion=1&panes=%7B%22rie%22:%7B%22datasource%22:%22loki%22,%22queries%22:%5B%7B%22refId%22:%22A%22,%22datasource%22:%7B%22type%22:%22loki%22,%22uid%22:%22loki%22%7D,%22expr%22:%22%7Bservice_name%3D%5C%22rag-api%5C%22%7D%20%7C%3D%20%5C%22ask%20answered%5C%22%22,%22queryType%22:%22range%22,%22editorMode%22:%22code%22,%22direction%22:%22backward%22%7D%5D,%22range%22:%7B%22from%22:%22now-6h%22,%22to%22:%22now%22%7D,%22panelsState%22:%7B%22logs%22:%7B%22sortOrder%22:%22Descending%22,%22visualisationType%22:%22logs%22,%22displayedFields%22:%5B%22___LOG_LINE_BODY___%22,%22___OTEL_LOG_ATTRIBUTES___%22%5D%7D%7D,%22compact%22:false%7D%7D&orgId=1)

Clique sur une ligne ask answered pour la déplier. Tu y verras le modèle, le nombre de tokens et un trace_id. Un lien « Trace » devrait te ramener à la trace correspondante.

3. La métrique

[Ouvrir la durée moyenne par étape] (http://localhost:3000/explore?schemaVersion=1&panes=%7B%22gyb%22%3A%7B%22datasource%22%3A%22prometheus%22%2C%22queries%22%3A%5B%7B%22refId%22%3A%22A%22%2C%22datasource%22%3A%7B%22type%22%3A%22prometheus%22%2C%22uid%22%3A%22prometheus%22%7D%2C%22expr%22%3A%22rag_stage_duration_seconds_sum+%2F+rag_stage_duration_seconds_count%22%2C%22range%22%3Atrue%2C%22instant%22%3Atrue%7D%5D%2C%22range%22%3A%7B%22from%22%3A%22now-6h%22%2C%22to%22%3A%22now%22%7D%2C%22compact%22%3Afalse%7D%7D&orgId=1)

On devrait voir une courbe par étape. Celle du haut est la plus lente en moyenne.

Pour y retourner sans les liens

Menu de gauche → Explore (icône de boussole) → la liste déroulante en haut choisit la source : Tempo, Loki ou Prometheus.
Écrire la requête en dessous, puis Run query. Ces trois écrans suffisent pour le chantier A.

**Critère :** expliquer sans notes à quoi sert chacun des trois signaux, sur cette requête précise.

**Bilan (2026-12-25) :**

*Fait.* Une même requête retrouvée dans Tempo (trace), Loki (journal, par `trace_id`)
et Prometheus (durée moyenne par étape).

*Observé sur une requête de 10,21 s.*
- `rag.generate` : 9,16 s, environ 90 % du total. `rag.embed` : 1,01 s. `rag.search` : 17 ms.
- LiteLLM ajoute environ 40 ms ; optimiser Qdrant n'apporterait rien ici.
- 441 tokens : 409 lus (consigne, extraits du corpus, question) et 32 écrits.

*Diagnostic : première réponse lente.*
- Symptôme : 32 tokens écrits en 9,11 s, soit environ 3,5 tokens/s.
- Hypothèses : réponse trop longue, ou modèle déchargé de la mémoire.
- Test : même question posée deux fois de suite, 10,38 s puis 1,32 s.
- Cause : Ollama décharge le modèle après une période d'inactivité.
- Décision : ne rien changer pour l'instant (compromis latence / mémoire).
  À prendre en compte dans le seuil d'alerte du chantier D.

*Panne rencontrée.* `docker pull ghcr.io/berriai/litellm:1.115.0` refusé (`denied`), même
sans identifiants ; cause non trouvée. Contournement : LiteLLM 1.114.2 construit
localement, dépendances vérifiées par hash.
(D'autant qu'il y a eu un problème de sécurité dans un  passé récent sur ce sujet)

*Métrique.* La moyenne depuis le démarrage est presque inutile : plate sans trafic, elle mélange
démarrages à froid et requêtes rapides. Une fenêtre glissante (`rate(...[5m])`) est plus parlante.

*Ce qui m'a surpris.* Beaucoup moins de tokens en sortie (32) qu'en entrée (409), je m'attendais à l'inverse.
Mais... c'est logique, car les 409 incluent la consigne au système et, moins évident, la sortie de Qdrant
est en _entrée du système_.
QdRant est la base vectorielle utilisée pour faire des recherches RAG, à l'instar de LanceDB ou de Azure AI Search.
Pour voir/explorer un peu QdRant, utiliser ce lien [dashboard] (http://localhost:6333/dashboard#/collections)

*Limites.* Le corpus ne contient que 3 extraits et `top_k` vaut 3 : la recherche renvoie
tout le corpus et ne trie rien. Rien n'est conservé à l'étape 1.

## 4. Chantier B — Pile séparée

1. `make down && make up && make smoke`
2. Dans Grafana, tester les trois sources de données, puis les liens journal → trace et trace → journaux.
3. Suivre une ligne de journal dans l'interface d'Alloy (port 12345).
4. `make down && make up` : vérifier que les anciennes traces sont toujours là.

**Non vérifié à la livraison du squelette :** Grafana lui-même (provisioning, liens entre signaux) et
les vrais modèles Ollama. À confirmer ici.

**Critère :** `make smoke` vert, les deux liens fonctionnent, les données survivent au redémarrage.

**Bilan (2026-12-25) :**

*Fait.* Pile séparée démarrée avec les images officielles et les vrais modèles Ollama.
`make smoke` : 5 contrôles sur 5.

*Vérifié.*
- Liens journal → trace et trace → journal dans Grafana.
- Persistance : trace et journal d'une requête antérieure retrouvés après
  `make down && make up`.

*Observé.*
- Les journaux arrivent en dernier (39 s, contre 1 s pour la trace). Cause probable, non
  vérifiée : Alloy ne cherche les nouveaux conteneurs qu'à intervalles réguliers.
- « Healthy » ne prouve pas grand-chose : 5 conteneurs sur 8 n'ont pas de test de santé.
  `make smoke` vérifie que les données circulent réellement.

*Limites.* Sauvegarde et restauration non testées (chantier H) : les données survivent à un
redémarrage, pas à `make destroy` ni à la perte du disque.

## 5. Chantier C — Tableau de bord

Partir des questions, pas des graphiques : « est-ce lent ? », « où ? », « est-ce que ça échoue ? ».
Construire dans l'interface, exporter le JSON dans `config/grafana/dashboards/`, redémarrer, vérifier.

**Critère :** expliquer chaque requête PromQL ; le tableau revient seul après `make destroy && make up`.

**Bilan :**

*Pannes invisibles.* Trois raisons successives de ne rien voir : Ollama relancé par son
application parente ; plus de trafic pour révéler l'erreur ; 0/0 = NaN affiché en vert.
Règles : vérifier que la panne existe, et distinguer « 0 erreur » de « aucune donnée ».

## 6. Chantier D — Alertes

Candidates : taux d'échec de `rag_answers_total`, p95 de `generate`, composant avec `up == 0`.
Lire d'abord le piège décrit dans `docs/metriques.md`. Fichiers dans `config/grafana/provisioning/alerting/`.

**Critère :** chaque alerte a été déclenchée, puis est revenue à la normale. Heures notées au bilan.

**Bilan (2026-12-27) :**

*Fait.* Trois alertes versionnées en YAML, revenues seules après `make destroy && make up`.

| Alerte | Déclenchée par | Résultat |
|---|---|---|
| Trop d'échecs (> 5 %, 1 min) | arrêt d'Ollama | Firing, puis Normal |
| Composant arrêté (`up` < 1, 1 min) | arrêt de Qdrant | Firing, puis Normal |
| Réponses lentes (p95 > 5 s, 10 min) | modèle déchargé après chaque question | Pending 10 min, Firing, puis Normal |

*Choix.*
- 10 minutes d'attente sur la lenteur : un démarrage à froid isolé ne doit réveiller personne.
- Absence de données : normale pour le trafic, anormale pour `up`.

*Limites.* Aucun destinataire configuré : les alertes ne sont visibles que dans Grafana.
Ollama n'est pas surveillé directement, seulement par les échecs qu'il provoque.

## 7. Chantier I — Publication

- Chercher les secrets dans tout l'historique git, pas seulement dans les fichiers actuels.
- Choisir une licence. Vérifier celle des modèles utilisés et la mentionner.
- Deux captures : le tableau de bord et une trace complète.

**Critère :** un tiers lance la pile avec le README seul.

**Bilan :**

## 8. Chantier E — Pannes et runbooks

| Panne | Comment | Ce qu'elle apprend |
|---|---|---|
| Modèle arrêté | quitter Ollama | la panne est hors de Docker : aucun conteneur n'est rouge |
| Base vectorielle coupée | `docker compose -f compose.yml -f compose.lgtm.yml stop qdrant` | `/healthz` reste vert alors que le service échoue |
| Collecteur arrêté | même commande avec `alloy` | l'absence de données ne doit pas passer pour « tout va bien » |
| Mauvais secret | changer `LITELLM_MASTER_KEY` pour `rag-api` seulement | distinguer une panne d'une erreur de configuration |

Écrire l'hypothèse **avant** de regarder les tableaux. Une fiche par panne, d'après `docs/runbooks/TEMPLATE.md`.
Décider ensuite s'il faut ajouter une sonde de disponibilité distincte de `/healthz`.

**Critère :** au moins trois runbooks dont le « relevé du test réel » est rempli.

**Bilan :**

## 9. Chantier F — Banc d'essai

- Jeu fixe de 20 questions avec source attendue, versionné dans `bench/`.
- Mesurer par modèle : latence p50 et p95, tokens/s, bonne source retrouvée, erreurs.
- Séparer le premier appel (chargement du modèle) des suivants. Au moins trois répétitions.
- Enregistrer versions, matériel et paramètres avec chaque résultat.

**Critère :** deux exécutions donnent la même conclusion ; une recommandation écrite, avec ses limites.

**Bilan :**

## 10. Chantier G — CI

GitHub Actions : `make env`, `tests/fake_ollama.py`, `make up`, `make ingest`, `make smoke`, journaux
joints en cas d'échec. Sous Linux, `host.docker.internal` est déjà déclaré pour LiteLLM.

**Critère :** vert sur `main`, et rouge quand on casse volontairement la configuration d'Alloy.

**Bilan :**

## 11. Chantier H — Sauvegarde, mise à jour, retour arrière

1. Sauvegarder les volumes Qdrant et Grafana, restaurer dans des volumes vierges, comparer.
2. Mettre à jour un composant, passer `make smoke`, revenir à la version précédente, repasser `make smoke`.
3. Automatiser l'essai en CI.

**Critère :** restauration réellement effectuée, durée et pertes notées.

**Bilan :**
