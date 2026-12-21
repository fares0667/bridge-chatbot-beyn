# -*- coding: utf-8 -*-
"""Module 06: Sécurité, Confidentialité et Lutte contre la Fraude."""

ENTRIES = [
    {
        "id": "SEC-001",
        "title": "Mécanismes de sécurité intégrés dans Wimpay (Biométrie, PIN, OTP, Switch SATIM)",
        "category": "Sécurité et Confidentialité",
        "content": (
            "La sécurité des applications Wimpay repose sur plusieurs couches : (1) Enrôlement vérifié par double facteur "
            "(identifiants e-banking ou validation en agence + OTP reçu par SMS sur le numéro unique rattaché au compte + "
            "email d'activation) ; (2) Code PIN personnel et mot de passe ; (3) Validation des transactions par données "
            "biométriques (empreinte digitale ou reconnaissance faciale Face ID) ; (4) Transport et commutation des flux "
            "interbancaires via le Switch Mobile National sécurisé de la SATIM, conforme aux normes de sécurité du GIE Monétique ; "
            "(5) Unicité du numéro de téléphone lié au compte Wimpay pour éviter les usurpations multi-terminaux."
        ),
        "keywords": ["sécurité", "biométrie", "Face ID", "empreinte digitale", "OTP", "PIN", "SATIM", "GIE Monétique"],
        "source_url": "https://www.bna.dz/wimpay-bna-interbancaire/",
        "source_name": "Banque Nationale d'Algérie (BNA)",
        "publication_date": "2025-07-01",
        "verification_date": "2026-11-30",
        "reliability": "Haute (Source primaire officielle BNA)",
        "status": "Confirmé",
    },
    {
        "id": "SEC-002",
        "title": "Politique de confidentialité de BEYN (beyn.io) et conformité Loi 18-07",
        "category": "Sécurité et Confidentialité",
        "content": (
            "Dans sa Politique de Confidentialité (mise à jour juillet 2026), BEYN s'engage à protéger la vie privée "
            "conformément à la loi algérienne n° 18-07 du 10 juin 2018. Sur son site vitrine beyn.io, seules les données "
            "transmises volontairement via le formulaire de contact (nom, prénom, email, message) sont collectées afin de "
            "répondre aux demandes commerciales ou envoyer des actualités avec consentement. Les utilisateurs disposent des "
            "droits d'accès, de rectification, d'effacement et d'opposition en écrivant à connect@beyn.io."
        ),
        "keywords": ["confidentialité", "BEYN", "Loi 18-07", "données personnelles", "connect@beyn.io", "droits"],
        "source_url": "https://beyn.io/privacy-policy/",
        "source_name": "Site officiel BEYN - Politique de Confidentialité",
        "publication_date": "2026-07-01",
        "verification_date": "2026-11-30",
        "reliability": "Haute (Source primaire officielle)",
        "status": "Confirmé",
    },
    {
        "id": "SEC-003",
        "title": "Politique de protection des données personnelles bancaires (exemple officiel BNA)",
        "category": "Sécurité et Confidentialité",
        "content": (
            "Les banques partenaires (comme la BNA via sa Politique de Protection des Données à Caractère Personnel) "
            "collectent les données d'identification, coordonnées bancaires, historiques de transactions, données de diligence "
            "LCB-FT et journaux techniques dans le strict respect de la Loi n° 18-07. Le client dispose des droits à "
            "l'information, d'accès, de rectification et d'opposition. Pour la BNA, le Représentant du Responsable de "
            "Traitement (DPO / PDP) est joignable à l'adresse officielle pdp@bna.dz. Les données ne sont partagées qu'avec "
            "des prestataires de confiance habilités ou les autorités publiques/Banque d'Algérie sur réquisition légale."
        ),
        "keywords": ["pdp@bna.dz", "protection données", "BNA", "Loi 18-07", "LCB-FT", "droits client"],
        "source_url": "https://www.bna.dz/politique-de-protection-des-donnees-a-caractere-personnel/",
        "source_name": "Banque Nationale d'Algérie (BNA)",
        "publication_date": "2025-01-01",
        "verification_date": "2026-11-30",
        "reliability": "Haute (Source primaire officielle BNA)",
        "status": "Confirmé",
    },
    {
        "id": "SEC-004",
        "title": "Prévention contre la fraude, le phishing et l'ingénierie sociale",
        "category": "Sécurité et Confidentialité",
        "content": (
            "Conformément aux recommandations officielles de prévention contre la fraude sur Internet publiées par les banques "
            "algériennes (notamment le guide BNA « Fraude et escroquerie via Internet ») et aux bonnes pratiques de sécurité "
            "monétique : (1) Ne jamais communiquer son code OTP SMS, son code PIN, son mot de passe Wimpay ou les 16 chiffres / "
            "CVV de sa carte CIB à un tiers (même se présentant comme agent bancaire) ; (2) Vérifier systématiquement le nom du "
            "bénéficiaire et le montant avant de valider un QR Code ; (3) Ne télécharger les applications Wimpay que depuis "
            "Google Play Store, Apple App Store ou les liens officiels de sa banque ; (4) Signaler immédiatement toute perte "
            "de téléphone ou opération suspecte à son agence bancaire."
        ),
        "keywords": ["fraude", "phishing", "OTP", "code PIN", "vigilance", "escroquerie", "bonnes pratiques"],
        "source_url": "https://www.bna.dz/wp-content/uploads/2025/05/Fraude-et-lescroquerie-via-Internet-V25-05-FR.pdf",
        "source_name": "BNA - Guide Prévention Fraude Internet",
        "publication_date": "2025-05-01",
        "verification_date": "2026-11-30",
        "reliability": "Haute (Publication officielle BNA)",
        "status": "Confirmé",
    },
]
