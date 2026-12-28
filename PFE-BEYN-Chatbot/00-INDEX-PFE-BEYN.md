---
title: "MOC Central - Chatbot Service Client Bancaire Marque Blanche"
project: "Chatbot Bancaire BEYN Algérie"
author: "Étudiant ISIL L3"
enterprise: "BEYN Algérie (Chéraga, Alger)"
academic_framework: "PFE Licence Informatique des Systèmes d'Information et Logiciels (ISIL L3)"
status: "In Progress"
phase: "Multi-Phase Tracking"
version: "1.0.0"
tags:
  - pfe
  - beyn
  - knowledge-base
  - moc
  - architecture
  - banking
  - obsidian-brain
last_updated: 2026-11-22
---

# 🏦 Map of Content (MOC) Central : Chatbot Bancaire BEYN Algérie

Bienvenue dans le graphe de connaissances central et la mémoire persistante du Projet de Fin d'Études (PFE ISIL L3) dédié à la conception et au développement d'un **Chatbot de Service Client Bancaire en Marque Blanche** (*White-Label*) pour **BEYN Algérie**.

Ce document agit comme le **nœud racine** du graphe Obsidian. Il synthétise les composantes du système, garantit l'alignement architectural et opérationnel entre l'académique (jury universitaire ISIL) et l'industriel (exigences logicielles de l'éditeur BEYN), et connecte toutes les facettes du projet.

---

## 📌 1. Vue d'Ensemble du Projet & Contexte BEYN

**BEYN Algérie** est une fintech et un éditeur de logiciels de référence basé à Chéraga (Alger), concepteur de plateformes d'e-banking, de m-banking et de solutions de paiement mobile pionnières sur le marché algérien (notamment **WimPay** déployé pour la BNA, la BEA, la BDL, etc.).

Dans un contexte où les banques partenaires de BEYN font face à une massification des requêtes de premier niveau au sein de leurs centres d'appels et agences, ce projet vise à développer un **agent conversationnel intelligent omnicanal en marque blanche**, capable de s'adapter dynamiquement à la charte et aux services de chaque banque cliente (tenants).

```mermaid
graph TD
    User([Client Bancaire DZ]) -->|Requête FR / Darija / Arabizi| UI[Widget Client React / TS]
    UI --> GW[API Gateway & Auth 2FA OTP]
    GW --> Orch[Orchestrateur Conversationnel & Guardrails]
    
    subgraph "Moteur Hybride BEYN"
        Orch -->|Intentions Métier| Classifier[Classifieur d'Intentions / Function Calling]
        Orch -->|Questions Générales| RAG[Moteur RAG - Retrieval Augmented Generation]
    end
    
    Classifier --> MockCore[Mock Core Banking BEYN API]
    RAG --> VectorDB[(ChromaDB - Multi-Tenant Collections)]
    MockCore --> DB[(PostgreSQL 16 Multi-Tenant)]
    
    Orch -->|Frustration / Seuil Bas| Esc[Module d'Escalade Humaine]
    Esc --> Advisor[Dashboard Conseiller / Admin]
```

---

## 🗺️ 2. Structure du Graphe de Connaissances (Obsidian Brain)

Cliquez sur les liens ci-dessous pour naviguer à travers les piliers techniques et méthodologiques du PFE :

| Fichier Note | Thématique Principale | Statut | Rôle dans l'Agent Memory |
| :--- | :--- | :--- | :--- |
| **[[01-Contexte-Metier-Algerie]]** | Monétique DZ, SATIM, CIB, Edahabia, WimPay, Darija/Arabizi, Loi 18-07 | `Documenté` | Connaissances du domaine & régulation |
| **[[02-Architecture-et-Modules]]** | Architecture Multi-Tenant, 3 Niveaux (RAG, OTP/API, HITL), Guardrails | `Spécifié` | Schéma directeur & flux logiciels |
| **[[03-Datasets-et-IA]]** | Stratégie NLP hybride, Banking77-DZ, DZiriBERT, Métriques d'évaluation | `Validé` | Ingénierie de données & modèles IA |
| **[[04-Roadmap-16-Semaines]]** | Plan d'exécution 5 phases, check-lists de livrables opérationnels | `In Progress` | Planification & suivi d'avancement |
| **[[05-Decision-Log]]** | Registre officiel des décisions d'architecture (ADR-001 à ADR-006) | `Actif` | Traçabilité des choix technologiques |

---

## 💻 3. Stack Technique Validée & Justification

La stack a été sélectionnée pour répondre à une double contrainte : **la rigueur d'ingénierie logicielle requise en licence ISIL** et **la cohérence avec l'écosystème technique de BEYN**.

