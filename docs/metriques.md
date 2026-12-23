# Métriques réellement émises

Relevées dans Mimir après quelques requêtes. Pour actualiser : Grafana > Explore > Mimir.

| Métrique | Source | Répond à |
|---|---|---|
| `rag_stage_duration_seconds_*` (`stage`, `outcome`) | rag-api | Quelle étape est lente : `embed`, `search` ou `generate` ? |
| `rag_answers_total` (`outcome`, `stage`, `model`) | rag-api | Combien d'échecs, et à quelle étape ? |
| `gen_ai_client_operation_duration_seconds_*` | LiteLLM | Latence vue par la passerelle |
| `gen_ai_client_token_usage_*` | LiteLLM | Consommation de tokens |
| `http_server_request_duration_seconds_*` | LiteLLM | Trafic HTTP entrant |
| `up` (`job`) | Alloy | Un composant de la plateforme a-t-il disparu ? |

Pour comprendre une requête, écris-la d'abord dans Explore :

```promql
histogram_quantile(0.95, sum by (le, stage) (rate(rag_stage_duration_seconds_bucket[5m])))
```

**Piège :** un compteur n'existe pas avant son premier incrément. Si la toute première erreur crée la
série, `rate()` ne la voit pas. À prendre en compte dans l'alerte du chantier D.

**Absent :** Ollama n'expose rien ici. Son arrêt se voit par les erreurs de `rag_answers_total`.
