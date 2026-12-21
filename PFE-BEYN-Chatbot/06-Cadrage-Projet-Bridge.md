---
title: "Cadrage Technique & Fonctionnel - Chatbot Service Client & Analytics Lecture Seule (Bridge / BEYN)"
project: "Chatbot Bancaire BEYN Algérie"
status: "Validé"
phase: "Cadrage & Architecture"
tags:
  - cadrage
  - qdrant
  - angular
  - bridge
  - api-keys
  - on-premise
last_updated: 2026-12-05
---

# 📋 Cadrage du Projet : Chatbot Service Client & Analytics (Bridge / BEYN)

Ce document formalise le **cadrage officiel** du chatbot intégré à l'application bancaire **Bridge / BEYN**, suite aux arbitrages techniques validés : **Angular** (Frontend), **Qdrant** (RAG), **API REST en lecture seule via JWT** (sans accès direct à la base de données SQL) et **LLM 100 % local**.

---

## 🎯 1. Périmètre & Limites Strictes

### Ce que le chatbot FAIT (In-Scope)
1. **Service Client à grande échelle (RAG via Qdrant) :**
   - Répondre aux questions documentaires, procédures (ouverture de compte, carte CIB/Edahabia, WimPay, frais, plafonds, incidents courants) à partir d'un gros volume de données service client.
   - Comprendre le **Français, la Darija et l'Arabizi** en entrée grâce à **DZiriBERT**.
2. **Consultation d'Analytics Personnels en Lecture Seule (via Endpoints API) :**
   - Répondre à des questions du type *« Combien je dépense par mois en moyenne ? »*, *« Quel est mon total de dépenses ce mois-ci ? »* ou *« Quelles sont mes principales catégories de dépenses ? »*.
   - Le chatbot ne calcule rien sur la base SQL : il interroge un **endpoint API REST en lecture seule** exposé par le backend Bridge/Core Banking, authentifié par le **token JWT du client connecté**.
3. **Mémoire Conversationnelle (*Context Window* via Redis 7) :**
   - Maintien du fil de discussion multi-tours par `session_id` (ex. 6 à 10 derniers échanges avec TTL de 30 min).

### Ce que le chatbot NE FAIT PAS (Out-of-Scope / Verrous)
- **Zéro accès direct à la base de données bancaire (SQL)** : aucune requête SQL générée ou exécutée par l'IA.
- **Zéro écriture / transaction** : aucun virement, aucun paiement, aucun blocage de carte ou modification de compte (lecture seule uniquement).
- **Zéro appel LLM cloud externe** : aucune donnée client ni question ne quitte les serveurs locaux de la banque (conformité Loi 18-07).

---

## 🏗️ 2. Architecture Technique Validée

| Couche | Technologie | Rôle exact |
| :--- | :--- | :--- |
| **Frontend** | **Angular** | Widget de chat intégré dans l'app Bridge (design bleu foncé, mascotte minimaliste sans bras ni mains), transmet le `JWT` utilisateur. |
| **Orchestrateur IA** | **Python (FastAPI)** | Masquage PII (Loi 18-07), routage d'intention via **DZiriBERT**, gestion de la *context window* et aiguillage RAG vs API Analytics. |
| **Base Vectorielle (RAG)** | **Qdrant** (Docker) | Indexation massive du corpus service client (**PDF `WIMPY-KB` + URLs/pages web officielles**), recherche hybride (vecteurs + mots-clés `CIB`, `SATIM`, `WimPay`), filtrage strict `tenant_id`. |
| **Mémoire de Session** | **Redis 7** | Stockage de l'historique récent (`chat:history:{session_id}`) pour alimenter la *context window* du LLM. |
| **API Données Client** | **Endpoints REST Bridge / Spring Boot** | Liens API en **lecture seule** (ex. `GET /api/v1/analytics/monthly-spend`) appelés avec le JWT utilisateur. |
| **Moteur LLM Local** | **Ollama / vLLM** | Inférence 100 % on-premise (Qwen 2.5 / Gemma 3 / Llama selon le palier RAM/VRAM du serveur). |

