# Tetr'INT

## Présentation

Tetr'INT est un jeu de Tetris développé dans le cadre du projet informatique de deuxième année à Télécom SudParis.

## Installation et lancement

### Prérequis

- Git
- Docker
- Docker Compose

### Récupération du projet

```bash
git clone https://github.com/VictorCtrlZ/tetris-projet-info.git
cd tetris-projet-info
```

### Configuration

Créer le fichier `.env` à partir de `.env.example` :

```bash
cp .env.example .env
```

### Lancement

```bash
docker compose up -d --build
```

L'application est accessible à l'adresse :

http://localhost:8080

### Arrêt

```bash
docker compose down
```

## Compte administrateur

Administration Django : http://localhost:8080/admin/

## Modèle de données

