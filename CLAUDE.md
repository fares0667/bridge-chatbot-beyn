# Directives Système Agent IA - PFE BEYN Algérie

Ce fichier s'applique obligatoirement à **tout agent IA** (Claude Code, Cursor, Antigravity, Copilot, etc.) et à tout développeur intervenant dans ce workspace.

---

## 📌 1. Protocole de Démarrage Obligatoire (Début de Session)

Avant de proposer une solution, d'écrire ou de modifier le moindre code, l'agent IA **DOIT IMPÉRATIVEMENT** :
1. **Lire et charger en mémoire le MOC Central :** `PFE-BEYN-Chatbot/00-INDEX-PFE-BEYN.md` pour appréhender la vision globale, les tenants supportés et l'état courant du projet.
2. **Lire le Registre des Décisions Techniques :** `PFE-BEYN-Chatbot/05-Decision-Log.md` pour respecter scrupuleusement les choix d'architecture validés (ADR-001 à ADR-009) et ne jamais proposer de solutions en contradiction avec ces décisions.
3. **Consulter le contexte métier monétique algérien :** `PFE-BEYN-Chatbot/01-Contexte-Metier-Algerie.md` pour tout ce qui touche aux paiements (CIB, Edahabia, SATIM, WimPay), au format des identifiants bancaires (RIB 20 chiffres) et au traitement linguistique (Darija / Arabizi).

---

## ⚙️ 2. Protocole de Mise à Jour Continue (Pendant & Fin de Session)

* **Traçabilité de l'avancement :** À chaque nouvelle fonctionnalité, test, script ou composant codé avec succès, l'agent IA **DOIT AUTOMATIQUEMENT** mettre à jour `PFE-BEYN-Chatbot/04-Roadmap-16-Semaines.md` en cochant la case correspondante (`- [x]`) et en ajustant le pourcentage d'avancement de la phase concernée.
* **Nouvel arbitrage technique :** Tout nouveau choix d'implémentation significatif (changement de librairie, nouveau modèle, protocole d'échange) doit faire l'objet d'un nouvel ADR rédigé dans `PFE-BEYN-Chatbot/05-Decision-Log.md`.

---

## 🛡️ 3. Règles d'Architecture et de Sécurité Inviolables

1. **Architecture Hybride Découplée :** Ne jamais laisser un LLM décider directement d'une action sur un compte bancaire. Les opérations transactionnelles (solde, blocage de carte, virement) doivent obligatoirement passer par une classification d'intention stricte, une validation 2FA OTP et un appel d'API vers le Mock Core Banking.
2. **Conformité Loi 18-07 & Masquage PII :** Aucune donnée bancaire sensible en clair (numéro de carte CIB à 16 chiffres, code CVV, code PIN, ou RIB complet à 20 chiffres) ne doit être injectée dans un prompt LLM externe ni écrite en clair dans les logs. Toujours utiliser le module de sanitization PII.
3. **Étanchéité Multi-Tenant (Marque Blanche) :** Tout accès aux données (collections Qdrant ou sessions Redis/mémoire) doit obligatoirement être filtré par `tenant_id` validé via allowlist (ex: `BRIDGE`, `BNA`, `BEA`, `BDL`, `WIMPY`). Aucune fuite d'informations inter-banques n'est tolérée.
4. **Zéro Code Place-Holder :** Tout code produit doit être complet, testé ou testable, rigoureusement typé (TypeScript en front, Pydantic/Type Hints en Python) et prêt pour l'intégration continue.
