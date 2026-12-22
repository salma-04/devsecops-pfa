"""Injecte des failles dans l'arbre de travail (utilisé uniquement pour la démonstration)."""
import pathlib
import secrets
import shutil
import string


def replace(path, old, new):
    p = pathlib.Path(path)
    text = p.read_text()
    if old not in text:
        raise SystemExit(f"motif introuvable dans {path}")
    p.write_text(text.replace(old, new, 1))


# 1. Injection SQL
replace("app/main.py", '''LIKE ? ORDER BY name",
                        (f"%{term.lower()[:50]}%",))''', '''LIKE '%" + term.lower() + "%' ORDER BY name")''')
# 2. XSS
replace("app/templates/index.html", "<li>{{ name }}", "<li>{{ name|safe }}")
replace("app/templates/index.html", "</form>", "</form>\n  <p>Recherche : {{ q|safe }}</p>")
# 3. Faux secret, généré au hasard (aucun secret réel, rien de stocké sur main)
token = "ghp_" + "".join(secrets.choice(string.ascii_letters + string.digits) for _ in range(36))
pathlib.Path("app/config.py").write_text(f'GITHUB_TOKEN = "{token}"\n')
# 4. Dépendance vulnérable (urllib3 ancien)
shutil.copy("demo/vulnerable/requirements.txt", "requirements.txt")
# 5. Conteneur exécuté en root
replace("Dockerfile", "USER 10001\n", "")
