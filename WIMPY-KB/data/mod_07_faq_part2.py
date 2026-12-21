# -*- coding: utf-8 -*-
"""Module 07 (Partie 2/2): FAQ Massive WIMPY - Catégories 11 à 20."""

FAQ_PART2 = [
    # --- 11. Confidentialité ---
    {
        "id": "FAQ-024",
        "title": "Comment mes données personnelles sont-elles protégées sur Wimpay et chez BEYN ?",
        "category": "FAQ - 11. Confidentialité",
        "variants": [
            "Quels sont mes droits sur mes données personnelles ?",
            "Wimpay respecte-t-elle la Loi 18-07 ?",
            "Qui contacter pour la protection des données ?"
        ],
        "answer": (
            "Les traitements de données par BEYN et par les banques partenaires sont soumis à la loi algérienne n° 18-07 "
            "(modifiée par la loi n° 25-11 de 2025) sous le contrôle de l'ANPDP. Vous disposez d'un droit d'information, "
            "d'accès, de rectification, d'effacement et d'opposition. Pour exercer ces droits auprès de BEYN (concernant le site "
            "beyn.io), écrivez à connect@beyn.io ; pour la BNA (données bancaires), écrivez à pdp@bna.dz."
        ),
        "keywords": ["Loi 18-07", "Loi 25-11", "ANPDP", "confidentialité", "pdp@bna.dz", "connect@beyn.io"],
        "source_url": "https://www.bna.dz/politique-de-protection-des-donnees-a-caractere-personnel/",
        "source_name": "BNA & BEYN Politiques de confidentialité",
        "publication_date": "2026-07-01",
        "verification_date": "2026-11-30",
        "reliability": "Haute",
        "status": "Confirmé",
    },

    # --- 12. Tarification ---
    {
        "id": "FAQ-025",
        "title": "Combien coûte l'abonnement et l'utilisation de Wimpay-BNA ?",
        "category": "FAQ - 12. Tarification",
        "variants": [
            "Wimpay BNA est-elle gratuite ?",
            "Quels sont les frais de transfert interbancaire sur Wimpay BNA ?",
            "Chhal ynaho les frais f Wimpay BNA ?"
        ],
        "answer": (
            "Selon la tarification officielle publiée par la BNA pour WIMPAY-BNA Interbancaire : les frais d'abonnement "
            "annuels sont de 60 DA/an pour les particuliers et de 150 DA/an pour les commerçants (Wimpay-BNA Marchand). "
            "Le transfert d'argent intrabancaire est gratuit. Le transfert interbancaire est facturé 05 DA par transaction au "
            "donneur d'ordre. Les paiements et remboursements (intra et interbancaires) sont gratuits durant toute l'année 2025 "
            "(Loi des Finances 2025), puis facturés 05 DA au commerçant au-delà."
        ),
        "keywords": ["tarif BNA", "60 DA", "150 DA", "05 DA", "gratuit", "commission"],
        "source_url": "https://www.bna.dz/wimpay-bna-interbancaire/",
        "source_name": "BNA",
        "publication_date": "2025-07-01",
        "verification_date": "2026-11-30",
        "reliability": "Haute",
        "status": "Confirmé",
    },
    {
        "id": "FAQ-026",
        "title": "Combien coûte Wimpay-BDL ?",
        "category": "FAQ - 12. Tarification",
        "variants": [
            "Quel est le tarif de Wimpay BDL ?",
            "Est-ce que l'abonnement Wimpay BDL est payant ?"
        ],
        "answer": (
            "Selon la fiche officielle de la BDL, l'abonnement à Wimpay-BDL est gratuit. La commission consommateur est "
            "gratuite (alignée sur le virement e-banking intra-BDL). La commission marchand est de 5 DA et la commission "
            "coopérative BDL est de 0 DA."
        ),
        "keywords": ["tarif BDL", "gratuit", "5 DA", "commission marchand"],
        "source_url": "https://www.bdl.dz/wimpay-bdl/",
        "source_name": "BDL",
        "publication_date": "2024-01-01",
        "verification_date": "2026-11-30",
        "reliability": "Haute",
        "status": "Confirmé",
    },
    {
        "id": "FAQ-027",
        "title": "Quels sont les tarifs exacts de Wimpay BEA, CPA, CNEP et Al Salam Bank ?",
        "category": "FAQ - 12. Tarification",
        "variants": [
            "Combien coûte Wimpay CPA ou Wimpay BEA ?",
            "Quelles commissions applique Al Salam Bank sur Wimpay ?"
        ],
        "answer": (
            "Les grilles tarifaires chiffrées détaillées propres à la BEA, au CPA, à la CNEP-Banque et à Al Salam Bank "
            "ne sont pas intégralement publiées sur leurs pages publiques Wimpay consultées. Chaque banque fixe sa politique "
            "tarifaire dans sa brochure officielle « Conditions de Banque ». Veuillez consulter le site officiel ou votre "
            "agence bancaire pour connaître le tarif exact applicable à votre compte."
        ),
        "keywords": ["tarifs BEA", "tarifs CPA", "tarifs CNEP", "Conditions de banque", "information non publiée"],
        "source_url": "https://www.cpa-bank.dz/",
        "source_name": "Politique de transparence WIMPY",
        "publication_date": "2026-11-30",
        "verification_date": "2026-11-30",
        "reliability": "Haute (Absence de fabrication de données)",
        "status": "Information spécifique non publiée publiquement",
    },

    # --- 13. Plafonds ---
    {
        "id": "FAQ-028",
        "title": "Quel est le plafond de paiement et de transfert sur Wimpay ?",
        "category": "FAQ - 13. Plafonds",
        "variants": [
            "Chhal le plafond ta3 Wimpay par jour ?",
            "Quel est le montant maximum d'une transaction Wimpay BNA ou BDL ?",
            "Combien je peux payer au maximum avec Wimpay ?"
        ],
        "answer": (
            "Le plafond varie selon la banque émettrice : "
            "• Chez la BNA (Wimpay-BNA Interbancaire et paiement de factures) : le montant maximum autorisé est de 50 000 DA "
            "par transaction et par jour. "
            "• Chez la BDL (Wimpay-BDL) : la transaction autorisée est plafonnée à 20 000 DA par jour. "
            "Pour les autres banques (BEA, CPA, CNEP, Al Salam), vérifiez le plafond exact dans vos paramètres applicatifs "
            "ou auprès de votre agence."
        ),
        "keywords": ["plafond", "50 000 DA", "20 000 DA", "limite journalière", "BNA", "BDL"],
        "source_url": "https://www.bna.dz/wimpay-bna-interbancaire/",
        "source_name": "BNA & BDL",
        "publication_date": "2025-07-01",
        "verification_date": "2026-11-30",
        "reliability": "Haute",
        "status": "Confirmé",
    },

    # --- 14. Partenaires ---
    {
        "id": "FAQ-029",
        "title": "Quelles banques algériennes proposent Wimpay ?",
        "category": "FAQ - 14. Partenaires",
        "variants": [
            "Quelles sont les banques partenaires de BEYN pour Wimpay ?",
            "Est-ce que ma banque utilise Wimpay ?",
            "La BADR ou Algérie Poste utilisent-elles Wimpay ?"
        ],
        "answer": (
            "Les banques dont l'application Wimpay est officiellement confirmée sont : la BNA (Wimpay-BNA / Wimpay DZ BNA), "
            "la BDL (Wimpay-BDL), la BEA (Wimpay BEA), le CPA (Wimpay CPA), la CNEP-Banque (Wimpay CNEP) et Al Salam Bank "
            "Algérie (Wimpay Al Salam Bank). À l'inverse, la BADR utilise sa propre application MyBADR et Algérie Poste utilise "
            "BaridiMob (bien qu'interopérables sur le réseau national DZ Mob Pay / SATIM)."
        ),
        "keywords": ["banques partenaires", "BNA", "BDL", "BEA", "CPA", "CNEP", "Al Salam", "MyBADR", "BaridiMob"],
        "source_url": "https://beyn.io/",
        "source_name": "BEYN & Stores officiels",
        "publication_date": "2026-01-01",
        "verification_date": "2026-11-30",
        "reliability": "Haute",
        "status": "Confirmé",
    },

    # --- 15. Assistance ---
    {
        "id": "FAQ-030",
        "title": "Comment contacter le service client pour un problème Wimpay ?",
        "category": "FAQ - 15. Assistance",
        "variants": [
            "Quel est le numéro du service client Wimpay ?",
            "Qui appeler en cas de problème avec Wimpay ?",
            "Puis-je contacter BEYN pour un blocage de mon compte Wimpay ?"
        ],
        "answer": (
            "En tant que client particulier ou commerçant, vous devez toujours contacter votre banque (jamais BEYN, qui est "
            "l'éditeur technique B2B). Canaux officiels confirmés : "
            "• BNA : Centre d'appel 3306 ou +213 (0) 770 20 33 06, email CEC@bna.dz, réclamations Wimpay : WIMPAY_Activity_DDM@bna.dz. "
            "• CPA : +213 (0) 21 63 57 88 / 89, support mobile +213 (0) 671 02 93 36, email contact@cpa-bank.dz. "
            "• BDL & BEA : Rapprochez-vous de votre agence gestionnaire ou du portail officiel de la banque."
        ),
        "keywords": ["assistance", "3306", "CEC@bna.dz", "contact@cpa-bank.dz", "service client"],
        "source_url": "https://www.bna.dz/contact/",
        "source_name": "BNA & CPA",
        "publication_date": "2025-07-01",
        "verification_date": "2026-11-30",
        "reliability": "Haute",
        "status": "Confirmé",
    },

    # --- 16. Problèmes techniques ---
    {
        "id": "FAQ-031",
        "title": "Pourquoi je ne reçois pas le code OTP par SMS ?",
        "category": "FAQ - 16. Problèmes techniques",
        "variants": [
            "Le SMS de confirmation n'arrive pas",
            "Ma wasnich le code OTP par SMS, wach ndir ?",
            "Problème de réception OTP Wimpay"
        ],
        "answer": (
            "Vérifiez d'abord que votre couverture réseau mobile est bonne et que la carte SIM dans votre téléphone correspond "
            "bien au numéro unique déclaré à votre banque. Si vous êtes souscrit via Pack Wimpay-BNA, vérifiez aussi vos emails "
            "(y compris les spams). Si votre numéro a changé ou si l'option SMS OTP n'est pas activée sur votre compte/carte CIB, "
            "vous devez vous rendre en agence pour actualiser votre dossier."
        ),
        "keywords": ["OTP", "SMS", "problème technique", "réseau", "agence"],
        "source_url": "https://www.bna.dz/particulier-wimpay-bna/",
        "source_name": "BNA",
        "publication_date": "2025-01-01",
        "verification_date": "2026-11-30",
        "reliability": "Haute",
        "status": "Confirmé",
    },
    {
        "id": "FAQ-032",
        "title": "Que faire si l'application Wimpay ne scanne pas le QR Code ou plante ?",
        "category": "FAQ - 16. Problèmes techniques",
        "variants": [
            "La caméra ne scanne pas le QR code Wimpay",
            "L'application Wimpay se ferme toute seule"
        ],
        "answer": (
            "Assurez-vous d'avoir autorisé l'accès à l'appareil photo pour l'application Wimpay dans les réglages Android/iOS, "
            "vérifiez votre connexion Internet et mettez à jour l'application depuis Google Play ou l'App Store. Vérifiez aussi "
            "que vous utilisez la version interbancaire si le commerçant appartient à une autre banque."
        ),
        "keywords": ["QR Code", "caméra", "crash", "mise à jour"],
        "source_url": "https://www.bna.dz/wimpay-bna-interbancaire/",
        "source_name": "BNA",
        "publication_date": "2025-07-01",
        "verification_date": "2026-11-30",
        "reliability": "Haute",
        "status": "Confirmé",
    },

    # --- 17. Réclamations ---
    {
        "id": "FAQ-033",
        "title": "Comment déposer une réclamation officielle suite à un incident sur Wimpay ?",
        "category": "FAQ - 17. Réclamations",
        "variants": [
            "Comment contester une transaction Wimpay ?",
            "Quelle est l'adresse email de réclamation Wimpay BNA ?"
        ],
        "answer": (
            "Conformément au Règlement n° 25-03 de la Banque d'Algérie, chaque banque dispose d'un mécanisme de traitement "
            "des réclamations. Pour Wimpay-BNA, vous pouvez adresser votre réclamation par email à WIMPAY_Activity_DDM@bna.dz "
            "ou vous présenter auprès de votre agence bancaire avec les justificatifs de l'opération (date, montant, référence). "
            "Pour les autres banques, adressez-vous à votre agence ou au service réclamations officiel de votre établissement."
        ),
        "keywords": ["réclamation", "contestation", "WIMPAY_Activity_DDM@bna.dz", "Règlement 25-03"],
        "source_url": "https://www.bna.dz/wimpay-bna-interbancaire/",
        "source_name": "BNA & Banque d'Algérie",
        "publication_date": "2025-07-01",
        "verification_date": "2026-11-30",
        "reliability": "Haute",
        "status": "Confirmé",
    },

    # --- 18. Réglementation ---
    {
        "id": "FAQ-034",
        "title": "Quels sont les plafonds réglementaires des comptes de paiement PSP en Algérie (Instruction 06-2025) ?",
        "category": "FAQ - 18. Réglementation",
        "variants": [
            "Quels sont les 3 niveaux de comptes de paiement de la Banque d'Algérie ?",
            "Que dit l'Instruction 06-2025 sur les PSP ?"
        ],
        "answer": (
            "L'Instruction n° 06-2025 du 17 août 2025 de la Banque d'Algérie (complétant le Règlement n° 25-02 et la Loi n° 23-09) "
            "définit trois niveaux de comptes de paiement ouverts à distance auprès des PSP : Niveau 1 (solde max 100 000 DA, "
            "fiche d'identification), Niveau 2 (solde max 500 000 DA, pièce d'identité + justificatif de revenus) et Niveau 3 "
            "(solde max 1 000 000 DA, avec entretien par visioconférence). Un compte de cantonnement protège les fonds des clients."
        ),
        "keywords": ["Instruction 06-2025", "PSP", "100 000 DA", "500 000 DA", "1 000 000 DA", "visioconférence"],
        "source_url": "https://www.bank-of-algeria.dz/",
        "source_name": "Banque d'Algérie",
        "publication_date": "2025-08-17",
        "verification_date": "2026-11-30",
        "reliability": "Haute",
        "status": "En vigueur",
    },
    {
        "id": "FAQ-035",
        "title": "Quel est le rôle du GIE Monétique et de la SATIM dans les paiements mobiles ?",
        "category": "FAQ - 18. Réglementation",
        "variants": [
            "Quelle différence entre SATIM et GIE Monétique ?",
            "C'est quoi DZ Mob Pay ?"
        ],
        "answer": (
            "Le GIE Monétique (créé en juin 2014, composé de 18 banques + Algérie Poste, avec la Banque d'Algérie comme membre "
            "non adhérent) est l'organe de régulation, de normalisation et d'homologation du système monétique algérien. "
            "La SATIM est l'opérateur technique qui gère les infrastructures de routage, notamment le Switch Mobile National "
            "qui permet l'interopérabilité interbancaire DZ Mob Pay."
        ),
        "keywords": ["GIE Monétique", "SATIM", "DZ Mob Pay", "régulation"],
        "source_url": "https://www.giemonetique.dz/qui-sommes-nous/gie-monetique/",
        "source_name": "GIE Monétique",
        "publication_date": "2025-01-01",
        "verification_date": "2026-11-30",
        "reliability": "Haute",
        "status": "Confirmé",
    },

    # --- 19. Questions commerciales ---
    {
        "id": "FAQ-036",
        "title": "Comment une banque ou institution financière peut-elle demander une démo à BEYN ?",
        "category": "FAQ - 19. Questions commerciales",
        "variants": [
            "Comment contacter l'équipe commerciale de BEYN ?",
            "Je représente une banque et je veux déployer SELA, KANTARA ou Wimpay"
        ],
        "answer": (
            "Les institutions financières souhaitant une démonstration des solutions SELA (Retail Banking), KANTARA "
            "(Corporate Banking) ou Mobile Payment (Wimpay) peuvent contacter directement BEYN par email à connect@beyn.io "
            "ou via le formulaire officiel sur https://beyn.io/contact/."
        ),
        "keywords": ["démo", "B2B", "connect@beyn.io", "commercial", "SELA", "KANTARA"],
        "source_url": "https://beyn.io/contact/",
        "source_name": "Site officiel BEYN",
        "publication_date": "2026-01-01",
        "verification_date": "2026-11-30",
        "reliability": "Haute",
        "status": "Confirmé",
    },
    {
        "id": "FAQ-037",
        "title": "Comment un commerçant algérien peut-il accepter les paiements Wimpay ?",
        "category": "FAQ - 19. Questions commerciales",
        "variants": [
            "Je suis commerçant, comment installer Wimpay dans mon magasin ?",
            "Comment obtenir Wimpay Marchand et Caissier ?"
        ],
        "answer": (
            "Le commerçant doit détenir un compte courant professionnel auprès d'une banque partenaire proposant Wimpay "
            "(BNA, BDL, BEA, CPA, CNEP, Al Salam Bank) et signer une convention d'adhésion au service Marchand en agence. "
            "Il reçoit ensuite ses accès au portail Marchand (ex. https://wim-bna.ebankingservices.net/login pour la BNA) et "
            "peut installer l'application Caissier sur les smartphones de ses vendeurs sans nécessiter de TPE physique."
        ),
        "keywords": ["commerçant", "Wimpay Marchand", "sans TPE", "encaissement"],
        "source_url": "https://www.bna.dz/prowimpay-bna-marchand/",
        "source_name": "BNA",
        "publication_date": "2025-08-01",
        "verification_date": "2026-11-30",
        "reliability": "Haute",
        "status": "Confirmé",
    },

    # --- 20. Questions générales ---
    {
        "id": "FAQ-038",
        "title": "Wimpay fonctionne-t-elle 24h/24 et 7j/7 ?",
        "category": "FAQ - 20. Questions générales",
        "variants": [
            "Peut-on utiliser Wimpay le week-end et la nuit ?",
            "Quels sont les horaires de disponibilité de Wimpay ?"
        ],
        "answer": (
            "Oui. Selon les spécifications officielles (confirmées notamment par la BNA), le service Wimpay est disponible "
            "24 heures sur 24 et 7 jours sur 7, sous réserve de disposer d'une connexion Internet et hors opérations "
            "exceptionnelles de maintenance technique."
        ),
        "keywords": ["disponibilité", "24h/24", "7j/7", "horaires"],
        "source_url": "https://www.bna.dz/wimpay-bna-interbancaire/",
        "source_name": "BNA",
        "publication_date": "2025-07-01",
        "verification_date": "2026-11-30",
        "reliability": "Haute",
        "status": "Confirmé",
    },
    {
        "id": "FAQ-039",
        "title": "Combien de chiffres contient un RIB algérien et quelle est sa structure ?",
        "category": "FAQ - 20. Questions générales",
        "variants": [
            "Comment est composé un RIB en Algérie ?",
            "Quelle différence entre RIB et IBAN algérien ?"
        ],
        "answer": (
            "Un RIB algérien comporte exactement 20 chiffres : Code Banque (3 chiffres, ex. 001 BNA, 002 BEA, 004 CPA, 005 BDL, "
            "006 CNEP, 007 Algérie Poste) + Code Agence (5 chiffres) + Numéro de Compte (10 chiffres) + Clé RIB (2 chiffres). "
            "L'IBAN algérien compte 24 caractères : il ajoute le préfixe « DZ » suivi de 2 chiffres de contrôle devant les 20 chiffres du RIB."
        ),
        "keywords": ["RIB", "IBAN", "20 chiffres", "24 caractères", "code banque"],
        "source_url": "https://www.bank-of-algeria.dz/",
        "source_name": "Norme interbancaire Banque d'Algérie",
        "publication_date": "2024-01-01",
        "verification_date": "2026-11-30",
        "reliability": "Haute",
        "status": "Confirmé",
    },
]
