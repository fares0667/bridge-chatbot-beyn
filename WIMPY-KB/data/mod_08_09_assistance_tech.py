# -*- coding: utf-8 -*-
"""Module 08 & 09: Assistance, Résolution des Problèmes et Documentation Technique / Cas Pratiques."""

ENTRIES = [
    {
        "id": "AST-001",
        "title": "Cas pratique 1 : Impossible de se connecter à Wimpay",
        "category": "Assistance et Résolution des Problèmes",
        "content": (
            "Description : L'utilisateur ne parvient pas à se connecter à son application Wimpay. "
            "Causes possibles : (1) Identifiant ou mot de passe incorrect ; (2) Connexion Internet instable ou absente ; "
            "(3) Abonnement e-banking (ex. BNA.net ou DIGIT BANK BDL) expiré ou non activé ; (4) Tentative de connexion depuis "
            "un autre numéro de téléphone (chaque compte Wimpay est lié à un numéro unique) ; (5) Version obsolète de l'application. "
            "Étapes de diagnostic : Vérifier la connexion Internet (4G/Wi-Fi), vérifier que la carte SIM du numéro enregistré "
            "est active dans le téléphone, vérifier la mise à jour sur Play Store / App Store. "
            "Solution officielle : Utiliser la fonction de réinitialisation du mot de passe si disponible, ou contacter le "
            "centre d'appel / l'agence de sa banque (ex. BNA : 3306 / CEC@bna.dz ; CPA : 021 63 57 88). "
            "Informations à demander à l'utilisateur : Banque émettrice, message d'erreur exact affiché, système (Android/iOS). "
            "Précaution de sécurité : Ne jamais demander son mot de passe, code PIN ou code OTP dans le chat."
        ),
        "keywords": ["connexion impossible", "erreur connexion", "mot de passe", "diagnostic", "Wimpay"],
        "source_url": "https://www.bna.dz/wimpay-bna-interbancaire/",
        "source_name": "BNA / BDL - Documentation officielle Wimpay",
        "publication_date": "2025-07-01",
        "verification_date": "2026-11-30",
        "reliability": "Haute (Procédure basée sur les prérequis officiels)",
        "status": "Confirmé",
    },
    {
        "id": "AST-002",
        "title": "Cas pratique 2 : Code OTP non reçu par SMS lors de l'inscription ou transaction",
        "category": "Assistance et Résolution des Problèmes",
        "content": (
            "Description : L'utilisateur ne reçoit pas le mot de passe à usage unique (OTP) par SMS pour valider son inscription "
            "ou une opération. Causes possibles : (1) Numéro de téléphone communiqué à l'agence différent du numéro actuel ; "
            "(2) Service SMS OTP non activé sur le compte ou la carte CIB ; (3) Saturation réseau opérateur ou mode avion/blocage "
            "SMS commerciaux ; (4) Boîte de réception SMS pleine. "
            "Étapes de diagnostic : Vérifier la couverture réseau mobile, redémarrer le téléphone, vérifier le dossier spam/courrier "
            "indésirable pour l'OTP envoyé par email (cas Pack Wimpay-BNA). "
            "Intervention humaine requise : Si le numéro enregistré en banque a changé ou si le service SMS OTP n'est pas activé, "
            "le client doit se présenter en agence bancaire avec sa pièce d'identité pour mettre à jour son dossier KYC. "
            "Précaution de sécurité : Ne jamais partager un code OTP reçu tardivement avec une tierce personne."
        ),
        "keywords": ["OTP non reçu", "SMS OTP", "activation", "opérateur", "numéro téléphone", "KYC"],
        "source_url": "https://www.bna.dz/particulier-wimpay-bna/",
        "source_name": "BNA - Parcours inscription & KYC",
        "publication_date": "2025-01-01",
        "verification_date": "2026-11-30",
        "reliability": "Haute (Basé sur les parcours officiels BNA)",
        "status": "Confirmé",
    },
    {
        "id": "AST-003",
        "title": "Cas pratique 3 : Transaction en attente, débitée mais non confirmée chez le commerçant",
        "category": "Assistance et Résolution des Problèmes",
        "content": (
            "Description : Le compte du payeur a été débité mais le commerçant n'a pas reçu la confirmation ou la transaction "
            "apparaît « en attente ». Causes possibles : Micro-coupure réseau pendant la validation sur le Switch Mobile SATIM, "
            "dépassement du délai de session QR Code dynamique, ou délai de synchronisation interbancaire. "
            "Étapes de diagnostic : (1) Consulter l'onglet « Transactions » dans l'application Wimpay et sur l'espace e-banking "
            "(ex. BNA.net / BN@tic) pour vérifier le statut réel (validé, rejeté ou en cours) ; (2) Vérifier auprès du commerçant "
            "sur son interface Wimpay Caissier / Marchand si la transaction figure dans son historique. "
            "Solution et intervention humaine : Ne pas repayer immédiatement sans vérification. En cas de débit maintenu sans "
            "prestation, déposer une réclamation officielle (pour la BNA : par email à WIMPAY_Activity_DDM@bna.dz ou en agence) "
            "avec la référence, la date, l'heure et le montant de la transaction. Le commerçant peut également initier un "
            "remboursement directement depuis l'app interbancaire."
        ),
        "keywords": ["transaction en attente", "débité non confirmé", "contestation", "remboursement", "WIMPAY_Activity_DDM@bna.dz"],
        "source_url": "https://www.bna.dz/wimpay-bna-interbancaire/",
        "source_name": "BNA - FAQ Wimpay Interbancaire & Marchand",
        "publication_date": "2025-07-01",
        "verification_date": "2026-11-30",
        "reliability": "Haute (Source primaire officielle BNA)",
        "status": "Confirmé",
    },
    {
        "id": "AST-004",
        "title": "Cas pratique 4 : Téléphone perdu ou volé avec l'application Wimpay installée",
        "category": "Assistance et Résolution des Problèmes",
        "content": (
            "Description : L'utilisateur a perdu son smartphone ou se l'est fait voler alors que l'application Wimpay y était activée. "
            "Risques : Bien que les transactions soient protégées par biométrie (empreinte / Face ID), code PIN et mot de passe, "
            "une action immédiate est impérative pour bloquer l'accès au compte et à la ligne téléphonique. "
            "Procédure d'urgence : (1) Contacter immédiatement son opérateur téléphonique (Mobilis, Djezzy, Ooredoo) pour "
            "suspendre la carte SIM (empêchant la réception des SMS OTP) ; (2) Contacter immédiatement le centre d'appel ou "
            "l'agence de sa banque (ex. BNA : 3306 / 0770 20 33 06 ; CPA : +213 21 63 57 88) pour suspendre l'accès mobile "
            "banking / Wimpay ; (3) Vérifier son historique de transactions via le portail web e-banking. "
            "Intervention humaine obligatoire : Oui, suspension et réactivation après changement de carte SIM ou appareil "
            "nécessitent l'intervention de la banque."
        ),
        "keywords": ["téléphone perdu", "vol", "suspension", "carte SIM", "urgence", "sécurité"],
        "source_url": "https://www.bna.dz/contact/",
        "source_name": "BNA & Pratiques de sécurité bancaire",
        "publication_date": "2025-01-01",
        "verification_date": "2026-11-30",
        "reliability": "Haute (Canaux d'urgence officiels vérifiés)",
        "status": "Confirmé",
    },
    {
        "id": "AST-005",
        "title": "Cas pratique 5 : Application qui plante, ne fonctionne plus ou erreur de scan QR Code",
        "category": "Assistance et Résolution des Problèmes",
        "content": (
            "Description : L'application Wimpay se ferme de façon inopinée, affiche un écran blanc ou ne parvient pas à scanner "
            "le QR Code du commerçant. Causes possibles : (1) Version ancienne de l'application nécessitant une mise à jour ; "
            "(2) Autorisation d'accès à l'appareil photo (caméra) refusée dans les paramètres Android/iOS ; (3) Confusion entre "
            "l'application intrabancaire et la nouvelle application interbancaire (ex. Wimpay-BNA vs WIMPAY DZ BNA) ; "
            "(4) Maintenance temporaire du serveur bancaire ou du Switch SATIM. "
            "Étapes de diagnostic : Vérifier les autorisations caméra, vider le cache (Android), mettre à jour l'application "
            "depuis le store officiel. Vérifier que le commerçant affiche le logo DZ Mob Pay pour les paiements interbancaires. "
            "Intervention humaine : Si le problème persiste après mise à jour, contacter le support technique de sa banque."
        ),
        "keywords": ["bug application", "crash", "scan QR code", "caméra", "mise à jour", "maintenance"],
        "source_url": "https://www.bna.dz/wimpay-bna-interbancaire/",
        "source_name": "BNA - FAQ & Support technique mobile",
        "publication_date": "2025-07-01",
        "verification_date": "2026-11-30",
        "reliability": "Haute",
        "status": "Confirmé",
    },
    {
        "id": "AST-006",
        "title": "Cas pratique 6 : Modification des informations personnelles (téléphone, email, pièce d'identité)",
        "category": "Assistance et Résolution des Problèmes",
        "content": (
            "Description : Le client souhaite changer le numéro de téléphone ou l'adresse email associés à son compte Wimpay, "
            "ou actualiser sa pièce d'identité. Règle confirmée : Chaque compte Wimpay est strictement lié à un seul numéro de "
            "téléphone. Pour des raisons de conformité KYC (Loi 05-01) et de sécurité OTP, la modification des données "
            "d'identification principales ne peut pas être effectuée librement sans vérification par la banque. "
            "Procédure officielle : Le client doit se rapprocher de son agence bancaire gestionnaire muni d'une pièce d'identité "
            "en cours de validité (et justificatifs si changement de situation) pour mettre à jour son dossier client KYC et "
            "réassocier son nouveau numéro de téléphone."
        ),
        "keywords": ["modification informations", "changement numéro", "KYC", "agence bancaire", "email"],
        "source_url": "https://www.bna.dz/kyc/",
        "source_name": "BNA - Page KYC & FAQ Wimpay",
        "publication_date": "2025-07-01",
        "verification_date": "2026-11-30",
        "reliability": "Haute (Sources primaires officielles BNA)",
        "status": "Confirmé",
    },
    {
        "id": "AST-007",
        "title": "Annuaire officiel des canaux d'assistance et réclamations (BNA, CPA, BDL, BEA, BEYN)",
        "category": "Assistance et Résolution des Problèmes",
        "content": (
            "Important : WIMPY ne doit jamais fabriquer de coordonnées d'assistance non vérifiées. Voici les seuls canaux "
            "officiels confirmés publiquement lors de cette recherche : "
            "• BNA (Wimpay-BNA) : Centre d'appel / Relation Client : 3306 ou +213 (0) 770 20 33 06 ; Email général : CEC@bna.dz ; "
            "Email dédié réclamations Wimpay : WIMPAY_Activity_DDM@bna.dz ; DPO/Données personnelles : pdp@bna.dz ; Site : www.bna.dz. "
            "• CPA (Wimpay CPA) : Centre d'appel : +213 (0) 21 63 57 88 / 89 ; Support mobile : +213 (0) 671 02 93 36 ; "
            "Email : contact@cpa-bank.dz ; Site : www.cpa-bank.dz. "
            "• BDL (Wimpay-BDL) : Réclamations via l'agence BDL gestionnaire de compte ; Site : www.bdl.dz. "
            "• BEA (Wimpay BEA) : Réseau d'agences BEA ; Site : www.bea.dz (numéro direct non vérifié publiquement sur page dédiée). "
            "• BEYN (Éditeur B2B) : Pour demandes institutionnelles/partenariats uniquement : connect@beyn.io (https://beyn.io/contact/). "
            "Note : Les particuliers doivent toujours contacter leur banque émettrice, jamais BEYN directement pour un incident de compte."
        ),
        "keywords": ["assistance", "numéro vert", "3306", "CEC@bna.dz", "WIMPAY_Activity_DDM@bna.dz", "contact@cpa-bank.dz"],
        "source_url": "https://www.bna.dz/contact/",
        "source_name": "Sites officiels BNA, CPA, BDL, BEA, BEYN",
        "publication_date": "2026-01-01",
        "verification_date": "2026-11-30",
        "reliability": "Haute (Coordonnées officielles vérifiées)",
        "status": "Confirmé",
    },
    {
        "id": "TEC-001",
        "title": "Architecture technique du paiement mobile QR Code (Statique vs Dynamique) et Switch SATIM",
        "category": "Documentation Technique",
        "content": (
            "Sur le plan technique, Wimpay exploite deux types de QR Codes normalisés : (1) QR Code Statique : identifiant fixe "
            "du commerçant affiché en caisse (le client scanne et saisit manuellement le montant) ; (2) QR Code Dynamique : "
            "généré à la volée pour chaque transaction via l'application Wimpay Caissier ou le portail Marchand, encapsulant "
            "l'identifiant marchand, le montant exact en DZD et la référence de facture. Lorsqu'une opération est interbancaire, "
            "la requête chiffrée transite par l'API de la banque émettrice (architecture SELA / module Mobile Payment de BEYN) "
            "vers le Switch Mobile National de la SATIM (DZ Mob Pay), qui vérifie et route le débit/crédit temps réel vers "
            "la banque bénéficiaire."
        ),
        "keywords": ["QR Code statique", "QR Code dynamique", "Switch SATIM", "architecture technique", "API", "DZD"],
        "source_url": "https://www.bna.dz/wimpay-bna-interbancaire/",
        "source_name": "BNA, BDL & BEYN Documentation publique",
        "publication_date": "2025-07-01",
        "verification_date": "2026-11-30",
        "reliability": "Haute (Synthèse technique vérifiée)",
        "status": "Confirmé",
    },
    {
        "id": "TEC-002",
        "title": "Spécifications d'intégration RAG et garde-fous pour le chatbot WIMPY",
        "category": "Documentation Technique",
        "content": (
            "Pour exploiter cette base de connaissances dans un système RAG (Retrieval-Augmented Generation) : "
            "(1) Chaque chunk est indexé avec ses métadonnées obligatoires (id, category, reliability, status, source_url) ; "
            "(2) Le moteur RAG doit prioriser les entrées au statut « Confirmé » ou « En vigueur » et appliquer un seuil de "
            "similarité cosinus minimal afin d'éviter toute hallucination ; (3) En cas d'absence de réponse vérifiée (ex. tarif "
            "spécifique d'une banque non publié publiquement), WIMPY doit répondre explicitement que l'information n'est pas "
            "disponible publiquement et orienter l'utilisateur vers son agence ou le centre d'appel officiel ; (4) Conformément "
            "à la Loi 18-07/25-11, aucun RIB complet, numéro de carte CIB ou OTP saisi par l'utilisateur ne doit être envoyé "
            "au LLM sans masquage PII préalable."
        ),
        "keywords": ["RAG", "ChromaDB", "métadonnées", "anti-hallucination", "PII masking", "WIMPY"],
        "source_url": "https://beyn.io/privacy-policy/",
        "source_name": "Spécification Architecture WIMPY PFE BEYN",
        "publication_date": "2026-11-30",
        "verification_date": "2026-11-30",
        "reliability": "Haute (Spécification technique du projet)",
        "status": "Confirmé",
    },
]
