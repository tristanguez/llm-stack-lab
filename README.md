# llm-stack-lab

Une petite pile d'inférence IA locale, conçue pour être **exploitée** : déployée, observée, cassée, réparée.

![Tableau de bord pendant une panne d'Ollama : 85,2 % d'échecs](docs/images/panne-ollama.png)

*Ollama arrêté volontairement : 85,2 % des réponses échouent, alors que tous les composants surveillés restent au vert.*

```
question ──> rag-api ──> LiteLLM ──> Ollama (natif, sur l'hôte)
                │
                └──────> Qdrant

rag-api, LiteLLM ── métriques, traces (OTLP) ──┐
conteneurs ─────── journaux (stdout) ──────────┼──> Alloy ──> Loki / Tempo / Mimir ──> Grafana
plateforme ─────── métriques (scrape) ─────────┘
```

## Démarrer

Prérequis : Docker Desktop (6 Go de mémoire alloués), [Ollama](https://ollama.com) lancé, `make`, `python3`.

```sh
make env        # crée .env avec des secrets générés
make models     # télécharge les modèles (environ 11 Go)

# Étape 1 : découvrir, tout dans un seul conteneur, rien n'est conservé
make explore

# Étape 2 : la vraie pile, composants séparés et stockage persistant
make down && make up

make ingest
make ask Q="À quoi sert un exemplar ?"
make smoke      # étape 2 : prouve que journaux, métriques et traces arrivent
make password   # mot de passe Grafana (utilisateur : admin)
```

Grafana : <http://localhost:3000>. Pipeline Alloy : <http://localhost:12345> (étape 2).

## Choix techniques

| Choix | Raison |
|---|---|
| Ollama hors Docker | Sur Mac, un conteneur n'a pas accès au GPU. |
| Alias `chat`, `chat-small`, `embed` | Changer de modèle se fait dans `.env`, pas dans l'application. |
| `trace_id` en métadonnée structurée | En label, il créerait un flux Loki par requête. |
| Alias réseau `telemetry` | L'application ne change pas entre les étapes 1 et 2. |
| Prompts exclus de la télémétrie | Une trace ne doit pas devenir une fuite de données. |
| Aucune reprise automatique | Les pannes restent visibles tant qu'on les étudie. |
| LiteLLM construit localement, dépendances vérifiées par hash | Des versions de LiteLLM ont été piratées en 2026 ; rien ne doit changer sans décision. |
| Versions épinglées | Une mise à jour est une décision, testée puis réversible. |

## Limites assumées

- Laboratoire sur une seule machine : ni haute disponibilité, ni TLS.
- Stockage sur disque local ; Mimir le réserve lui-même au développement et aux tests.
- Alloy lit le socket Docker, ce qui lui donne un accès large à l'hôte.
- Loki, Tempo et Mimir n'ont pas d'authentification. Leurs ports ne sont pas publiés.

## Documentation

- [Chantiers](docs/chantiers.md) : avancement
- [Métriques](docs/metriques.md) : ce qui est réellement émis
- [Runbooks](docs/runbooks/) : une fiche par panne étudiée

## Licence

Code sous licence [MIT](LICENSE). Les modèles et les logiciels utilisés gardent leur propre licence.
