---
title: "Spécificités et Contexte Métier Bancaire et Monétique Algérien"
project: "Chatbot Bancaire BEYN Algérie"
status: "Documenté"
phase: "Phase 1 - Cadrage"
tags:
  - monétique-dz
  - cib
  - edahabia
  - satim
  - wimpay
  - rib-algerien
  - multilinguisme
  - darija
  - arabizi
  - loi-18-07
  - kyc
last_updated: 2026-11-22
---

# 🇩🇿 Contexte Métier, Monétique et Réglementaire Algérien

Cette note documente l'ensemble des connaissances sectorielles et des contraintes réglementaires nécessaires pour concevoir un chatbot bancaire en marque blanche pour **BEYN Algérie**. Elle alimente la conception fonctionnelle détaillée dans **[[02-Architecture-et-Modules]]** et guide la préparation des jeux de données dans **[[03-Datasets-et-IA]]**.

---

## 🏛️ 1. Le Paysage Bancaire et Monétique Algérien

Le secteur bancaire algérien est caractérisé par une dualité entre des institutions publiques historiques détenant la majorité des dépôts et des banques privées internationales, régies par la **Banque d'Algérie** (autorité monétaire) et le **GIE Monétique** (Groupement d'Intérêt Économique Monétique, régulateur du paiement électronique).

### 1.1 Les Acteurs Institutionnels et Partenaires de BEYN

