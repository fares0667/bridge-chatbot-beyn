# -*- coding: utf-8 -*-
"""Module 02: WIMPAY - Fonctionnalités, Utilisation, Tarifs, Plafonds et Déclinaisons."""

ENTRIES = [
    {
        "id": "WMP-001",
        "title": "Présentation générale de WIMPAY et modèle en marque blanche",
        "category": "Wimpay - Fonctionnalités et Utilisation",
        "content": (
            "WIMPAY est une solution de paiement mobile sans contact basée sur la technologie des QR Codes intelligents "
            "(statiques et dynamiques), développée technologiquement par BEYN (lancement initial en mars 2021 avec la BNA). "
            "Elle fonctionne selon un modèle en marque blanche : chaque banque partenaire déploie sa propre application mobile "
            "sous sa marque (Wimpay-BNA / Wimpay DZ BNA, Wimpay-BDL, Wimpay BEA, Wimpay CPA, Wimpay CNEP, Wimpay Al Salam Bank), "
            "connectée depuis 2024-2025 au Switch Mobile National de la SATIM (écosystème DZ Mob Pay) pour garantir "
            "l'interopérabilité interbancaire. L'application se décline généralement en une version Particulier (Payeur) "
            "et une version Professionnel / Marchand / Caissier pour les encaissements en point de vente."
        ),
        "keywords": ["Wimpay", "présentation", "marque blanche", "QR Code", "SATIM", "DZ Mob Pay", "interopérabilité"],
        "source_url": "https://beyn.io/mobile-payment/",
        "source_name": "BEYN & BNA - Pages officielles Wimpay",
        "publication_date": "2025-07-01",
        "verification_date": "2026-11-30",
        "reliability": "Haute (Sources primaires officielles)",
        "status": "Confirmé",
    },
    {
        "id": "WMP-002",
        "title": "WIMPAY-BNA Intrabancaire : Éligibilité et fonctionnalités",
        "category": "Wimpay - Fonctionnalités et Utilisation",
        "content": (
            "Wimpay-BNA (version intrabancaire, packages com.beyn.bna.wimpay.customer sur Android et id1543884517 sur iOS) "
            "est destiné aux clients de la Banque Nationale d'Algérie remplissant l'une des trois conditions suivantes : "
            "(1) être abonné au service BNA.net ; OU (2) être abonné au service Pack WIMPAY-BNA ; OU (3) être détenteur "
            "d'une carte interbancaire CIB et utilisateur du service SMS OTP pour l'e-paiement. Les fonctionnalités confirmées "
            "sont : paiement par QR Code chez les commerçants BNA, virements entre utilisateurs WIMPAY-BNA, demande d'argent "
            "à un autre utilisateur, gestion du budget, consultation du solde, consultation de l'historique des transactions, "
            "et paiement de factures et services (SONELGAZ, AADL, Algérie Télécom, Mobilis, Djezzy, Assurance AGLIC)."
        ),
        "keywords": ["Wimpay-BNA", "intrabancaire", "éligibilité", "BNA.net", "CIB", "factures", "SONELGAZ", "AADL"],
        "source_url": "https://www.bna.dz/particulier-wimpay-bna/",
        "source_name": "Banque Nationale d'Algérie (BNA)",
        "publication_date": "2025-01-01",
        "verification_date": "2026-11-30",
        "reliability": "Haute (Source primaire officielle BNA)",
        "status": "Confirmé",
    },
    {
        "id": "WMP-003",
        "title": "WIMPAY-BNA : Les 3 procédures officielles d'inscription et d'activation",
        "category": "Wimpay - Fonctionnalités et Utilisation",
        "content": (
            "L'inscription à Wimpay-BNA (intrabancaire) requiert la signature préalable d'une convention d'adhésion selon le "
            "modèle BNA (selon le canal) et suit trois parcours distincts : "
            "1) Client abonné BNA.net : télécharger l'app, saisir l'identifiant et le mot de passe BNA.net, renseigner les "
            "informations client, définir un code personnel, accepter les CGU et valider par code OTP reçu par SMS ou email. "
            "2) Client abonné Pack WIMPAY-BNA (gratuit pour détenteur de compte chèque) : création en agence par le chargé de "
            "clientèle avec téléphone et email valides ; réception d'un email contenant un code à usage unique ; saisie dans "
            "l'application + saisie d'un OTP reçu par SMS ; acceptation des CGU ; création d'un code PIN et mot de passe. "
            "3) Porteur de carte CIB avec SMS OTP : choisir le mode « Par carte », saisir les 6 premiers chiffres, les 4 derniers "
            "chiffres et la date d'expiration de la carte CIB, renseigner le téléphone pour recevoir l'OTP SMS, valider l'OTP, "
            "renseigner les informations client, accepter les CGU et créer le mot de passe WIMPAY."
        ),
        "keywords": ["inscription", "activation", "BNA.net", "Pack WIMPAY", "carte CIB", "OTP", "code PIN"],
        "source_url": "https://www.bna.dz/particulier-wimpay-bna/",
        "source_name": "Banque Nationale d'Algérie (BNA)",
        "publication_date": "2025-01-01",
        "verification_date": "2026-11-30",
        "reliability": "Haute (Source primaire officielle BNA)",
        "status": "Confirmé",
    },
    {
        "id": "WMP-004",
        "title": "WIMPAY-BNA Interbancaire (WIMPAY DZ BNA) : Fonctionnement, tarifs et plafonds",
        "category": "Wimpay - Fonctionnalités et Utilisation",
        "content": (
            "La version interbancaire WIMPAY DZ BNA (Android : com.wimpaybna.customer, iOS : id6740481999) est connectée au "
            "Switch Mobile National SATIM (interopérabilité DZ Mob Pay). Elle s'adresse aux personnes physiques (particuliers, "
            "professions libérales, associations) titulaires d'un compte chèque BNA. L'inscription se fait en 2 étapes : "
            "souscription et signature de convention en agence, puis activation en ligne via mot de passe temporaire. "
            "Fonctionnalités : paiements par QR Code intra et interbancaires (statique/dynamique), transferts d'argent instantanés "
            "par ALIAS (Pseudo) ou RIB vers toute banque connectée, remboursement de paiements effectués, consultation solde/historique. "
            "Tarification officielle BNA : frais d'abonnement annuels de 60 DA/an (particuliers) ; transfert intrabancaire gratuit ; "
            "transfert interbancaire facturé 05 DA/transaction au donneur d'ordre ; paiement et remboursement gratuits toute "
            "l'année 2025 (Loi des Finances 2025), puis 05 DA à la charge du commerçant. Plafond officiel : 50 000 DA par "
            "transaction et par jour. Restriction : un seul numéro de téléphone par compte. Il est possible de conserver les deux "
            "applications (intra et interbancaire) sur le même smartphone."
        ),
        "keywords": ["Wimpay DZ BNA", "interbancaire", "60 DA", "5 DA", "50 000 DA", "plafond", "ALIAS", "Loi de Finances 2025"],
        "source_url": "https://www.bna.dz/wimpay-bna-interbancaire/",
        "source_name": "Banque Nationale d'Algérie (BNA)",
        "publication_date": "2025-07-01",
        "verification_date": "2026-11-30",
        "reliability": "Haute (Source primaire officielle BNA)",
        "status": "Confirmé",
    },
    {
        "id": "WMP-005",
        "title": "WIMPAY-BNA PRO/Store, Marchand et Caissier (Offre Professionnels)",
        "category": "Wimpay - Fonctionnalités et Utilisation",
        "content": (
            "Pour les commerçants, professionnels et entreprises, la BNA propose : "
            "(1) WIMPAY-BNA PRO/Store (com.beyn.bna.wimpay.pro / iOS id1543884672) permettant d'accepter les paiements QR Code, "
            "consulter le solde, gérer plusieurs vendeurs et points de vente et consulter l'historique ; "
            "(2) WIMPAY-BNA Marchand (portail web interbancaire : https://wim-bna.ebankingservices.net/login) offrant "
            "encaissement QR intra et interbancaire, remboursement rapide, suivi du solde pro en temps réel et création/gestion "
            "de comptes caissiers ; "
            "(3) WIMPAY-BNA Caissier (com.beyn.bna.wimpay.cashier / iOS id6741771428), application mobile dédiée aux caissiers "
            "en point de vente pour générer des QR Codes et encaisser. Les frais de souscription annuels pour les clients "
            "commerçants à la version interbancaire sont de 150 DA/an."
        ),
        "keywords": ["Wimpay Marchand", "Wimpay Caissier", "Wimpay PRO", "150 DA", "ebankingservices.net", "encaissement"],
        "source_url": "https://www.bna.dz/prowimpay-bna-marchand/",
        "source_name": "Banque Nationale d'Algérie (BNA)",
        "publication_date": "2025-08-01",
        "verification_date": "2026-11-30",
        "reliability": "Haute (Source primaire officielle BNA)",
        "status": "Confirmé",
    },
    {
        "id": "WMP-006",
        "title": "WIMPAY-BDL : Éligibilité, souscription, tarifs et plafond",
        "category": "Wimpay - Fonctionnalités et Utilisation",
        "content": (
            "Wimpay-BDL est la solution de paiement mobile sans contact par QR Code de la Banque de Développement Local (BDL), "
            "disponible sur Google Play et App Store. Elle est destinée aux clients BDL (particuliers, professionnels et entreprises) "
            "disposant d'un abonnement DIGIT BANK (profil principal) incluant la rubrique d'ordonnancement de virement. "
            "La souscription s'effectue en agence via l'outil OGA ou depuis l'application mobile avec validation en agence. "
            "Comptes concernés : compte chèque (émission/réception/paiement), compte courant professionnel/moral (encaissement), "
            "compte profession libérale (encaissement). Les professionnels et corporates ne peuvent qu'encaisser via Wimpay-BDL. "
            "Durée de validité : illimitée. Tarification BDL : abonnement Wimpay gratuit ; commission consommateur gratuite "
            "(même tarif qu'un virement e-banking intra-BDL) ; commission marchand de 5 DA ; commission coopérative BDL de 0 DA. "
            "Plafond BDL confirmé : 20 000 DA par jour (contre 50 000 DA/jour chez la BNA interbancaire)."
        ),
        "keywords": ["Wimpay-BDL", "BDL", "DIGIT BANK", "OGA", "20 000 DA", "gratuit", "5 DA", "tarification BDL"],
        "source_url": "https://www.bdl.dz/wimpay-bdl/",
        "source_name": "Banque de Développement Local (BDL)",
        "publication_date": "2024-01-01",
        "verification_date": "2026-11-30",
        "reliability": "Haute (Source primaire officielle BDL)",
        "status": "Confirmé",
    },
    {
        "id": "WMP-007",
        "title": "Autres déclinaisons bancaires confirmées : BEA, CPA, CNEP et Al Salam Bank",
        "category": "Wimpay - Fonctionnalités et Utilisation",
        "content": (
            "D'autres banques algériennes déploient officiellement leurs versions de l'application Wimpay sur Google Play et "
            "App Store (généralement en version Client et Caissier) : "
            "• BEA (Banque Extérieure d'Algérie) : WIMPAY BEA (package Android com.beyn.bea.wimpay.customer) et WIMPAY BEA Caissier. "
            "• CPA (Crédit Populaire d'Algérie) : WIMPAY CPA et WIMPAY CPA Caissier. "
            "• CNEP-Banque : WIMPAY CNEP et WIMPAY CNEP Caissier. "
            "• Al Salam Bank Algérie : Wimpay Al Salam Bank et Wimpay Al Salam Bank Caissier (pour les clients abonnés aux "
            "services digitaux de la banque, permettant paiement QR, transfert sans RIB et suivi du budget). "
            "Attention : les plafonds exacts en dinars et grilles tarifaires détaillées propres à la BEA, au CPA, à la CNEP "
            "et à Al Salam Bank n'étant pas publiés en accès libre complet sur leurs pages publiques inspectées, ils doivent "
            "être vérifiés directement dans la brochure « Conditions de Banque » de l'établissement concerné ou en agence."
        ),
        "keywords": ["Wimpay BEA", "Wimpay CPA", "Wimpay CNEP", "Wimpay Al Salam", "com.beyn.bea.wimpay.customer"],
        "source_url": "https://play.google.com/store/apps/",
        "source_name": "Stores officiels & sites institutionnels BEA/CPA/CNEP/Al Salam",
        "publication_date": "2025-01-01",
        "verification_date": "2026-11-30",
        "reliability": "Haute pour l'existence des apps / Non publié pour tarifs exacts hors BNA-BDL",
        "status": "Confirmé (existence) / Partiellement vérifié (tarifs spécifiques)",
    },
    {
        "id": "WMP-008",
        "title": "Compatibilité technique, prérequis matériels et sécurité d'accès Wimpay",
        "category": "Wimpay - Fonctionnalités et Utilisation",
        "content": (
            "Pour utiliser l'application Wimpay (toutes banques confondues), l'utilisateur doit disposer : (1) d'un smartphone "
            "ou d'une tablette sous Android (via Google Play Store) ou iOS (via Apple App Store) doté d'une caméra fonctionnelle "
            "pour le scan de QR Code ; (2) d'une connexion Internet active (Wi-Fi ou données mobiles 3G/4G) ; (3) d'un numéro de "
            "téléphone mobile algérien valide et enregistré auprès de sa banque pour la réception des codes OTP par SMS ; "
            "(4) d'une adresse email valide pour les notifications et codes temporaires d'activation. La validation des transactions "
            "repose sur les données biométriques (empreinte digitale ou reconnaissance faciale Face ID), un code PIN / mot de passe "
            "personnel, ainsi que le routage sécurisé via le Switch Mobile National SATIM."
        ),
        "keywords": ["compatibilité", "Android", "iOS", "smartphone", "biométrie", "Face ID", "empreinte", "OTP"],
        "source_url": "https://www.bna.dz/wimpay-bna-interbancaire/",
        "source_name": "BNA & BDL - Prérequis techniques Wimpay",
        "publication_date": "2025-07-01",
        "verification_date": "2026-11-30",
        "reliability": "Haute (Source primaire officielle)",
        "status": "Confirmé",
    },
    {
        "id": "WMP-009",
        "title": "Gestion du compte, historique, remboursements et réclamations",
        "category": "Wimpay - Fonctionnalités et Utilisation",
        "content": (
            "Depuis l'onglet « Transactions » de l'application Wimpay (et via les portails web associés comme BNA.net ou BN@tic "
            "pour la BNA), le client consulte son solde et l'historique détaillé de ses paiements et transferts en temps réel. "
            "Dans la version interbancaire (et côté Marchand), l'application supporte le remboursement rapide d'un paiement "
            "déjà effectué par le commerçant au profit du payeur. En cas d'incident ou de transaction contestée chez la BNA, "
            "le client doit adresser une réclamation officielle par email à WIMPAY_Activity_DDM@bna.dz ou se rapprocher de son "
            "agence bancaire gestionnaire de compte. Chaque compte Wimpay étant lié à un numéro de téléphone unique, tout "
            "changement de numéro doit être effectué via l'agence bancaire."
        ),
        "keywords": ["historique", "solde", "remboursement", "réclamation", "WIMPAY_Activity_DDM@bna.dz", "contestation"],
        "source_url": "https://www.bna.dz/wimpay-bna-interbancaire/",
        "source_name": "Banque Nationale d'Algérie (BNA)",
        "publication_date": "2025-07-01",
        "verification_date": "2026-11-30",
        "reliability": "Haute (Source primaire officielle BNA)",
        "status": "Confirmé",
    },
]
