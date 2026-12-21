---
title: "Roadmap Opérationnelle et Plan d'Exécution sur 16 Semaines"
project: "Chatbot Bancaire BEYN Algérie"
author: "Étudiant ISIL L3"
enterprise: "BEYN Algérie"
status: "In Progress"
phase: "Multi-Phase"
tags:
  - roadmap
  - planning
  - deliverables
  - sprints
  - isil-defense
  - checklists
last_updated: 2026-11-22
---

# 📅 Roadmap Opérationnelle et Plan d'Exécution sur 16 Semaines

Cette note constitue la feuille de route officielle et la checklist d'ingénierie du PFE ISIL L3. Elle formalise les 5 phases de développement sur 16 semaines.

> [!IMPORTANT]
> **Règle pour tout agent IA et développeur :** Chaque fois qu'une tâche ou fonctionnalité est implémentée, la case correspondante (`- [ ]`) **doit être cochée (`- [x]`)** et la date de validation reportée dans le tableau de suivi.

---

## 📈 1. Synthèse Graphique et État d'Avancement

```
Semaines : 01 02 03 04 05 06 07 08 09 10 11 12 13 14 15 16
Phase 1  : [=======>] (Cadrage & Conception ISIL)
Phase 2  :          [===========>] (Datasets & Moteur IA)
Phase 3  :                      [===========>] (Backend & Mock Core Banking)
Phase 4  :                                  [=========>] (Frontend & Dashboards)
Phase 5  :                                            [======>] (Benchmarks & Mémoire)
```

### Tableau de Bord Global d'Avancement

| Phase | Nom de la Phase | Période | Statut Actuel | % Complété | Responsable |
| :---: | :--- | :---: | :---: | :---: | :--- |
| **P1** | Cadrage, Cas d'Usage & Modélisation UML | Semaines 1 à 3 | `In Progress` | **65%** | Étudiant / BEYN |
| **P2** | Corpus Multilingue, Vector DB & Moteur IA | Semaines 4 à 7 | `À Démarrer` | **0%** | Étudiant / Encadrant |
| **P3** | Mock Core Banking, 2FA OTP & Orchestrateur | Semaines 8 à 11 | `À Démarrer` | **0%** | Étudiant / Tech Lead |
| **P4** | Widget Client React/TS & Dashboard Conseiller | Semaines 12 à 14 | `À Démarrer` | **0%** | Étudiant |
| **P5** | Évaluation IA, Audit Sécurité & Rédaction PFE | Semaines 15 à 16 | `À Démarrer` | **0%** | Étudiant / Jury |

---

## 🎯 2. Détail des Phases et Livrables Opérationnels

---

### 🟢 Phase 1 : Cadrage, Besoins et Modélisation ISIL (Semaines 1 à 3)
* **Objectif :** Poser les bases méthodologiques du génie logiciel, formaliser le cahier des charges avec BEYN et concevoir l'ensemble des diagrammes UML et BDD.

#### Semaine 1 : Immersion et Analyse du Domaine
- [x] Étudier l'architecture fonctionnelle de **WimPay** et des applications m-banking partenaires de BEYN.
- [x] Délimiter le périmètre fonctionnel en 20 cas d'usage bancaires prioritaires (voir **[[03-Datasets-et-IA]]**).
- [x] Analyser les contraintes de la **Loi 18-07** sur les données personnelles (voir **[[01-Contexte-Metier-Algerie]]**).
- [ ] Valider le document de cadrage avec le maître de stage chez BEYN et l'enseignant encadrant universitaire.

#### Semaine 2 : Modélisation UML Complète
- [x] Concevoir le **Diagramme Global des Cas d'Utilisation** (Acteurs : Client Bancaire, Conseiller Agence, Administrateur Système BEYN).
- [ ] Rédiger les descriptions textuelles détaillées des cas d'utilisation critiques (Opposition CIB, Consultation Solde, Escalade).
- [x] Élaborer le **Diagramme de Séquence du flux OTP 2FA** (Interaction Client -> Orchestrateur -> Redis -> Mock Core Banking).
- [ ] Élaborer le **Diagramme de Séquence du pipeline RAG** (Ingestion, Recherche vectorielle ChromaDB, Génération).
- [ ] Modéliser le **Diagramme d'Activité** du routage d'intention et détection de sentiment.

#### Semaine 3 : Modélisation des Données et Architecture Logicielle
- [ ] Concevoir le Schéma Conceptuel des Données (MCD / Entité-Association) :
  - Entités : `Tenant`, `User`, `Account`, `Card`, `Transaction`, `ConversationSession`, `ChatMessage`, `EscalationTicket`.
- [ ] Établir le Schéma Relationnel (MLD) avec isolation multi-tenant (schéma PostgreSQL par banque).
- [x] Rédiger les premiers ADRs techniques dans **[[05-Decision-Log]]** (ADR-001, ADR-003, ADR-005).
- [ ] **Livrable P1 Validé :** Dossier de Spécification des Besoins et Conception Logicielle (UML + MCD).