---

## 🔑 3. Inventaire Complet des Clés API, Tokens & Secrets Requis

Puisque le LLM tourne **100 % en local**, **aucune clé API payante externe (OpenAI, Gemini, Anthropic) n'est nécessaire**. En revanche, voici exactement les clés et tokens internes à configurer dans le `.env` du projet :

| Variable / Clé | Type | Qui l'émet / Où la trouver | Rôle & Utilisation |
| :--- | :--- | :--- | :--- |
| **`USER_JWT_TOKEN`** *(Bearer)* | Token utilisateur dynamique | Backend d'auth Angular / Bridge | Transmis dans le header `Authorization` à chaque message pour appeler les endpoints de dépenses en lecture seule au nom du client connecté. |
| **`BRIDGE_INTERNAL_API_KEY`** | Clé API inter-services | Équipe Backend Bridge / BEYN | Identifie le microservice FastAPI auprès du backend Bridge/Spring Boot (`X-Service-Key`) pour autoriser l'accès aux endpoints `/analytics/*`. |
| **`QDRANT_API_KEY`** | Clé d'accès BDD vectorielle | Configurée par vous dans `docker-compose.yml` | Sécurise l'accès lecture/écriture à votre instance Qdrant locale (évite un accès ouvert sur le port `6333`). |
| **`REDIS_PASSWORD`** | Mot de passe cache/session | Configuré par vous dans `docker-compose.yml` | Protège les historiques de conversation stockés en RAM dans Redis (`requirepass`). |
| **`APP_SECRET_KEY`** | Secret applicatif interne | Généré aléatoire (ex. `openssl rand -hex 32`) | Signature des `session_id` internes, chiffrement léger et validation du `tenant_id`. |
| **`OLLAMA_INTERNAL_TOKEN`** *(optionnel)* | Token proxy interne | Reverse-proxy Nginx / Traefik interne | Utile uniquement en production si Ollama/vLLM est exposé sur un serveur GPU séparé du backend FastAPI. |

> [!IMPORTANT]
> **Ce que vous devez demander à l'équipe Backend Bridge / BEYN dès maintenant :**
> 1. La **liste exacte des URLs/endpoints REST en lecture seule** disponibles pour les statistiques client (ex. dépenses mensuelles moyennes, répartition par catégorie).
> 2. Le **format du JWT** envoyé par Angular et la clé **`BRIDGE_INTERNAL_API_KEY`** (ou certificat mTLS) pour l'environnement de staging/test.

---

## 🔄 4. Flux de Traitement d'une Requête

1. **Question FAQ / Service Client** (*« Comment payer par QR Code ? »*) :
   - Angular → FastAPI → Masquage PII → **DZiriBERT** classe l'intention en `INFO_RAG` → Recherche hybride dans **Qdrant** (filtrée par `tenant_id`) + historique **Redis** → **LLM Local** génère la réponse sourcée.
2. **Question Analytics Personnel** (*« Combien je dépense par mois en moyenne ? »*) :
   - Angular (avec `JWT`) → FastAPI → **DZiriBERT** classe l'intention en `ANALYTICS_READ` → FastAPI appelle l'endpoint `GET /api/v1/analytics/monthly-spend` avec `JWT` + `BRIDGE_INTERNAL_API_KEY` → Le JSON chiffré retourné par l'API est formaté proprement (ou mis en phrase par le LLM sans jamais être stocké dans Qdrant ni dans les logs).

---

## 🚀 5. Prochaines Étapes d'Exécution

1. **Déployer le socle Docker local :** Qdrant + Redis 7 + Ollama.
2. **Pipeline d'ingestion Qdrant :** Script Python d'indexation des PDF `WIMPY-KB` et du crawler d'URLs bancaires avec métadonnées `tenant_id` et recherche hybride.
3. **Backend FastAPI :** Brancher DZiriBERT, le filtre PII, l'historique Redis et un **Mock API Analytics** (en attendant les vrais endpoints Bridge).
4. **Widget Angular :** Intégrer le composant chat (design Figma adapté Bridge) avec passage automatique du JWT.
