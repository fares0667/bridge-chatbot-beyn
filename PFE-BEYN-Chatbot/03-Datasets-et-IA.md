---
title: "Stratégie NLP, Datasets Bancaires Algériens et Métriques d'Évaluation"
project: "Chatbot Bancaire BEYN Algérie"
status: "Validé"
phase: "Phase 2 & Phase 5"
tags:
  - nlp
  - datasets
  - banking77-dz
  - dziribert
  - arabizi
  - ragas
  - evaluation-metrics
  - benchmarks
last_updated: 2026-11-22
---

# 🧠 Stratégie NLP/IA Hybride, Datasets Bancaires et Métriques d'Évaluation

Cette note détaille la conception du moteur d'intelligence artificielle du chatbot bancaire pour **BEYN Algérie**. Elle documente l'approche hybride retenue (moteur déterministe pour les transactions vs moteur RAG pour les connaissances documentaires), la constitution du jeu de données trilingue algérien, ainsi que le protocole rigoureux de benchmarking destiné à la soutenance du PFE ISIL L3.

---

## 🔬 1. Stratégie NLP Hybride : Deux Moteurs Complémentaires

En ingénierie logicielle bancaire, le principe fondamental est : **zéro hallucination sur les opérations financières**. Confier à un grand modèle de langage génératif (LLM) la décision directe de bloquer une carte ou de débiter un compte est proscrit.

L'architecture sépare donc l'intelligence artificielle en deux moteurs spécialisés :

```
                                Requête Client Filtrée
                                          │
                                          ▼
                      ┌───────────────────────────────────────┐
                      │    Routeur / Classifieur d'Intention  │
                      │    (DZiriBERT / Few-Shot Embeddings)  │
                      └───────────────────┬───────────────────┘
                                          │
                  ┌───────────────────────┴───────────────────────┐
                  │ Type d'Intention                              │
                  ▼                                               ▼
     ┌────────────────────────┐                      ┌────────────────────────┐
     │ Moteur Déterministe    │                      │ Moteur Génératif RAG   │
     │ (Actions Transaction)  │                      │ (Connaissances & FAQ)  │
     ├────────────────────────┤                      ├────────────────────────┤
     │ • Score Confiance > 85%│                      │ • Chunks ChromaDB      │
     │ • Function Calling     │                      │ • Prompt Grounding     │
     │ • Mock Core Banking    │                      │ • LLM Multilingue      │
     │ • Zéro Hallucination   │                      │ • Disclaimer légal     │
     └────────────────────────┘                      └────────────────────────┘
```

1. **Le Moteur Déterministe (Intent Classification & Function Calling) :**
   * Reçoit les demandes d'action sur le compte (consulter solde, bloquer carte CIB, éditer RIB).
   * Mappe la requête vers un schéma strict JSON via Function Calling.
   * Exécute l'action uniquement si les paramètres obligatoires sont validés et la session authentifiée (2FA OTP).
2. **Le Moteur Génératif RAG (*Retrieval-Augmented Generation*) :**
   * Traite les questions informatives complexes sur les grilles tarifaires, les offres de crédit, les conditions d'éligibilité et l'utilisation de WimPay.
   * Injecte les extraits documentaires exacts dans le prompt du LLM pour garantir une fidélité textuelle intégrale.

---

## 📊 2. Constitution des Jeux de Données (Datasets)

### 2.1 Adaptation du Dataset Banking77 au Contexte Algérien (Banking77-DZ)

Le dataset open-source de référence **Banking77** (77 intentions bancaires en anglais) a été extrait, filtré et adapté pour créer le jeu de données spécifique **Banking77-DZ**, composé de **20 intentions prioritaires** réparties sur 800 exemples annotés.

#### Répartition Linguistique du Corpus :
* **Français Bancaire :** 40% (320 exemples)
* **Darija en Arabizi / Francarabe :** 35% (280 exemples)
* **Arabe Standard Moderne / Darija en caractères arabes :** 25% (200 exemples)

#### Matrice des 20 Intentions Métier du Chatbot BEYN :

