# Vehicle E-commerce MCP

Plateforme e-commerce de véhicules avec **intégration MCP** (Model Context Protocol) : un backend FastAPI expose les données véhicules et utilisateurs à un **agent IA** (n8n + Groq), qui automatise la génération et l'envoi par e-mail des PDF de remise aux clients.

![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![MongoDB](https://img.shields.io/badge/MongoDB-47A248?logo=mongodb&logoColor=white)
![n8n](https://img.shields.io/badge/n8n-EA4B71?logo=n8n&logoColor=white)
![MCP](https://img.shields.io/badge/MCP-Model%20Context%20Protocol-black)

---

## Fonctionnalités

- **Serveur MCP (FastAPI)** exposant les données véhicules et utilisateurs stockées dans MongoDB.
- **Agent IA (n8n + Groq / Llama 3.3 70B)** qui interroge le serveur MCP via des outils (tools).
- **Génération automatique** d'une promotion (titre, description, taux de réduction, dates, article, marque, prix, image).
- **Catalogue PDF** généré à partir d'un template HTML (via Browserless).
- **Envoi par e-mail (Gmail)** du PDF de remise à tous les clients.

---

## Architecture

```
Chat (n8n)
   │
   ▼
Promo Agent (Groq LLM + Agent Memory)
   │  ── Tools MCP ──► Serveur MCP FastAPI ──► MongoDB
   │
   ├──► Génération HTML du catalogue ──► HTML → PDF (Browserless) ──┐
   │                                                                 ▼
   └──► Récupération des utilisateurs (role = client) ──────────► Merge ──► Envoi Gmail
```

---

## Technologies

| Composant | Technologie |
|---|---|
| Backend / Serveur MCP | FastAPI (Python) |
| Base de données | MongoDB |
| Orchestration | n8n |
| LLM | Groq : `llama-3.3-70b-versatile` |
| Génération PDF | Browserless (HTML → PDF) |
| E-mail | Gmail OAuth2 |

---

## Outils MCP exposés

Endpoint : `http://127.0.0.1:8002/mcp` (transport **HTTP Streamable**)

| Tool | Description |
|---|---|
| `get_voitures` | Retourne la liste des véhicules disponibles |
| `get_voiture_by_budget` | Retourne les véhicules correspondant à un budget donné |
| `get_users` | Retourne les utilisateurs (sans mot de passe) |

---

## Workflow n8n

Le fichier du workflow se trouve dans `workflows/` (version sans secrets).

| Étape | Rôle |
|---|---|
| **When chat message received** | Point d'entrée : message de l'administrateur (ex. *« fait une remise de 30% pour la voiture Toyota »*) |
| **Promo Agent** | Agent IA qui appelle les tools MCP et retourne un JSON de promotion |
| **Groq LLM** | Modèle de langage |
| **Agent Memory** | Mémoire de conversation (Simple Memory) |
| **MCP Client FastAPI** | Connexion aux tools du serveur MCP |
| **Generate HTML Catalogue** | Construit le HTML du catalogue (prix barré, prix remisé, taux) |
| **HTML to PDF** | Convertit le HTML en PDF |
| **Get Clients MCP** | Appelle `get_users` via MCP, retire le mot de passe et garde les clients (`role = client`) |
| **Merge PDF and Client** | Associe le PDF à chaque client |
| **Send Promo Email** | Envoie l'e-mail avec le PDF en pièce jointe |

### Format JSON généré par l'agent

```json
{
  "titre": "max 50 caractères",
  "description": "max 200 caractères incluant le produit",
  "tauxReduction": 30,
  "dateDebut": "YYYY-MM-DD",
  "dateFin": "YYYY-MM-DD",
  "article": "Corolla",
  "marque": "Toyota",
  "prix": 75000.5,
  "imageart": "https://..."
}
```

---

## Aperçu

### Workflow n8n

![Workflow n8n](docs/n8n-workflow.png)

### E-mail reçu par le client

![E-mail de promotion](docs/email-promotion.png)

### PDF de remise généré

![PDF de promotion](docs/pdf-promotion.png)



---

## Installation

### Prérequis

- Python 3.10+
- MongoDB
- n8n (local ou Docker)
- Un compte [Groq](https://console.groq.com) (clé API)
- Un compte [Browserless](https://www.browserless.io) (token)
- Un projet Google Cloud avec **Gmail API** activée (OAuth2)

### 1. Cloner le projet

```bash
git clone https://github.com/Mohamadfrikha/vehicle-ecommerce-mcp.git
cd vehicle-ecommerce-mcp
```

### 2. Lancer le serveur MCP

Le projet utilise [uv](https://docs.astral.sh/uv/) pour gérer l'environnement et les dépendances.

```bash
# Installer uv (si besoin)
pip install uv          # ou : curl -LsSf https://astral.sh/uv/install.sh | sh

# Installer les dépendances (crée .venv automatiquement)
uv sync
```

Créer un fichier `.env` (voir `.env.example`) :

```env
MONGODB_URI=mongodb://localhost:27017
MONGODB_DB=nom_de_la_base
```

Démarrer le serveur sur le port **8002** (adapter le nom du module) :

```bash
uv run uvicorn main:app --host 127.0.0.1 --port 8002
```

### 3. Configurer n8n

1. Importer le workflow depuis `workflows/`.
2. Créer les credentials :
   - **Groq API**
   - **MongoDB** (si utilisé)
   - **Gmail OAuth2** (redirect URI : `http://localhost:5678/rest/oauth2-credential/callback`)
3. Dans le node **HTML to PDF**, remplacer `YOUR_BROWSERLESS_TOKEN` par votre token.
4. Vérifier l'endpoint du node **MCP Client FastAPI** : `http://127.0.0.1:8002/mcp`
   (si n8n tourne dans Docker : `http://host.docker.internal:8002/mcp`).

### 4. Tester

Ouvrir le chat n8n et envoyer par exemple :

```
fait une remise de 30% pour la voiture Toyota
```

L'agent interroge le serveur MCP, génère la promotion, produit le PDF et l'envoie aux clients.

---

## 🔒 Sécurité

- Ne **jamais** commiter de secrets (`.env`, tokens, credentials n8n, Client Secret Google).
- Le workflow exporté dans ce dépôt est **sanitisé** (sans credentials ni IDs).
- Les mots de passe doivent être **hachés** (bcrypt) en base et **jamais retournés** par `get_users`.
- Si un token a été exposé (capture d'écran, commit), **le régénérer immédiatement**.

---

## 👤 Auteur

**Mohamed Frikha** : [@Mohamadfrikha](https://github.com/Mohamadfrikha)
