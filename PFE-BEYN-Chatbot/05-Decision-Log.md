---
title: "Architecture Decision Records (ADR) - Journal des Choix Techniques"
project: "Chatbot Bancaire BEYN Algérie"
status: "Actif"
phase: "Architecture & Gouvernance"
tags:
  - adr
  - decision-log
  - architecture
  - tech-stack
  - governance
last_updated: 2026-11-22
---

# 🏛️ Architecture Decision Records (ADR) : Journal des Décisions Techniques

Ce document constitue le journal officiel d'architecture du PFE. Il consigne chaque choix technologique majeur, son contexte, les alternatives analysées et les compromis acceptés.

Chaque nouvelle décision prise au cours des 16 semaines de développement devra être formalisée selon ce gabarit standardisé.

---

## 📑 Sommaire des Décisions Validées

* **[[#ADR-001 Adoption d'une Architecture Hybride (Déterministe vs RAG) au lieu d'un LLM Monolithique|ADR-001 : Architecture Hybride (Déterministe vs RAG)]]**
* **[[#ADR-002 Traitement Natif de la Darija et de l'Arabizi sans Traduction Automatique Préalable|ADR-002 : Traitement Natif de la Darija et de l'Arabizi]]**
* **[[#ADR-003 Sélection de ChromaDB avec Partitionnement par Métadonnées de Tenancy|ADR-003 : ChromaDB et Partitionnement Multi-Tenant]]**
* **[[#ADR-004 Stratégie d'Authentification 2FA OTP et Masquage PII Conforme Loi 18-07|ADR-004 : Sécurité 2FA OTP et Masquage PII (Loi 18-07)]]**
* **[[#ADR-005 Stack Backend : FastAPI pour l'Orchestrateur IA et Microservices Bancaires|ADR-005 : Stack Backend (FastAPI)]]**
* **[[#ADR-006 Architecture de l'Escalade Humaine avec Synthèse Automatique de Contexte|ADR-006 : Escalade Humaine avec Synthèse Contextuelle]]**

---

## ADR-001 : Adoption d'une Architecture Hybride (Déterministe vs RAG) au lieu d'un LLM Monolithique

* **Date :** 2026-11-22
* **Statut :** `Accepté`
* **Décideurs :** Étudiant ISIL, Architecte BEYN

### Contexte et Problématique
Dans une application bancaire commerciale, la tolérance à l'erreur sur les opérations critiques (blocage de carte, consultation de solde, virement) est strictement nulle. Un Grand Modèle de Langage (LLM) utilisé de bout en bout présente des risques inhérents d'hallucinations, d'instabilité syntaxique et de vulnérabilité aux attaques par injection de prompt.

### Décision
Nous adoptons une **architecture hybride découplée à deux voies** :
1. **Voie Déterministe :** Un module de classification d'intention rigoureux associé à un mécanisme de *Function Calling* strict pour toutes les actions ayant un impact sur les données bancaires (Niveau 2).
2. **Voie Générative (RAG) :** Un pipeline de génération augmentée par récupération documentaire (*Retrieval-Augmented Generation*) pour les questions d'information générale, tarifaires et réglementaires (Niveau 1).

### Conséquences
* **Positives :**
  * Zéro risque d'hallucination sur les opérations de compte.
  * Auditabilité totale des flux bancaires (chaque transaction est déclenchée par un appel d'API typé).
  * Consommation réduite de ressources de calcul (pas d'appel LLM lourd pour une simple consultation de solde).
* **Négatives / Mitigations :**
  * Nécessité de maintenir deux pipelines d'ingénierie distincts (un classifieur d'intention et un moteur RAG).

---

## ADR-002 : Traitement Natif de la Darija et de l'Arabizi sans Traduction Automatique Préalable

* **Date :** 2026-11-22
* **Statut :** `Accepté`
* **Décideurs :** Étudiant ISIL, Encadrant NLP

### Contexte et Problématique
Les utilisateurs bancaires algériens formulent fréquemment leurs demandes en Darija écrite en alphabet arabe ou en Arabizi (*"kifech nbloqui la carte ta3i ?"*). Une approche naïve consisterait à utiliser un traducteur automatique (Google Translate / DeepL) pour convertir la requête en Français standard avant traitement. Cependant, les traducteurs du commerce échouent lourdement sur l'Arabizi chiffré (`3`, `7`, `9`) et perdent les subtilités monétiques locales.

### Décision
Traiter la Darija et l'Arabizi de manière **native** au sein du pipeline NLP :
1. Utilisation du modèle **DZiriBERT** et d'embeddings multilingues à haute dimension (`paraphrase-multilingual-mpnet-base-v2`).
2. Normalisation lexicale légère en amont pour uniformiser les chiffres arabizi et les graphies récurrentes (`chhal`, `ch7al`).
3. Génération de réponses en **langue miroir** (le bot répond en Darija si l'utilisateur s'exprime en Darija).

### Conséquences
* **Positives :**
  * Préservation intégrale du sens des termes monétiques algériens.
  * Absence de dépendance vis-à-vis d'une API de traduction tierce payante et lente.
  * Expérience client perçue comme hautement personnalisée et respectueuse de l'identité linguistique locale.
* **Négatives / Mitigations :**
  * Effort requis pour annoter un dataset initial de 800 requêtes algériennes (Phase 2).

---

## ADR-003 : Sélection de ChromaDB avec Partitionnement par Métadonnées de Tenancy

* **Date :** 2026-11-22
* **Statut :** `Accepté`
* **Décideurs :** Étudiant ISIL, Équipe Technique BEYN

### Contexte et Problématique
Pour le volet informatif en marque blanche, le chatbot doit stocker et interroger les documents de plusieurs banques (BNA, BEA, BDL, etc.). Il est impératif de garantir une étanchéité absolue : un client BNA ne doit en aucun cas recevoir des informations issues de la grille tarifaire de la BEA.

### Décision
Nous choisissons **ChromaDB** comme base de données vectorielle avec une stratégie d'isolation par collection et métadonnées strictes :
* Création d'une collection vectorielle dédiée par banque partenaire : `<tenant_id>_knowledge_base`.
* Obligation d'injecter le paramètre `where={"tenant_id": current_tenant}` lors de toute requête de similarité vectorielle.

### Conséquences
* **Positives :**
  * ChromaDB est open-source, ultra-léger, embarquable en local sans licence onéreuse, et supporte nativement le filtrage par métadonnées.
  * Parfaite conformité aux démonstrations académiques et aux environnements de test de BEYN.
* **Négatives / Mitigations :**
  * Moins adapté que de gigantesques clusters distribués (comme Pinecone ou Milvus) pour des milliards de vecteurs, mais largement suffisant pour des corpus documentaires bancaires de plusieurs dizaines de milliers de pages.

---

## ADR-004 : Stratégie d'Authentification 2FA OTP et Masquage PII Conforme Loi 18-07

* **Date :** 2026-11-22
* **Statut :** `Accepté`
* **Décideurs :** Étudiant ISIL, Référent Sécurité

### Contexte et Problématique
La loi algérienne n° 18-07 et les directives de la Banque d'Algérie interdisent formellement l'accès aux opérations de compte sans vérification d'identité préalable et proscrivent l'exposition de données bancaires en clair dans les journaux ou auprès de tiers.

### Décision
1. **Authentification Forte 2FA Éphémère :** Pour toute intention de Niveau 2, le bot déclenche l'envoi d'un code OTP à 6 chiffres stocké dans **Redis avec un TTL strict de 180 secondes** (3 minutes). La session n'est promue au statut transactionnel qu'après validation de ce code.
2. **Masquage PII Systématique :** Un étage de filtrage par expressions régulières (*Regex PII Sanitizer*) remplace les numéros de carte de crédit (16 chiffres) par `[CARTE_MASQUÉE]` et les RIB (20 chiffres) par `[RIB_MASQUÉ]` avant tout traitement par le LLM.

### Conséquences
* **Positives :**
  * Conformité rigoureuse avec la Loi 18-07 et les standards bancaires internationaux de sécurité.
  * Protection contre l'espionnage de session ou la fuite de données confidentielles dans les logs.
* **Négatives / Mitigations :**
  * Ajoute une étape de saisie supplémentaire pour l'utilisateur, compensée par une interface avec compte à rebours ergonomique dans le widget client.

---

## ADR-005 : Stack Backend : FastAPI pour l'Orchestrateur IA et Microservices Bancaires

* **Date :** 2026-11-22
* **Statut :** `Accepté`
* **Décideurs :** Étudiant ISIL, Architecte BEYN

### Contexte et Problématique
L'écosystème BEYN exploite traditionnellement Java Spring Boot pour ses moteurs transactionnels, tandis que l'écosystème de pointe en intelligence artificielle et NLP (LangChain, Hugging Face, ChromaDB) repose quasi-exclusivement sur Python.

### Décision
* **Moteur d'Orchestration & IA :** Développé en **Python (FastAPI)** pour bénéficier du typage strict Pydantic, de la gestion asynchrone native (`async/await`) et de la fluidité d'interfaçage avec les bibliothèques NLP.
* **Mock Core Banking API :** Fourni sous forme d'API RESTful exposant une spécification OpenAPI / Swagger complète, compatible avec les standards de services bancaires de BEYN (pouvant être exécuté en FastAPI ou Spring Boot).

### Conséquences
* **Positives :**
  * Productivité maximale sur la partie NLP et intégration RAG.
  * Séparation claire des responsabilités entre la logique conversationnelle et les données bancaires.
  * Génération automatique d'une documentation interactive Swagger pour les tests du jury.
* **Négatives / Mitigations :**
  * Gestion de deux environnements d'exécution, résolue grâce à l'orchestration globale sous Docker Compose.

---

## ADR-006 : Architecture de l'Escalade Humaine avec Synthèse Automatique de Contexte

* **Date :** 2026-11-22
* **Statut :** `Accepté`
* **Décideurs :** Étudiant ISIL, Équipe Produit

### Contexte et Problématique
Lorsqu'un bot échoue ou qu'un client s'énerve, le transfert brutal vers un conseiller sans contexte force le client à réexpliquer toute sa situation, générant une frustration majeure et une perte de temps pour le centre d'appels.

### Décision
Développer un module d'escalade humaine assistée par IA :
1. Détection automatique par analyse de sentiment ou par demande explicite.
2. Déclenchement d'un micro-agent de synthèse (`SummaryEngine`) qui analyse l'historique et génère une fiche synthétique en 3 points : **Motif de la demande**, **Actions déjà tentées**, **Point de blocage**.
3. Transmission immédiate du ticket avec cette synthèse sur le WebSocket du conseiller bancaire.

### Conséquences
* **Positives :**
  * Réduction drastique du temps moyen de traitement (*AHT - Average Handling Time*) pour le conseiller.
  * Amélioration sensible de la satisfaction client (*CSAT*).
  * Valorisation majeure du projet lors de la soutenance universitaire (démonstration d'une réelle intégration Human-in-the-Loop).
* **Négatives / Mitigations :**
  * Nécessite le développement d'un canal WebSocket sécurisé et d'une interface dashboard dédiée (Phase 4).

---

---

## ADR-007 : Adoption de Qdrant et Corpus Hybride (PDF + URLs Web) pour le RAG

* **Date :** 2026-12-05
* **Statut :** `Accepté` *(Remplace ADR-003 pour la cible Bridge/BEYN)*
* **Décideurs :** Étudiant ISIL, Chef de Projet BEYN

### Contexte et Problématique
Le chatbot doit ingérer un volume important de données service client (encyclopédie `WIMPY-KB`, grilles tarifaires PDF et pages web officielles des banques) tout en garantissant une précision élevée sur les sigles bancaires algériens (`SATIM`, `CIB`, `Edahabia`, `WimPay`, `RIB`).

### Décision
Remplacer ChromaDB par **Qdrant** (déployé en conteneur Docker local) :
1. **Recherche Hybride Native :** Combinaison de vecteurs denses sémantiques et de vecteurs sparses (mots-clés exacts) pour ne jamais rater un sigle ou un code tarifaire.
2. **Corpus Hybride :** Indexation unifiée des documents internes (PDF/Markdown `WIMPY-KB`) et des URLs officielles des banques partenaires, avec filtrage strict par `tenant_id`.

### Conséquences
* **Positives :** Robustesse industrielle en production, interface web d'audit intégrée, latence très faible sur de gros corpus.
* **Négatives / Mitigations :** Nécessite un conteneur Docker dédié sécurisé par `QDRANT_API_KEY`.

---

## ADR-008 : Frontend Angular (Bridge) et Accès Analytics par API REST Lecture Seule via JWT

* **Date :** 2026-12-05
* **Statut :** `Accepté`
* **Décideurs :** Étudiant ISIL, Chef de Projet BEYN

### Contexte et Problématique
L'application cible est développée en **Angular** (design Bridge bleu foncé, mascotte minimaliste). Le chatbot doit pouvoir répondre à des questions statistiques personnelles (*« Combien je dépense par mois en moyenne ? »*) tout en ayant **interdiction stricte d'accéder directement à la base de données SQL** et sans exécuter d'opérations d'écriture.

### Décision
1. **Frontend Angular :** Le widget de chat Angular transmet le `USER_JWT_TOKEN` de la session authentifiée vers l'orchestrateur FastAPI.
2. **Accès par Liens API REST Lecture Seule :** FastAPI interroge uniquement des endpoints REST exposés par le backend Bridge (`GET /analytics/*`) en lecture seule, authentifiés par le JWT utilisateur et une clé inter-services (`BRIDGE_INTERNAL_API_KEY`).
3. **LLM 100 % Local :** Aucune clé API LLM cloud externe n'est utilisée ; les données chiffrées retournées par l'API ne sont jamais indexées dans Qdrant ni persistées dans les logs.

### Conséquences
* **Positives :** Isolation totale du Core Banking et de la BDD SQL, zéro risque de modification non autorisée, conformité Loi 18-07.
* **Négatives / Mitigations :** Dépendance à la disponibilité des endpoints `/analytics/*` côté backend Bridge (mitigée par un Mock REST local durant le développement).

---

## ADR-009 : Encodeur Unique DZiriBERT, Recherche Hybride Qdrant (Dense + Sparse RRF) et UI Angular 19 Modulaire

* **Date :** 2026-12-27
* **Statut :** `Accepté`
* **Décideurs :** Étudiant ISIL, Équipe Technique Bridge/BEYN

### Contexte et Problématique
Le projet doit rester aligné sur la réalité linguistique algérienne (**Darija / Arabizi / Arabe / Français**) tout en garantissant une précision élevée sur les sigles bancaires (`SATIM`, `CIB`, `Edahabia`, `WimPay`, `RIB`), une isolation multi-tenant stricte, une faible latence perçue et une interface Angular 19 entièrement interactive.

### Décision
1. **Encodeur Dense Unique (`alger-ia/dziribert`) :** DZiriBERT assure à la fois la couche sémantique du **routeur d'intentions hybride** (avec garde-fous regex déterministes prioritaires) et les **vecteurs denses** indexés dans Qdrant (mean pooling normalisé L2, configurable via `EMBEDDING_MODEL`).
2. **Recherche Hybride Qdrant (RRF) :** Les vecteurs denses DZiriBERT sont complétés par des **vecteurs sparses mots-clés déterministes** (BM25-like tokenisés FR/AR/Arabizi) fusionnés via **Reciprocal Rank Fusion (RRF)** avec un index payload sur `tenant_id`.
3. **Ingestion Unifiée & Sécurité :** Script `--bootstrap-all` ingérant `bridge_faq.jsonl` et `WIMPY-KB/rag/*.jsonl` avec chunking préservant les blocs/tableaux Markdown, allowlist `tenant_id`, analytics **fail-closed** (`ALLOW_MOCK_ANALYTICS`), rate limiting, masquage PII étendu et streaming **SSE** (`POST /rag/ask/stream`).
4. **Frontend Angular 19 Interactive :** Découpage en composants standalone modulaires (`sidebar`, `conversation-list`, `data-card`, `sources-panel`, `composer`, vues `Comptes & Cartes`, `Virements`, `Historique`), historique multi-conversations en `localStorage`, rendu Markdown sûr, support `dir="auto"` arabe/RTL et zéro contrôle décoratif inerte.

### Conséquences
* **Positives :** Cohérence linguistique algérienne de bout en bout, meilleur rappel exact sur les sigles monétiques, UX interactive et traçable (sources RAG dépliables), sécurité renforcée conforme Loi 18-07.
* **Négatives / Mitigations :** Premier téléchargement du modèle DZiriBERT (~440 Mo) lors de l'exécution réelle ; mitigé par un lazy-loading et des mocks propres dans la suite `pytest`.

---

## ADR-010 : Architecture Agnostique aux Modèles (Adapters LLM & Embeddings par Tenant)

* **Date :** 2026-12-27
* **Statut :** `Accepté`
* **Décideurs :** Étudiant ISIL, Équipe Produit BEYN

### Contexte et Problématique
En tant que solution **marque blanche** commercialisée auprès de plusieurs banques algériennes, il est impossible de présumer de l'infrastructure matérielle de chaque client (serveurs GPU dédiés avec vLLM, poste local CPU avec Ollama, passerelle API privée OpenAI-compatible, ou environnement très contraint sans LLM).

### Décision
1. **Adaptateurs LLM Interchangeables (`backend/rag/llm/providers.py`) :**
   * `ollama` : exécution locale/privée (`/api/chat`, streaming & JSON).
   * `openai_compatible` : compatible **vLLM, LM Studio, LiteLLM, OpenAI, Mistral, Groq** et passerelles privées bancaires (`/v1/chat/completions`, SSE `[DONE]`).
   * `none` / `extractive` : mode zéro-LLM renvoyant les meilleurs extraits hybrides Qdrant.
2. **Adaptateurs Embeddings Interchangeables (`backend/rag/embedder.py`) :**
   * `huggingface` : **DZiriBERT** (`alger-ia/dziribert`) par défaut, ou tout modèle HF (`BAAI/bge-m3`, `multilingual-e5-*`).
   * `openai_compatible` (`/v1/embeddings`), `ollama` (`/api/embed`), et `hash` (feature hashing ultra-léger sans PyTorch).
3. **Surcharge par Tenant (`TENANT_PROFILES_PATH`) :** Un simple fichier JSON (voir `backend/tenants.example.json`) permet d'associer un provider, modèle, URL et variable d'env de clé API distincts à chaque banque (`BRIDGE`, `BNA`, `BEA`, `BDL`).
4. **Garde-fou Qdrant :** Vérification explicite de la dimension des vecteurs denses à l'ouverture d'une collection existante afin d'éviter toute erreur silencieuse lors d'un changement de modèle.

### Conséquences
* **Positives :** Déploiement commercial flexible quelle que soit la taille de la banque cliente, zéro verrouillage fournisseur (*vendor lock-in*), aucun redéveloppement nécessaire pour changer de modèle.
* **Négatives / Mitigations :** Un changement de modèle d'embedding de dimension différente impose une réindexation ou une nouvelle `COLLECTION_NAME` (désormais détecté clairement au démarrage).

---

## 🔗 Liens vers les Autres Composants du Projet

* Modélisation et implémentation de ces choix : **[[02-Architecture-et-Modules]]**
* Déploiement et tests des ADRs dans le planning : **[[04-Roadmap-16-Semaines]]**
* Retour au sommaire général : **[[00-INDEX-PFE-BEYN]]**
