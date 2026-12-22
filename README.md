# Chaîne CI/CD sécurisée (DevSecOps) - PFA CIR 2026-2027

Application de démonstration (page web + API Flask + PostgreSQL) livrée par un pipeline GitHub Actions sécurisé.

## Architecture
```mermaid
flowchart LR
  A[Commit + pre-commit] --> T[Tests et lint]
  A --> S[Secrets : Gitleaks]
  A --> C[SAST Bandit/Semgrep, SCA pip-audit/Trivy, IaC Checkov, Hadolint]
  A --> I[Build, scan Trivy, SBOM Syft]
  I --> D[Staging Compose + DAST ZAP]
  T & S & C & D --> G{Quality gate}
  G -- OK sur main --> P[GHCR + signature Cosign + SBOM]
  P --> R[Production : Ansible vérifie la signature]
  G -- KO --> X[Blocage + notification GitHub]
```

## Démarrage sur Mac
Prérequis : Docker Desktop, Git, Python 3.13.
```bash
python3.13 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
pytest -q

export DB_PASSWORD=$(openssl rand -hex 16)   # à conserver : la base le garde
docker build -t devsecops-demo:local .
docker compose -f deploy/compose.yml up -d --wait
open http://localhost:8000
```

## Mise sur GitHub
1. Créer un dépôt vide (public : protections de branche et approbations gratuites).
2. Dans `.github/CODEOWNERS`, mettre ton pseudo.
3. `git init -b main && git add . && git commit -m "Version initiale" && git remote add origin URL && git push -u origin main`
4. Settings > Rules : sur `main`, exiger pull request, revue, statuts `test` et `gate`, commits signés.
   Seul sur le projet, tu ne peux pas approuver ta propre PR : ajouter un relecteur ou ne pas exiger d'approbation.
5. Settings > Environments > `production` : ajouter un relecteur obligatoire.
6. `pip install pre-commit && pre-commit install`
7. `./scripts/pin_images.sh` puis remplacer les tags par les empreintes `@sha256:`.

## Démonstration (commit vulnérable → blocage → correction → déploiement)
1. `./scripts/demo_vulnerable.sh` puis `git push -u origin demo/vulnerable`.
2. Le job `gate` échoue : montrer le tableau dans le résumé du run.
3. Revenir sur `main` (`git checkout main`), pousser un commit : le gate passe, l'image est signée.
4. Déployer : `DB_PASSWORD=... ansible-playbook deploy/ansible/deploy.yml -e image=ghcr.io/USER/REPO@sha256:... -e repo=USER/REPO`
   (`brew install ansible cosign` ; `docker login ghcr.io` si le paquet est privé).

Si GitHub refuse le push à cause du faux jeton, c'est la « push protection » : un contrôle de plus à montrer.

## Contrôles rapides sans Docker
`pip install bandit semgrep pip-audit` puis `./scripts/scan_local.sh`.

Voir [docs/politique-securite.md](docs/politique-securite.md).
