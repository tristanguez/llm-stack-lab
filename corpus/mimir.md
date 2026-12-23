# Mimir : les métriques

Mimir stocke des métriques au format Prometheus et se requête en PromQL. Il reçoit les échantillons par remote write.

Un histogramme permet de calculer un percentile, par exemple la latence sous laquelle passent 95 % des requêtes. Une moyenne cache les requêtes lentes ; un percentile les montre.

Un exemplar est un échantillon qui porte un identifiant de trace. Il permet de passer d'un pic sur un graphique à une requête réelle.
