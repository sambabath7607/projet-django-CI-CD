# Boutique : projet Django

## Lancer en local

    docker compose up --build

Puis ouvrir http://localhost:8000

## Lancer les tests

    docker compose run --build --rm web python manage.py test

## Envoyer sur GitHub

Créer un dépôt vide sur GitHub, puis :

    git init -b main
    git add .
    git commit -m "Premier commit"
    git remote add origin https://github.com/TON-COMPTE/boutique-django.git
    git push -u origin main
