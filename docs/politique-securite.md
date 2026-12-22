# Politique de sécurité du pipeline

## Critères bloquants (security/policy.json)
| Constat | Décision |
|---|---|
| Secret détecté (Gitleaks) | Toujours bloquant. Révoquer le secret, puis nettoyer l'historique |
| Critique ou Haute | Bloque la publication |
| Moyenne ou Basse | Signalée, à traiter |
| Rapport obligatoire absent ou illisible | Bloque (fail closed) |

Trivy est lancé avec `--ignore-unfixed` : les vulnérabilités sans correctif ne bloquent pas ; les revoir chaque mois.
pip-audit et Checkov ne fournissant pas de sévérité ici, leurs constats sont traités comme Hauts.

## Délais de correction
Critique : 48 h. Haute : 7 jours. Moyenne : 30 jours. Basse : au fil de l'eau.

## Exceptions et faux positifs (security/exceptions.json)
Chaque exception passe par une pull request relue et porte une justification et une date d'expiration :
```json
[{"tool": "bandit", "id": "B104", "reason": "Écoute limitée au réseau du conteneur", "expires": "2027-03-31"}]
```
Une exception expirée est ignorée. Elle vise une règle entière d'un outil : à limiter au strict nécessaire.

## Mode d'introduction
`"mode": "audit"` alerte sans bloquer sur les vulnérabilités ; `"block"` applique la politique.
Un rapport manquant bloque dans les deux modes. En mode audit, les secrets ne bloquent pas non plus.

## Protection de la chaîne
- Permissions minimales (`contents: read`) ; écriture réservée au job `publish`.
- Actions épinglées par SHA ; dépendances Python de l'application vérifiées par empreinte.
- Runners GitHub hébergés, éphémères. Aucune clé de signature stockée (OIDC + Cosign).
- CODEOWNERS sur le pipeline et la politique.
- Limites : images d'outils épinglées par tag tant que `pin_images.sh` n'a pas été appliqué ;
  outils d'analyse installés par pip sans empreinte.
