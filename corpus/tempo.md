# Tempo : les traces

Une trace décrit le parcours d'une requête à travers plusieurs services. Elle est composée de spans, qui ont chacun un début, une durée et un parent.

Le contexte de trace passe d'un service à l'autre dans l'en-tête HTTP traceparent. Si un service ne le transmet pas, la trace est coupée en deux.

Une trace répond à la question : où le temps a-t-il été passé pour cette requête précise ?
