# Chantiers — llm-stack-lab

**But.** Savoir administrer une pile Grafana LGTM autour de composants d'inférence IA, et pouvoir le démontrer.

**Règles.**
- Dépôt personnel : aucun code, donnée, secret ou infrastructure d'un employeur ou d'un client.
- Les chantiers « à la main » (modèle « — ») ne se délèguent pas : c'est là que la compétence s'acquiert.
- Un chantier est ✅ quand son critère est constaté, pas quand le code est écrit.

## 1. Table d'avancement

| Chantier | Bilan | Description | Modèle | Effort | Dépend de | État |
|----------|-------|-------------|--------|--------|-----------|------|
| **A** | §3 | **Découverte (étape 1)** : `make explore`, retrouver une même requête en métriques, journaux et trace. À la main. | — | — | — | 🔲 |
| **B** | §4 | **Pile séparée (étape 2)** : `make up`, `make smoke`, puis navigation journal ↔ trace dans Grafana. À la main. | — | — | A | 🔲 |
| **C** | §5 | **Tableau de bord** : latence par étape, erreurs, tokens, santé des composants ; JSON versionné. À la main. | — | — | B | 🔲 |
| **D** | §6 | **Trois alertes** utiles, provisionnées par fichier et déclenchées pour de vrai. À la main. | — | — | C | 🔲 |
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

**Critère :** expliquer sans notes à quoi sert chacun des trois signaux, sur cette requête précise.

**Bilan :**

## 4. Chantier B — Pile séparée

1. `make down && make up && make smoke`
2. Dans Grafana, tester les trois sources de données, puis les liens journal → trace et trace → journaux.
3. Suivre une ligne de journal dans l'interface d'Alloy (port 12345).
4. `make down && make up` : vérifier que les anciennes traces sont toujours là.

**Non vérifié à la livraison du squelette :** Grafana lui-même (provisioning, liens entre signaux) et
les vrais modèles Ollama. À confirmer ici.

**Critère :** `make smoke` vert, les deux liens fonctionnent, les données survivent au redémarrage.

**Bilan :**

## 5. Chantier C — Tableau de bord

Partir des questions, pas des graphiques : « est-ce lent ? », « où ? », « est-ce que ça échoue ? ».
Construire dans l'interface, exporter le JSON dans `config/grafana/dashboards/`, redémarrer, vérifier.

**Critère :** expliquer chaque requête PromQL ; le tableau revient seul après `make destroy && make up`.

**Bilan :**

## 6. Chantier D — Alertes

Candidates : taux d'échec de `rag_answers_total`, p95 de `generate`, composant avec `up == 0`.
Lire d'abord le piège décrit dans `docs/metriques.md`. Fichiers dans `config/grafana/provisioning/alerting/`.

**Critère :** chaque alerte a été déclenchée, puis est revenue à la normale. Heures notées au bilan.

**Bilan :**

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
