# Boutique Django : CI/CD avec GitHub Actions

Application Django avec PostgreSQL, testée, construite et déployée automatiquement avec Docker et GitHub Actions.

Site en ligne : https://shop.batchcodeia.com/cicd/

## Technologies

- Python 3.12, Django, Gunicorn, WhiteNoise
- PostgreSQL 17
- Docker et Docker Compose
- GitHub Actions et GitHub Container Registry (GHCR)
- Nginx en reverse proxy, avec HTTPS

## Fonctionnement

```text
push sur main -> tests -> construction de l'image (tag = numéro du commit)

release       -> ajout du tag de version (v1.0.2) -> déploiement
```

Un push ne modifie pas la production. Seule une release la met à jour.

| Fichier | Rôle | Déclencheur |
|---|---|---|
| `test.yml` | Lance les tests avec PostgreSQL | Push |
| `construction.yaml` | Construit l'image et l'envoie sur GHCR | Tests terminés avec succès |
| `release.yaml` | Ajoute le numéro de version à l'image | Release publiée |
| `deploie.yaml` | Déploie la version sur le serveur | Workflow de release réussi |

Ces fichiers se trouvent dans `.github/workflows/`.

## Installation en local

Prérequis : Python 3.12, Git et Docker Desktop.

```powershell
git clone https://github.com/votre-compte/votre-depot.git
cd votre-depot
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Créer un fichier `.env` à côté de `manage.py` :

```env
SECRET_KEY=une-cle-pour-le-developpement
DEBUG=1
ALLOWED_HOSTS=localhost,127.0.0.1
DB_NAME=boutique
DB_USER=tester
DB_PASSWORD=le-mot-de-passe-du-compose-local
DB_HOST=localhost
```

Lancer la base, puis l'application :

```powershell
docker compose up -d db
python manage.py migrate
python manage.py runserver 8080
```

Ouvrir ensuite http://localhost:8080.

## Tests

La base doit être lancée.

```powershell
python manage.py test
```

## Variables d'environnement

| Variable | Rôle |
|---|---|
| `SECRET_KEY` | Clé secrète de Django |
| `DEBUG` | `1` en local, `0` en production |
| `ALLOWED_HOSTS` | Domaines autorisés, séparés par des virgules |
| `CSRF_TRUSTED_ORIGINS` | Origines autorisées, avec `https://` |
| `FORCE_SCRIPT_NAME` | Préfixe de l'URL, `/cicd` en production |
| `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST` | Connexion de Django à la base |
| `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` | Création de la base PostgreSQL |

Les valeurs `DB_NAME`, `DB_USER` et `DB_PASSWORD` doivent être identiques à `POSTGRES_DB`, `POSTGRES_USER` et `POSTGRES_PASSWORD`.

Le fichier `.env` ne doit jamais être envoyé sur GitHub.

## Secrets GitHub

À créer dans Settings > Secrets and variables > Actions :

| Secret | Contenu |
|---|---|
| `SERVER_HOST` | Adresse du serveur |
| `SERVER_USER` | Utilisateur SSH |
| `SSH_CLE_PRIVATE` | Clé privée réservée au déploiement |

`GITHUB_TOKEN` est créé automatiquement par GitHub.

## Préparation du serveur

À faire une seule fois :

1. Installer Docker et Docker Compose.
2. Ajouter la clé publique de déploiement dans `~/.ssh/authorized_keys`.
3. Créer le fichier `~/mon-projet/.env` :

```env
SECRET_KEY=une-longue-cle-aleatoire
DEBUG=0
ALLOWED_HOSTS=shop.batchcodeia.com,localhost,127.0.0.1
CSRF_TRUSTED_ORIGINS=https://shop.batchcodeia.com
FORCE_SCRIPT_NAME=/cicd
DB_NAME=boutique
DB_USER=tester
DB_PASSWORD=un-mot-de-passe-solide
DB_HOST=db
POSTGRES_DB=boutique
POSTGRES_USER=tester
POSTGRES_PASSWORD=un-mot-de-passe-solide
```

4. Ajouter ce bloc dans la configuration Nginx du domaine :

```nginx
location /cicd/ {
    proxy_pass http://127.0.0.1:8001/;
    proxy_set_header Host $host;
    proxy_set_header X-Forwarded-Proto $scheme;
}
```

5. Vérifier et recharger Nginx :

```bash
sudo nginx -t
sudo systemctl reload nginx
```

Le déploiement copie `compose.prod.yml` sur le serveur sous le nom `compose.yaml`.

## Publier une nouvelle version

1. Envoyer le code :

```bash
git add .
git commit -m "description du changement"
git push
```

2. Attendre que la construction de l'image soit verte dans l'onglet Actions.
3. Publier la release :

```bash
gh release create v1.0.3 --title "Version 1.0.3" --generate-notes
```

4. Vérifier la version sur le serveur avec `docker ps`.

## Revenir à une version précédente

Sur le serveur :

```bash
docker login ghcr.io -u votre-compte
cd ~/mon-projet
export TAG=v1.0.1
docker compose pull web
docker compose up -d
```

Le mot de passe demandé est un jeton GitHub classique avec le seul droit `read:packages`.

Ce retour change le code, mais n'annule pas les migrations de la base.

## Commandes utiles sur le serveur

```bash
# Voir les conteneurs et leur version
docker ps

# Lire les derniers logs de Django
docker logs mon-projet-web-1 --tail 50

# Créer un compte administrateur
docker exec -it mon-projet-web-1 python manage.py createsuperuser
```

Attention : `docker compose down -v` supprime aussi toutes les données de la base.

## Problèmes fréquents

| Erreur | Cause probable |
|---|---|
| `Bad Request (400)` | Domaine absent de `ALLOWED_HOSTS` |
| `CSRF verification failed` | Domaine absent ou mal écrit dans `CSRF_TRUSTED_ORIGINS` |
| `password authentication failed` | Utilisateur ou mot de passe différent entre Django et PostgreSQL |
| `port is already allocated` | Port déjà utilisé par un autre conteneur |
| `invalid reference format` | Variable `TAG` vide |
| `denied` pendant un pull | Connexion à GHCR expirée |

## À venir

- Sauvegarde automatique de la base
- Vérification du site après chaque déploiement