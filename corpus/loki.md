# Loki : les journaux

Loki stocke des journaux. Il n'indexe pas leur contenu : il indexe seulement des labels, par exemple le nom du service. Le texte des lignes est compressé dans des blocs appelés chunks.

Un label doit avoir peu de valeurs possibles. Mettre un identifiant de requête en label crée un flux par requête et dégrade fortement les performances. Ces valeurs vont dans les métadonnées structurées.

La rétention est appliquée par le compactor. Définir une durée de rétention sans activer la suppression dans le compactor ne supprime rien.