* **BEYN Algérie (Chéraga, Alger) :** Acteur fintech majeur et éditeur de solutions logicielles financières spécialisé dans le Core Banking, l'E-Banking web, le M-Banking mobile et les paiements innovants. BEYN a développé et propulsé des solutions de pointe à l'échelle nationale, au premier rang desquelles figure **WimPay**.
* **Banques Publiques Partenaires :**
  * **BNA** (*Banque Nationale d'Algérie*) - Code Banque `001`
  * **BEA** (*Banque Extérieure d'Algérie*) - Code Banque `002`
  * **BADR** (*Banque de l'Agriculture et du Développement Rural*) - Code Banque `003`
  * **CPA** (*Crédit Populaire d'Algérie*) - Code Banque `004`
  * **BDL** (*Banque de Développement Local*) - Code Banque `005`
  * **CNEP-Banque** (*Caisse Nationale d'Épargne et de Prévoyance*) - Code Banque `006`
* **Le Secteur Postal :**
  * **Algérie Poste** - Code Établissement `007` (opérateur public de services financiers comptant plus de 20 millions de comptes CCP).
* **Banques Privées :**
  * Société Générale Algérie (`021`), BNP Paribas El Djazaïr (`020`), Al Baraka Bank Algérie (`014` - pionnier en finance islamique), Gulf Bank Algérie / AGB (`022`), Trust Bank Algeria (`024`), Natixis Algérie (`023`), Housing Bank (`025`), Fransabank El Djazaïr (`026`).

---

## 💳 2. Les Moyens de Paiement et Opérations Monétiques Locales

### 2.1 Carte CIB, Carte Edahabia et Interopérabilité SATIM

La monétique en Algérie repose sur deux écosystèmes historiquement distincts, désormais interconnectés :

```
┌─────────────────────────────────┐               ┌─────────────────────────────────┐
│     Réseau Bancaire (CIB)       │               │      Algérie Poste (Edahabia)   │
│ Banques Publiques et Privées    │               │  Comptes CCP (Algérie Poste)    │
└────────────────┬────────────────┘               └────────────────┬────────────────┘
                 │                                                 │
                 ▼                                                 ▼
┌───────────────────────────────────────────────────────────────────────────────────┐
│                  Plateforme Monétique Centrale SATIM                              │
│       (Société d'Automatisation des Transactions Interbancaires et de Monétique)  │
├───────────────────────────────────────────────────────────────────────────────────┤
│    • Interopérabilité Retrait GAB / DAB (CIB sur GAB Poste & Edahabia sur GAB CIB) │
│    • Interopérabilité E-Paiement (Paiement sur terminaux virtuels marchands CIB)  │
│    • Télécompensation et routage des transactions en temps réel                   │
└───────────────────────────────────────────────────────────────────────────────────┘
```

* **Carte CIB (Carte Interbancaire) :** Carte de débit émise par les banques conventionnelles et islamiques. Permet les retraits GAB/DAB, le paiement TPE physique et l'e-paiement sécurisé sur internet via le code CVC2 et l'authentification 3D-Secure (SMS OTP).
* **Carte Edahabia :** Carte monétique émise par Algérie Poste.
* **L'Interopérabilité Nationale :** Depuis les accords de 2020 et la montée en puissance de la plateforme SATIM, tout détenteur de carte CIB peut retirer de l'argent sur un GAB postal et inversement. Le paiement sur les plateformes de facturiers (Sonelgaz, SEAAL, Algérie Télécom) et les sites marchands affiliés à la SATIM accepte indistinctement les cartes CIB et Edahabia.

### 2.2 Paiement Mobile par QR Code : WimPay et DZ Mob Pay

* **WimPay (Solution BEYN) :** Application de paiement mobile instantané basée sur le scan de QR Code dynamique ou statique. Déjà adoptée sous des déclinaisons bancaires dédiées (*WimPay BNA*, *WimPay Al Baraka*, etc.), elle permet le transfert d'argent de compte à compte par numéro de téléphone, le paiement marchand de proximité sans carte, et le paiement de factures.
* **DZ Mob Pay :** Switch national de paiement mobile unifié piloté par le GIE Monétique, permettant l'interopérabilité des portefeuilles mobiles (*m-wallets*) bancaires et postaux sur le territoire algérien.

### 2.3 Structure Normalisée du RIB Algérien (20 Chiffres)

En Algérie, le **Relevé d'Identité Bancaire (RIB)** comporte obligatoirement **20 chiffres**, décomposés selon la norme de la Banque d'Algérie :

$$\text{RIB (20 chiffres)} = \underbrace{\text{XXX}}_{\text{Code Banque (3)}} - \underbrace{\text{XXXXX}}_{\text{Code Guichet/Agence (5)}} - \underbrace{\text{XXXXXXXXXX}}_{\text{Numéro de Compte (10)}} - \underbrace{\text{XX}}_{\text{Clé RIB (2)}}$$

* **Algorithme de calcul de la Clé RIB :**
  $$\text{Clé} = 97 - \left( (\text{Code Banque} \times 10^{17} + \text{Code Guichet} \times 10^{12} + \text{Numéro Compte} \times 10^2) \pmod{97} \right)$$
* **Note sur l'IBAN :** L'IBAN algérien (`DZ` + 2 chiffres de contrôle + 20 chiffres du RIB, soit 24 caractères au total : `DZkk BBBBB GGGGG CCCCCCCCCC KK`) est utilisé pour les transferts internationaux (SWIFT/RTGS).

### 2.4 Cas d'Usage et Incidents Fréquents en Agence

Le chatbot doit traiter en priorité les 5 scénarios d'urgence et de support les plus coûteux pour les call-centers bancaires :
1. **Opposition sur carte bancaire (Perte, vol ou utilisation frauduleuse) :** Blocage instantané de la carte CIB dans le Core Banking (action de Niveau 2 via OTP).
2. **Carte avalée par un GAB :** Distinguer si la carte a été avalée dans une agence de la même banque (récupération sous 48h sur présentation de pièce d'identité) ou dans le GAB d'une banque confrère (destruction ou renvoi par voie interbancaire via la SATIM).
3. **Plafonds de retrait et de paiement :** Expliquer le fonctionnement des plafonds hebdomadaires/mensuels (ex: 50 000 DZD par tranche de 7 jours glissants pour une carte classique CIB).
4. **Code PIN oublié ou bloqué après 3 essais erronés :** Information sur la réédition obligatoire du code PIN ou la commande d'une nouvelle carte en agence de domiciliation.
5. **Attestation de RIB / Extrait de compte :** Délivrance dématérialisée immédiate au format PDF sécurisé.

---

## 🗣️ 3. Le Défi Linguistique Algérien (NLP / NLU)

Le marché algérien est le plus complexe d'Afrique du Nord sur le plan linguistique en raison du phénomène de **diglossie et de multilinguisme enchevêtré (code-switching)**.

### 3.1 Les Quatre Modalités Linguistiques

1. **Français Bancaire :** Langue dominante de l'administration bancaire, des formulaires contractuels et des interfaces web.
2. **Arabe Standard Moderne (MSA - الفصحى) :** Utilisé dans les textes légaux, la finance islamique et les communications institutionnelles.
3. **Darija Algérienne en Alphabet Arabe (العامية الجزائرية) :** Langue maternelle parlée au quotidien, de plus en plus écrite sur les réseaux sociaux et messageries.
4. **Arabizi (ou Francarabe / Narabizi) :** Darija transcrite en caractères latins enrichie de chiffres pour représenter les phonèmes sémitiques absents de l'alphabet latin :
   * `3` = `ع` (*Ayn*, ex: *3aytli*, *3andkoum*)
   * `7` = `ح` (*H'a*, ex: *7ab*, *7seb*)
   * `9` = `ق` (*Qaf*, ex: *9ol-li*, *9fezz*)
   * `5` = `خ` (*Kha*, ex: *5lass*, *5edma*)
   * `2` = `ء` (*Hamza*, ex: *so2al*)

### 3.2 Tableau Comparatif des Requêtes Utilisateurs Réelles

| Intention Détectée | Français | Darija (Arabe) | Arabizi / Code-Switching |
| :--- | :--- | :--- | :--- |
| `BLOCK_CARD` | *"Je veux faire opposition sur ma carte CIB perdue."* | *"حاب نبلوكي لاكارت CIB تاعي ضاعتلي"* | *"kifech nbloqui la carte CIB ta3i rahétli ?"* |
| `CHECK_BALANCE` | *"Quel est le solde actuel de mon compte chèque ?"* | *"شحال كاين صولد في الحساب ديالي ؟"* | *"chhal 3andi solde f le compte courant ta3i ?"* |
| `WIMPAY_LIMITS` | *"Quels sont les plafonds de paiement par QR code WimPay ?"* | *"شحال البلافون تاع الخلاص بـ WimPay ؟"* | *"chhal le plafond d'achat par jour f WimPay ?"* |
| `ATM_CAPTURE` | *"Le distributeur a avalé ma carte, que dois-je faire ?"* | *"الدستربيتور بلع لاكارت تاعي واش ندير ؟"* | *"la carte ta3i t'avalat f le GAB ta3 BEA, kifah ndir ?"* |
| `REQUEST_RIB` | *"Pouvez-vous m'envoyer mon attestation de RIB par email ?"* | *"أبعثلي شهادة الـ RIB تاعي في الإيميل تعيش"* | *"rani hab ntelecharger mon extrait de RIB svp"* |
| `FEES_INQUIRY` | *"Quels sont les frais annuels de tenue de compte ?"* | *"شحال يقصو مصاريف مسك الحساب كل عام ؟"* | *"les frais de tenue de compte chhal ynaho kol 3am ?"* |

---

## ⚖️ 4. Cadre Réglementaire, Conformité et Sécurité

Le développement d'un chatbot bancaire en Algérie est strictement encadré par des textes législatifs impératifs que le système doit respecter dès sa conception (*Security & Privacy by Design*).

### 4.1 La Loi n° 18-07 relative à la Protection des Données Personnelles

Promulguée le 10 juin 2018 et mise en application sous l'égide de l'**ANPDP** (*Autorité Nationale de Protection des Données à Caractère Personnel*) :
* **Interdiction de Transfert Transfrontalier non autorisé :** Les données bancaires et personnelles identifiables des citoyens algériens ne doivent en aucun cas être transmises en clair vers des serveurs ou API de LLM situés hors du territoire national sans consentement exprès et autorisation de l'ANPDP.
* **Principe de Minimisation des Données :** Le chatbot ne doit manipuler que les données strictement nécessaires au traitement de la requête.
* **Anonymisation et Pseudonymisation Systématique :** Tout numéro de carte de paiement (PAN 16 chiffres), numéro de compte bancaire (RIB 20 chiffres) ou numéro de téléphone doit être masqué avant d'être injecté dans un prompt d'orchestrateur conversationnel.

### 4.2 Directives de la Banque d'Algérie et KYC

* **Règles KYC (*Know Your Customer*) :** Obligation stricte de vérifier l'identité du client avant de délivrer la moindre information confidentielle (solde, relevé) ou d'exécuter une modification d'état (blocage, virement).
* **Authentification Forte à Deux Facteurs (2FA) :** Toute opération de Niveau 2 (transactionnelle) doit requérir la saisie d'un code OTP (*One-Time Password*) transmis sur le canal SMS vérifié du client, avec un délai de validité court (180 secondes).
* **Non-Engagement Légal du Moteur IA :** Le chatbot informatif (Niveau 1) doit systématiquement comporter une mention légale précisant que les simulations de crédit ou informations tarifaires sont fournies à titre indicatif et que seules les conditions contractuelles signées en agence font foi.

---

## 🔗 Liens vers les Autres Composants du Projet

* Architecture d'isolation multi-tenant et modules de sécurité : **[[02-Architecture-et-Modules]]**
* Préparation du corpus Darija et modèles de NLP spécialisés : **[[03-Datasets-et-IA]]**
* Décisions d'architecture relatives à la Loi 18-07 et au stockage local : **[[05-Decision-Log]]** (ADR-004)
