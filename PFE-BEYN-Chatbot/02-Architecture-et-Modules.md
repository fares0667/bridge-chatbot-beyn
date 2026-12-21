---
title: "Architecture Système, Modularité Multi-Tenant et Niveaux Fonctionnels"
project: "Chatbot Bancaire BEYN Algérie"
status: "Spécifié"
phase: "Phase 1 & Phase 3"
tags:
  - architecture
  - multi-tenant
  - rag
  - function-calling
  - human-in-the-loop
  - guardrails
  - security
  - mock-core-banking
  - pii-masking
last_updated: 2026-11-22
---

# 🏗️ Architecture Système, Modularité Multi-Tenant et Niveaux Fonctionnels

Cette note définit l'architecture logicielle complète du chatbot bancaire en marque blanche conçu pour **BEYN Algérie**. Elle détaille le découpage en microservices, la stratégie multi-tenant, la répartition en 3 niveaux fonctionnels, et le sous-système de garde-fous de sécurité.

---

## 🏛️ 1. Architecture Globale et Multi-Tenant (White-Label)

En tant qu'éditeur de logiciels servant plusieurs établissements financiers (BNA, BEA, BDL, CPA), BEYN exige une solution strictement **multi-tenant**. Un seul déploiement de l'infrastructure logicielle doit être capable de servir plusieurs banques partenaires de manière hermétique, tant au niveau du branding de l'interface que de l'isolation des données et des bases documentaires.

```mermaid
flowchart TB
    subgraph Clients["Canaux Clients Multi-Tenant"]
        BNA_User["Client BNA (Widget / Mobile)"]
        BEA_User["Client BEA (Portail E-Banking)"]
        BDL_User["Client BDL (WimPay BDL)"]
    end

    subgraph GatewayLayer["Couche Exposition & Routage"]
        APIGW["FastAPI Reverse Proxy & Tenant Resolver"]
        TenantContext["Extraction Tenant Header (X-Tenant-ID)"]
    end

    subgraph SecurityModule["Module de Sécurité & Garde-Fous"]
        PIISanitizer["Sanitizer PII (Masquage PAN, RIB, Phone)"]
        PromptGuard["Guardrails Anti-Injection & Jailbreak"]
    end

    subgraph Orchestrator["Cœur d'Orchestration Conversationnelle"]
        Router{"Routeur d'Intention & Décision"}
        SessionMgr["Gestionnaire de Session & Mémoire (Redis)"]
    end

    subgraph Tier1["Niveau 1 : Informatif (RAG)"]
        RAGRetriever["Moteur de Recherche Sémantique"]
        VectorDB[("ChromaDB\n(Collections par Tenant)")]
        DocStore["Documents PDF Partenaires (Grilles, FAQ)"]
    end

    subgraph Tier2["Niveau 2 : Transactionnel (Mock API)"]
        AuthOTP["Service OTP 2FA (Redis TTL 180s)"]
        FunctionCaller["Dispatch Function Calling"]
        CoreBanking["Mock Core Banking API BEYN"]
        CoreDB[("PostgreSQL 16\n(Isolation schémas)")]
    end

    subgraph Tier3["Niveau 3 : Escalade Humaine (HITL)"]
        SentimentEngine["Analyse de Sentiment & Frustration"]
        SummaryEngine["Générateur de Synthèse de Session"]
        AdvisorWS["WebSocket / File d'attente Tickets"]
        AdvisorUI["Dashboard Conseiller Humain"]
    end

    %% Flux de données
    Clients -->|Requête HTTP/WSS avec X-Tenant-ID| APIGW
    APIGW --> TenantContext
    TenantContext --> PIISanitizer
    PIISanitizer --> PromptGuard
    PromptGuard --> Router

    Router -->|Question Documentaire / Info| RAGRetriever
    RAGRetriever --> VectorDB
    VectorDB -.-> DocStore

    Router -->|Action sur Compte / Carte| AuthOTP
    AuthOTP --> FunctionCaller
    FunctionCaller --> CoreBanking
    CoreBanking --> CoreDB

    Router -->|Frustration / Demande Agent| SentimentEngine
    SentimentEngine --> SummaryEngine
    SummaryEngine --> AdvisorWS
    AdvisorWS --> AdvisorUI

    Router <--> SessionMgr
```

### 1.1 Stratégie d'Isolation des Tenants

1. **Isolation Vectorielle (ChromaDB) :**
   * Chaque banque dispose de sa propre collection vectorielle identifiée par `tenant_id` (ex: `cpa_knowledge_base`, `bna_knowledge_base`).
   * Aucun chunk documentaire ne peut fuiter d'une banque vers une autre lors de l'étape de *Retrieval*.
2. **Isolation Relationnelle (PostgreSQL) :**
   * Deux stratégies validées dans l'ADR **[[05-Decision-Log]]** : approche par schéma dédié (`schema_bna`, `schema_bea`) garantissant une imperméabilité totale des tables de comptes bancaires simulés, des logs d'audit et des sessions.