| Code Intention | Description Fonctionnelle | Niveau | Exemple FR | Exemple Darija (Arabizi) | Exemple Arabe |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `BLOCK_CARD_LOST` | Opposition carte CIB pour perte | N2 | *"J'ai perdu ma carte, bloquez-la"* | *"rahétli la carte nbloquiha svp"* | *"ضاعتلي لاكارت حاب نبلوكيها"* |
| `BLOCK_CARD_STOLEN` | Opposition carte CIB pour vol | N2 | *"On m'a volé ma sacoche avec ma CIB"* | *"sarqoli la carte CIB ta3i"* | *"سرقولي بطاقة CIB ديالي"* |
| `ATM_RETAINED_CARD` | Carte avalée par un distributeur | N1/N2 | *"Le GAB a avalé ma carte"* | *"le distributeur blé3 la carte ta3i"* | *"الدستربيتور بلع لاكارت تاعي"* |
| `CHECK_BALANCE` | Consultation du solde | N2 | *"Quel est mon solde bancaire ?"* | *"chhal 3andi solde f le compte ?"* | *"شحال كاين صولد في حسابي ؟"* |
| `GET_LAST_TRANS` | Historique des 5 dernières opérations | N2 | *"Mes derniers prélèvements"* | *"werili les 5 dernières transactions"* | *"العمليات الأخيرة تاع الحساب"* |
| `REQUEST_RIB` | Téléchargement attestation de RIB | N2 | *"Je veux mon extrait de RIB"* | *"kifech ntelecharger le RIB ta3i ?"* | *"حاب نتيليشارجي شهادة الـ RIB"* |
| `WIMPAY_INFO` | Informations sur l'application WimPay | N1 | *"Comment fonctionne WimPay ?"* | *"fahmni kifech temchi WimPay ?"* | *"كيفاش تخدم تطبيق WimPay ؟"* |
| `WIMPAY_LIMITS` | Plafonds de transaction WimPay | N1 | *"Quel est le montant max par WimPay ?"* | *"chhal le plafond d'achat f WimPay ?"* | *"شحال البلافون تاع الخلاص بـ WimPay"* |
| `EDAHABIA_INTEROP` | Questions interopérabilité CIB/Poste | N1 | *"Puis-je retirer avec Edahabia chez BNA ?"* | *"nakder njbed b Edahabia f GAB BNA ?"* | *"نقدر نجبد بالذهبية من غاب BNA ؟"* |
| `PIN_BLOCKED` | Code PIN bloqué après 3 essais | N1 | *"Mon code confidentiel est bloqué"* | *"bloquit le code PIN ta3i wahedi"* | *"تبلوكا الكود بين بعد 3 محاولات"* |
| `ORDER_CHEQUEBOOK` | Demande de carnet de chèques | N2 | *"Commander un chéquier de 25 pages"* | *"rani hab ncommander carnet de chèque"* | *"طلب دفتر شيكات جديد"* |
| `TRANSFER_INTERNAL` | Virement entre comptes propres | N2 | *"Transférer 10000 DA sur mon épargne"* | *"fouter 10000 da men compte l'épargne"* | *"تحويل دراهم بين حساباتي"* |
| `FEES_ACCOUNT` | Frais de gestion et tenue de compte | N1 | *"Frais annuels de tenue de compte"* | *"chhal ynaho les frais de compte ?"* | *"مصاريف مسك الحساب شحال ؟"* |
| `FEES_CARD_CIB` | Tarif annuel de cotisation carte CIB | N1 | *"Combien coûte la carte CIB classique ?"* | *"chhal soumet la carte CIB f l'3am ?"* | *"سعر اشتراك بطاقة CIB سنويا"* |
| `ISLAMIC_MOURABAHA`| Simulation financement Mourabaha | N1 | *"Conditions du crédit Mourabaha auto"* | *"kifech l'financement islamique Mourabaha"*| *"شروط تمويل مرابحة السيارات"* |
| `BRANCH_HOURS` | Horaires d'ouverture des agences | N1 | *"À quelle heure ferme l'agence de Chéraga ?"*| *"waqtech tghleq l'agence ta3 Chéraga ?"* | *"أوقات عمل وكالة شراقة"* |
| `OPEN_ACCOUNT_KYC` | Documents requis pour ouverture compte | N1 | *"Papiers pour ouvrir un compte courant"* | *"les dossiers li lezmou bech naftah compte"*| *"الوثائق المطلوبة لفتح حساب"* |
| `COMPLAINT_FRAUD` | Contestation de transaction frauduleuse | N3 | *"Opération que je n'ai pas effectuée"* | *"kayen débit manich ana li dertou"* | *"شكوى بخصوص عملية لم أقم بها"* |
| `HUMAN_AGENT` | Demande explicite de conseiller | N3 | *"Passez-moi un conseiller humain"* | *"3aytli l'conseiller svp"* | *"حاب نهدر مع عون بنكي ديركت"* |
| `GREETINGS_BYE` | Salutations et politesse | N1 | *"Bonjour, merci pour votre aide"* | *"salam 3likom, saha khouya"* | *"السلام عليكم، شكرا جزيلا"* |

---

## 🗂️ 2.2 Corpus Documentaire RAG (Knowledge Base PDF)

Pour alimenter la base vectorielle ChromaDB, un ensemble de documents réels représentatifs des banques partenaires de BEYN a été réuni et prétraité :

1. **Brochures Tarifaires Officielles :**
   * *Conditions Générales de Banque BNA (Édition 2024)* : frais de tenue de compte, commissions de virement, frais d'opposition carte.
   * *Grille Tarifaire BEA & BDL Particuliers / Professionnels*.
2. **Guides d'Utilisation Monétiques BEYN :**
   * *Manuel d'utilisation WimPay BNA / Al Baraka* : processus d'enrôlement par carte CIB, réinitialisation de mot de passe, paiement par scan QR commerçant.
   * *Fiche SATIM sur l'interopérabilité des paiements en ligne*.
3. **Fiches Produits Finance Islamique :**
   * *Guides de la Finance Participative (Mourabaha Véhicule, Ijara Immobilier)* validés par le Haut Conseil Islamique (HCI).