| Domaine | Technologie retenue | Version | Justification Technico-Métier |
| :--- | :--- | :--- | :--- |
| **Backend IA & Orchestration** | **Python (FastAPI)** | `^0.110.0` | Asynchrone natif, typage strict Pydantic, intégration fluide avec les écosystèmes LangChain / LlamaIndex et inférence NLP locale. |
| **Simulateur Bancaire (Mock)** | **Java Spring Boot** *(ou FastAPI)* | `3.2.x` / `Python` | Standard incontournable chez BEYN et dans les banques partenaires algériennes. Reproduit fidèlement les microservices Core Banking. |
| **Frontend Widget & Vues** | **Angular 19 + TypeScript** | `19.x` | Architecture standalone modulaire (Assistant, Comptes & Cartes, Virements, Historique), streaming SSE, `dir="auto"` arabe/RTL et sources RAG dépliables. |
| **Base Relationnelle & Sessions** | **Redis (avec fallback in-memory)** | `Redis 7` | Sessions conversationnelles TTL cloisonnées par `tenant_id` ; accès aux données personnelles uniquement via API REST Analytics en lecture seule. |
| **Base Vectorielle (Vector DB)** | **Qdrant (hybride dense + sparse)** | `^1.12.x` | Vecteurs denses **DZiriBERT** (`alger-ia/dziribert`) + vecteurs sparses mots-clés BM25-like, fusion **RRF** et index payload `tenant_id`. |
| **Sécurité & Guardrails** | **PII Sanitizer + Allowlist + Rate Limit** | Custom Engine | Masquage IBAN/RIB (espacé ou collé), carte 16 chiffres, NIN, téléphone DZ, email et PIN/CVV/OTP avant tout appel LLM (Conformité Loi 18-07). |
| **Conteneurisation & Déploiement** | **Docker & Docker Compose** | `Compose v2` | Orchestration reproductible (Qdrant, Redis, FastAPI, Angular/Nginx). |

---

## 📊 4. Suivi Global des Phases du PFE

Le projet est échelonné sur un cycle d'ingénierie de **16 semaines**, divisé en 5 phases majeures :

```
[Phase 1: Cadrage & UML] ──────> [Phase 2: Corpus & IA] ──────> [Phase 3: Backend & Mock API] ──────> [Phase 4: Frontend & Backoffice] ──────> [Phase 5: Benchmarks & Soutenance]
      (Semaines 1-3)                   (Semaines 4-7)                     (Semaines 8-11)                       (Semaines 12-14)                         (Semaines 15-16)
```

### Indicateurs de Progrès

| Phase | Description synthétique | Échéance | Statut | Taux d'avancement |
| :--- | :--- | :--- | :---: | :---: |
| **Phase 1** | Cadrage, formalisation de 20 use-cases, modélisation UML & BDD | Sem. 1 à 3 | `In Progress` | **60%** |
| **Phase 2** | Constitution corpus FR/Darija (800 requêtes), RAG PDF, Guardrails | Sem. 4 à 7 | `À Démarrer` | **0%** |
| **Phase 3** | Mock Core Banking API, Orchestrateur conversationnel, 2FA OTP, PII Mask | Sem. 8 à 11 | `À Démarrer` | **0%** |
| **Phase 4** | Widget Client React/TS, Dashboard Admin/Conseiller, Escalade HITL | Sem. 12 à 14 | `À Démarrer` | **0%** |
| **Phase 5** | Métriques IA (F1, Faithfulness), audit de sécurité, rédaction mémoire | Sem. 15 à 16 | `À Démarrer` | **0%** |

Pour le détail des sous-tâches et livrables individuels, consulter impérativement la note opérationnelle **[[04-Roadmap-16-Semaines]]**.

---

## 🔒 5. Règles de Gouvernance & Rôle de Mémoire Agent

Ce workspace Obsidian est configuré pour servir d'interface de contexte direct pour tout assistant IA ou développeur intervenant sur le projet :
1. **Consulter avant d'agir :** Toute modification logicielle doit être alignée avec les décisions formalisées dans **[[05-Decision-Log]]**.
2. **Respect des spécificités DZ :** Tout prompt ou règle de validation doit intégrer la réalité du terrain algérien décrite dans **[[01-Contexte-Metier-Algerie]]**.
3. **Mise à jour continue :** Chaque nouvelle fonctionnalité complétée doit obligatoirement être cochée dans **[[04-Roadmap-16-Semaines]]**.
4. **Contrôle d'accès :** Les directives complètes pour agents autonomes sont définies à la racine dans `CLAUDE.md`.