3. **Configuration Dynamique de Marque (*White-Labeling*) :**
   * Le backend expose un endpoint `GET /api/v1/tenant/{tenant_id}/config` renvoyant le thème UI (couleurs primaires/secondaires, logo, nom de l'assistant ex: *"Amine de la BNA"* vs *"Nassim de la BEA"*), les liens d'urgence et les coordonnées des agences.

---

## 🧩 2. Décomposition des 3 Niveaux Fonctionnels

### 2.1 Niveau 1 : Assistant Informatif (RAG sur Documents Bancaires)

Le Niveau 1 prend en charge toutes les questions institutionnelles, tarifaires, et procédurales sans impact sur les comptes du client.

```mermaid
sequenceDiagram
    autonumber
    actor Client
    participant FE as Widget Client
    participant GW as API Gateway / Sanitizer
    participant RAG as Pipeline RAG
    participant VDB as ChromaDB (Tenant)
    participant LLM as Moteur de Génération

    Client->>FE: "Quels sont les frais de tenue de compte pour les professionnels ?"
    FE->>GW: POST /chat/message (X-Tenant-ID: BDL)
    GW->>GW: Contrôle PII & Détection Injection
    GW->>RAG: Route vers RAGRetriever
    RAG->>VDB: Query embeddings filtrés par tenant="BDL"
    VDB-->>RAG: Top-3 Chunks pertinents (Grille Tarifaire BDL 2024)
    RAG->>LLM: Prompt Contextuel (Chunks + Règle de fidélité stricte)
    LLM-->>RAG: Réponse sourcée sans hallucination
    RAG-->>FE: Réponse formatée avec mention légale
    FE-->>Client: Affichage de la réponse et du lien vers la brochure
```

* **Documents sources ingérés :** Conditions générales de banque, grilles des frais de gestion et tenues de compte, guides d'accès aux services en ligne (WimPay, m-banking), conditions d'octroi de crédits et fiches de finance islamique (Mourabaha, Ijara).
* **Chunking sémantique :** Chunks de 500 à 800 tokens avec chevauchement (*overlap*) de 100 tokens, conservant les tableaux de tarifs via conversion Markdown structurée.
* **Prompting anti-hallucination :** Règle impérative ordonnant au modèle de déclarer explicitement son incapacité à répondre si l'information ne figure pas dans le contexte extrait.

---

### 2.2 Niveau 2 : Assistant Transactionnel (Mock Core Banking + Authentification OTP)

Le Niveau 2 permet au client d'interagir directement avec son compte bancaire simulé après une procédure d'authentification forte (2FA OTP), respectant les exigences de la Banque d'Algérie et de la Loi 18-07 explicitées dans **[[01-Contexte-Metier-Algerie]]**.

```mermaid
sequenceDiagram
    autonumber
    actor Client
    participant FE as Widget Client
    participant Orch as Orchestrateur
    participant OTP as Service OTP (Redis)
    participant Core as Mock Core Banking BEYN
    participant DB as PostgreSQL

    Client->>FE: "Je veux bloquer ma carte CIB, je l'ai perdue !"
    FE->>Orch: POST /chat/message (Intent: BLOCK_CARD)
    Orch->>Orch: Vérification Session (Client non authentifié 2FA)
    Orch->>OTP: Générer OTP (Client ID: 88412, TTL: 180s)
    OTP-->>Orch: Code généré (ex: 492015)
    Note over Orch,FE: Simulation envoi SMS sur mobile vérifié 0550***412
    Orch-->>FE: Réponse: "Code OTP envoyé par SMS. Veuillez saisir les 6 chiffres."
    
    Client->>FE: Saisie code OTP "492015"
    FE->>Orch: POST /chat/verify-otp (code: 492015)
    Orch->>OTP: Valider code
    OTP-->>Orch: Validation OK (Session élevée au rang TRANSACTIONNEL)
    
    Orch->>Core: PATCH /api/v1/cards/{card_id}/status (status="BLOCKED_LOST")
    Core->>DB: UPDATE cards SET status='BLOCKED', blocked_at=NOW()
    DB-->>Core: OK (1 row updated)
    Core-->>Orch: Confirmation (Numéro d'opposition: OPP-2026-9912)
    Orch-->>FE: Carte CIB bloquée avec succès. Réf: OPP-2026-9912.
    FE-->>Client: Carte interactive de confirmation + Conseils de sécurité
```

#### Catalogue des Opérations Transactionnelles Supportées :
1. `GET /accounts/{rib}/balance` : Consultation du solde en temps réel (Dinars Algériens DZD).
2. `GET /accounts/{rib}/transactions?limit=5` : Extraction des 5 dernières opérations avec libellé et date.
3. `POST /cards/{card_id}/block` : Mise en opposition immédiate d'une carte CIB ou Edahabia.
4. `GET /accounts/{rib}/rib-pdf` : Génération et téléchargement direct d'une attestation de RIB officielle au format PDF.
5. `POST /transfers/internal` : Simulation de virement compte à compte avec vérification de provision.

---

### 2.3 Niveau 3 : Escalade Humaine (Human-in-the-Loop - HITL)

L'escalade humaine garantit qu'aucun client ne reste bloqué face à une incapacité de l'IA, particulièrement en cas de litige financier ou de détresse liée à la perte d'une carte.

```mermaid
stateDiagram-v2
    [*] --> SurveillanceConversation
    
    SurveillanceConversation --> AnalyseSentiment : Chaque message client
    AnalyseSentiment --> SurveillanceConversation : Score Neutral / Positive
    
    AnalyseSentiment --> AlerteEscalade : Score Négatif persistant (> 2 tours)
    SurveillanceConversation --> AlerteEscalade : Score Confiance Intent < 0.50 (2 fois)
    SurveillanceConversation --> AlerteEscalade : Demande explicite client ("parler agent")
    
    AlerteEscalade --> SyntheseSession : Appel SummaryEngine
    SyntheseSession --> CreationTicket : Ticket enrichi (Intent, Historique, PII Masquées)
    CreationTicket --> FileAttenteConseiller : Notification WebSocket Dashboard
    
    FileAttenteConseiller --> PriseEnMainHumaine : Conseiller accepte le ticket
    PriseEnMainHumaine --> ReponseConseiller : Prise de contrôle directe du chat
    ReponseConseiller --> ClotureTicket : Clôture avec compte-rendu
    ClotureTicket --> [*]
```

* **Critères de déclenchement automatique :**
  1. *Sentiment négatif persistant :* Analyse de sentiment détectant des termes d'énervement ou d'insatisfaction sur deux échanges successifs.
  2. *Incompréhension répétée :* Le routeur d'intention renvoie une confiance inférieure à 50% sur 2 requêtes consécutives.
  3. *Demande directe :* L'utilisateur formule explicitement une requête de transfert (*"passez-moi un conseiller"*, *"3aytli l'agent"*).
* **Moteur de Synthèse (`SummaryEngine`) :**
  * Dès le déclenchement, un agent résume l'échange en 3 points structurés : **Objet de la demande**, **Actions déjà tentées par le bot**, **Motif précis de l'escalade**.
  * Le conseiller bancaire visualise instantanément cette fiche synthétique dans son dashboard sans devoir relire 20 lignes de chat.

---

## 🛡️ 4. Garde-Fous de Sécurité & Anti-Prompt Injection

La nature critique du domaine bancaire interdit toute faille de sécurité permettant d'extraire des prompts système ou d'agir au nom d'un tiers.

### 4.1 Le Pipeline de Garde-Fous en 3 Étages

```
Requête Utilisateur Brute
         │
         ▼
┌────────────────────────────────────────────────────────┐
│ Étage 1 : Masquage PII (Personally Identifiable Info)   │
│ • Remplacement PAN (16 chiffres) ──> [CARTE_MASQUÉE]   │
│ • Remplacement RIB (20 chiffres) ──> [RIB_MASQUÉ]      │
│ • Remplacement Téléphone (10 ch.) ──> [PHONE_MASQUÉ]   │
└────────────────────────┬───────────────────────────────┘
                         │
                         ▼
┌────────────────────────────────────────────────────────┐
│ Étage 2 : Détecteur Anti-Prompt Injection & Jailbreak   │
│ • Blocage motifs: "Ignore all instructions", "DAN"     │
│ • Vérification de barrière de rôle (System / User)     │
│ • Rejet immédiat si tentative de fuite de prompt       │
└────────────────────────┬───────────────────────────────┘
                         │
                         ▼
┌────────────────────────────────────────────────────────┐
│ Étage 3 : Contrôle de Sortie (Output Compliance)        │
│ • Vérification de l'absence de promesses financières   │
│ • Présence obligatoire du disclaimer légal sur RAG     │
│ • Validation du format JSON strict sur Function Calling│
└────────────────────────┬───────────────────────────────┘
                         │
                         ▼
                 Réponse Émise au Client
```

### 4.2 Spécification des Regex de Masquage PII (Conformité Loi 18-07)

```python
# Filtres d'anonymisation PII pour le contexte algérien
PII_PATTERNS = {
    # Numéro de carte bancaire CIB / Edahabia (16 chiffres)
    "PAN_CARD": r"\b(?:4[0-9]{12}(?:[0-9]{3})?|5[1-5][0-9]{14}|62[0-9]{14})\b",
    # RIB Algérien normalisé (20 chiffres consécutifs ou groupés)
    "RIB_DZ": r"\b\d{3}\s?\d{5}\s?\d{10}\s?\d{2}\b",
    # Numéros mobiles DZ (Mobilis 06, Djezzy 07, Ooredoo 05)
    "MOBILE_DZ": r"\b(?:0)(?:5|6|7)[0-9]{8}\b"
}
```

---

## 🔗 Liens vers les Autres Composants du Projet

* Écosystème monétique et contraintes légales : **[[01-Contexte-Metier-Algerie]]**
* Pipeline NLP et modèles de classification : **[[03-Datasets-et-IA]]**
* Plan de développement du Mock Core Banking (Phase 3) : **[[04-Roadmap-16-Semaines]]**
* Justification du choix architectural hybride : **[[05-Decision-Log]]** (ADR-001 & ADR-003)