---

### 🟡 Phase 2 : Préparation des Données & Moteur IA (Semaines 4 à 7)
* **Objectif :** Constituer le corpus bancaire multilingue algérien, indexer les documents PDF et déployer le pipeline RAG avec guardrails.

#### Semaine 4 : Constitution et Annotation du Dataset Banking77-DZ
- [ ] Collecter et formater 800 exemples annotés sur les 20 intentions cibles (40% FR, 35% Arabizi, 25% Arabe).
- [ ] Découper le corpus en sous-ensembles : Train (70%), Validation (15%), Test (15%).
- [ ] Mettre en place un script de validation syntaxique du dataset JSON/CSV (`scripts/validate_dataset.py`).
- [ ] Normaliser les variations phonétiques de l'Arabizi (ex: `chhal` / `ch7al` / `chehal` -> token unifié).

#### Semaine 5 : Ingestion Documentaire et Base Vectorielle ChromaDB
- [ ] Collecter les PDF officiels de conditions bancaires (brochures BNA, BEA, BDL 2024, guides WimPay).
- [ ] Développer le script d'ingestion et découpage de documents (`scripts/ingest_docs.py`) :
  - Extraction de texte et conservation des tableaux tarifaires en Markdown.
  - Chunking sémantique (taille : 600 tokens, chevauchement : 100 tokens).
- [ ] Configurer les collections multi-tenant dans ChromaDB avec métadonnées (`tenant_id`, `category`, `source_doc`).
- [ ] Générer et stocker les embeddings multilingues avec `paraphrase-multilingual-mpnet-base-v2`.

#### Semaine 6 : Pipeline RAG & Garde-Fous (Guardrails)
- [ ] Implémenter la chaîne de recherche sémantique avec filtrage strict par tenant.
- [ ] Rédiger les templates de prompts avec consignes de contextualisation stricte et clause de non-engagement.
- [ ] Développer le module Regex de masquage PII pour les cartes CIB (16 chiffres) et RIB (20 chiffres).
- [ ] Intégrer un filtre anti-prompt injection pour bloquer les instructions de jailbreak.

#### Semaine 7 : Classifieur d'Intentions & Routeur Hybride
- [ ] Entraîner / Fine-tuner le classifieur d'intentions sur le dataset Banking77-DZ (ou pipeline few-shot embeddings).
- [ ] Évaluer les performances initiales de classification (Accuracy et F1-Score sur le jeu de test).
- [ ] Implémenter le Routeur Conversationnel (`router.py`) qui dispatche vers le RAG ou l'API selon le type d'intention.
- [ ] **Livrable P2 Validé :** Moteur NLP opérationnel capable de catégoriser une requête FR/Darija et d'interroger la base RAG.

---

### 🟠 Phase 3 : Développement Backend, Simulateur Bancaire & Sécurité (Semaines 8 à 11)
* **Objectif :** Coder l'API Mock Core Banking, sécuriser les transactions via OTP 2FA, et orchestrer le dialogue.

#### Semaine 8 : Développement du Mock Core Banking API
- [ ] Initialiser le projet backend (FastAPI ou Spring Boot) avec structure modulaire propre.
- [ ] Définir les modèles de données Pydantic / DTO pour les comptes, cartes et transactions.
- [ ] Implémenter les endpoints RESTful :
  - `GET /api/v1/accounts/{rib}/balance`
  - `GET /api/v1/accounts/{rib}/transactions`
  - `POST /api/v1/cards/{card_id}/block`
  - `GET /api/v1/accounts/{rib}/rib-pdf`
- [ ] Rédiger les fixtures de test contenant des comptes et cartes fictifs BNA, BEA, BDL.

#### Semaine 9 : Authentification Forte et Gestion OTP (Redis)
- [ ] Configurer l'instance Redis pour le stockage des sessions et tokens éphémères.
- [ ] Développer le générateur d'OTP cryptographique (6 chiffres, TTL de 180 secondes).
- [ ] Créer le service de simulation d'envoi SMS (journalisation console et mock d'opérateur mobile DZ).
- [ ] Implémenter le middleware de vérification OTP bloquant l'accès aux endpoints transactionnels non validés.

#### Semaine 10 : Orchestrateur Conversationnel & Mémoire Contextuelle
- [ ] Développer le gestionnaire de sessions multi-tours (historique glissant des 10 derniers messages).
- [ ] Connecter l'orchestrateur au classifieur d'intention, au pipeline RAG et au Mock Core Banking.
- [ ] Gérer les cas limites : désambiguïsation, demande de confirmation avant blocage définitif de carte.
- [ ] Implémenter le suivi d'état conversationnel (*State Machine* du dialogue bancaire).