---

## 🤖 3. Modèles de Langue et Approche Technique

### 3.1 Prise en Charge du Multilinguisme et de la Darija

Pour traiter efficacement le code-switching et l'Arabizi :
* **DZiriBERT (Inception Institute of AI) :** Modèle BERT pré-entraîné spécifiquement sur plus d'un million de tweets et textes rédigés en Darija algérienne. Utilisé pour la classification des intentions en Darija et la détection d'entités nommées (*NER* : montants en DA, codes banques).
* **Embeddings Vectoriels Multilingues :**
  * `sentence-transformers/paraphrase-multilingual-mpnet-base-v2` ou `BAAI/bge-m3` : Capacité éprouvée à projeter dans le même espace vectoriel une question posée en Darija et le paragraphe correspondant extrait d'un PDF officiel en Français.
* **LLM d'Inférence et Génération de Réponses :**
  * Modèle local type `Llama-3-8B-Instruct` (ou `Mistral-7B-Instruct` quantifié en 4-bit sous Ollama) garantissant la souveraineté locale des données, ou API hébergée avec filtrage PII strict.
  * Injection d'un **Prompt Miroir** ordonnant au LLM de répondre systématiquement dans la langue utilisée par l'utilisateur (réponse en Français si requête FR, réponse en Darija si requête en Arabizi).

---

## 📐 4. Métriques d'Évaluation Rigoureuses (Spécial Soutenance ISIL L3)

Pour convaincre le jury universitaire d'informatique, le projet présente une démarche expérimentale rigoureuse appuyée sur des métriques scientifiques standardisées.

```
┌──────────────────────────────────────────────────────────────────────────────────┐
│                             CADRE D'ÉVALUATION ISIL                              │
├─────────────────────────┬────────────────────────────┬───────────────────────────┤
│    Classification NLP   │       Pipeline RAG         │   Performances Système    │
│  (Intent & Function)    │   (Framework RAGAS)        │      (Inférence & API)    │
├─────────────────────────┼────────────────────────────┼───────────────────────────┤
│ • Accuracy (> 88%)      │ • Faithfulness (> 92%)     │ • Latence P50 (< 1.5s)    │
│ • Macro F1-Score (> 85%)│ • Answer Relevance (> 88%) │ • Latence P95 (< 3.0s)    │
│ • Matrice de Confusion  │ • Context Precision (> 85%)│ • Conso RAM (< 4 Go)      │
└─────────────────────────┴────────────────────────────┴───────────────────────────┘
```

### 4.1 Métriques de Classification d'Intentions

$$\text{Accuracy} = \frac{TP + TN}{TP + TN + FP + FN}$$

$$\text{Precision} = \frac{TP}{TP + FP}, \quad \text{Recall} = \frac{TP}{TP + FN}$$

$$F_1\text{-Score (Macro)} = \frac{1}{N} \sum_{i=1}^{N} \frac{2 \times \text{Precision}_i \times \text{Recall}_i}{\text{Precision}_i + \text{Recall}_i}$$

* **Objectif cible soutenance :** $F_1\text{-Score} \ge 0.88$ sur l'ensemble des 20 classes avec une attention particulière sur la non-confusion entre `BLOCK_CARD_LOST` et `BLOCK_CARD_STOLEN`.

### 4.2 Métriques du Pipeline RAG (Évaluées via RAGAS)

1. **Fidélité au Contexte (*Faithfulness*) :**
   * Mesure le ratio d'affirmations de la réponse générée qui peuvent être directement déduites du contexte documentaire fourni.
   * Cible : **$> 95\%$** (indispensable pour éliminer toute hallucination sur les taux d'intérêt et commissions).
2. **Pertinence de la Réponse (*Answer Relevance*) :**
   * Mesure la concordance directe entre la réponse émise et l'interrogation formulée par le client.
   * Cible : **$> 90\%$**.
3. **Précision du Contexte Extrait (*Context Precision*) :**
   * Vérifie que le chunk contenant la réponse exacte figure au rang 1 ou 2 parmi les documents retournés par ChromaDB.
   * Cible : **$> 85\%$**.

### 4.3 Métriques de Performance et Temps de Réponse

* **Latence Médiane (P50) :** Temps total écoulé entre l'envoi de la requête client et l'affichage du premier token (cible : $\le 1200\text{ ms}$).
* **Latence Critique (P95) :** Temps limite de réponse en charge nominale (cible : $\le 2800\text{ ms}$).
* **Taux d'Échec de l'Authentification OTP :** Ratio de sessions transactionnelles avortées pour cause d'expiration du code (TTL 180s).

---

## 🔗 Liens vers les Autres Composants du Projet

* Spécificités de l'Arabizi et cas d'usage algériens : **[[01-Contexte-Metier-Algerie]]**
* Architecture logicielle et flux des composants IA : **[[02-Architecture-et-Modules]]**
* Tâches d'annotation du dataset en Phase 2 et benchmarks en Phase 5 : **[[04-Roadmap-16-Semaines]]**
* Décisions techniques sur DZiriBERT et RAGAS : **[[05-Decision-Log]]** (ADR-002)