#### Semaine 11 : Journalisation d'Audit & Sécurité Conforme Loi 18-07
- [ ] Mettre en place un logger sécurisé masquant toute donnée confidentielle avant écriture sur disque.
- [ ] Implémenter le hachage des identifiants sensibles en base de données (SHA-256 avec sel).
- [ ] Écrire la suite de tests unitaires et d'intégration backend (couverture de test visée : > 80%).
- [ ] **Livrable P3 Validé :** Backend d'orchestration et API bancaire interconnectés, testables via Swagger UI.

---

### 🔵 Phase 4 : Interfaces Utilisateur (Widget Client & Back-Office) (Semaines 12 à 14)
* **Objectif :** Concevoir une expérience utilisateur moderne et accessible en marque blanche, et fournir aux banques un dashboard d'administration et d'escalade.

#### Semaine 12 : Widget de Chat Client en Marque Blanche (React + TS)
- [ ] Créer l'application React avec TypeScript et Tailwind CSS.
- [ ] Concevoir le widget flottant rétractable avec bouton d'ouverture dynamique.
- [ ] Implémenter les composants interactifs :
  - Boutons de réponses rapides / suggestions de questions fréquentes.
  - Carte interactive d'affichage du solde et des 5 dernières opérations.
  - Formulaire de saisie du code OTP à 6 cases avec compte à rebours visuel.
  - Bouton de téléchargement direct de l'attestation de RIB PDF.
- [ ] Intégrer le switch dynamique de thème de marque via `tenant_id` (couleurs BNA vert/or, BEA bleu/blanc, etc.).

#### Semaine 13 : Dashboard Administrateur & Gestion RAG
- [ ] Créer l'interface d'administration réservée aux équipes bancaires BEYN.
- [ ] Développer le module de téléversement de PDF avec indexation vectorielle à chaud sans redémarrage.
- [ ] Créer le panneau de visualisation des métriques d'usage :
  - Nombre total de conversations par jour/tenant.
  - Taux de résolution autonome vs taux d'escalade.
  - Top 5 des intentions les plus fréquentes.

#### Semaine 14 : Module d'Escalade Humaine (HITL) en Temps Réel
- [ ] Développer le module d'analyse de sentiment client sur les flux de messages entrants.
- [ ] Implémenter le WebSocket bi-directionnel entre le client, le serveur et le dashboard conseiller.
- [ ] Développer la vue Conseiller :
  - File d'attente des conversations escaladées avec indicateur d'urgence.
  - Fiche synthétique pré-générée par l'IA résumant le problème du client.
  - Prise en main en direct du canal de chat par le conseiller humain.
- [ ] **Livrable P4 Validé :** Système complet end-to-end (Widget Client + Backend + Dashboard Conseiller) fonctionnel.

---

### 🟣 Phase 5 : Évaluation, Sécurité & Rédaction du Mémoire (Semaines 15 à 16)
* **Objectif :** Quantifier scientifiquement les performances du système, tester sa robustesse et finaliser le mémoire universitaire.

#### Semaine 15 : Campagne de Benchmarking & Tests d'Intrusion
- [ ] Évaluer la classification d'intention sur le test set Banking77-DZ : calcul Accuracy, Precision, Recall, F1.
- [ ] Générer et sauvegarder la matrice de confusion pour le document de soutenance.
- [ ] Évaluer le pipeline RAG avec le framework RAGAS (scores de *Faithfulness*, *Relevance*, *Precision*).
- [ ] Mesurer les temps de latence P50, P95 sous charge simulée (Locust ou script Python multi-thread).
- [ ] Mener une série de tests d'injection de prompt et de tentatives de jailbreak (vérification de l'étanchéité).

#### Semaine 16 : Rédaction Finale du Mémoire & Préparation de la Soutenance
- [ ] Rédiger les chapitres finaux du mémoire de PFE ISIL :
  - Chapitre 1 : Introduction générale, cadre du stage chez BEYN et problématique.
  - Chapitre 2 : État de l'art (LLM, RAG, NLP dialectal, monétique algérienne).
  - Chapitre 3 : Analyse des besoins et modélisation UML/BDD.
  - Chapitre 4 : Réalisation, architecture technique et choix d'implémentation.
  - Chapitre 5 : Tests, résultats expérimentaux et évaluation des performances.
  - Conclusion générale et perspectives d'évolution.
- [ ] Préparer le support de présentation (diaporama de 20 minutes pour le jury).
- [ ] Packager l'ensemble des conteneurs via Docker Compose pour une démonstration live sans accroc.
- [ ] **Livrable P5 Validé :** Mémoire imprimé et relié, démonstration prête, validation par les tuteurs.

---

## 🔗 Liens vers les Autres Composants du Projet

* Métriques et protocoles d'évaluation pour la Semaine 15 : **[[03-Datasets-et-IA]]**
* Spécifications fonctionnelles développées en Phase 3 et 4 : **[[02-Architecture-et-Modules]]**
* Historique des arbitrages d'implémentation : **[[05-Decision-Log]]**
