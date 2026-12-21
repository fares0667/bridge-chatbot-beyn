# -*- coding: utf-8 -*-
"""
WIMPY-KB Master Builder
Generates:
- Section C: JSON & JSONL RAG databases (wimpy_kb.json/jsonl, wimpy_faq.json/jsonl)
- Section D: INDEX_DOCUMENTAIRE.md & .json
- Section E: REGISTRE_SOURCES.md & .json
- Section B: 9 Thematic PDFs in WIMPY-KB/pdf_thematiques/
- Section A: Master Encyclopedic PDF (WIMPY-KB/WIMPY_KB_Master_Encyclopedie.pdf)
"""

import json
import os
import sys
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
RAG_DIR = BASE_DIR / "rag"
PDF_DIR = BASE_DIR / "pdf_thematiques"
RAW_DIR = BASE_DIR / "raw_sources"

sys.path.insert(0, str(DATA_DIR))

import mod_01_beyn
import mod_02_wimpay
import mod_03_partenaires
import mod_04_ecosysteme
import mod_05_reglementation
import mod_06_securite
import mod_07_faq_part1
import mod_07_faq_part2
import mod_08_09_assistance_tech

SOURCES_REGISTRY = [
    {
        "id": "SRC-01",
        "name": "BEYN - Page d'accueil officielle",
        "url": "https://beyn.io/",
        "nature": "Site institutionnel primaire",
        "date": "2026-01-01",
        "verification_date": "2026-11-30",
        "reliability": "Haute (Source primaire officielle)",
        "local_cache": "raw_sources/beyn_home.md",
    },
    {
        "id": "SRC-02",
        "name": "BEYN - À propos (Histoire, Valeurs, CEO, Chiffres 2025)",
        "url": "https://beyn.io/a-propos/",
        "nature": "Page institutionnelle primaire",
        "date": "2026-01-01",
        "verification_date": "2026-11-30",
        "reliability": "Haute (Source primaire officielle)",
        "local_cache": "raw_sources/beyn_a-propos.md",
    },
    {
        "id": "SRC-03",
        "name": "BEYN - Retail Banking (SELA)",
        "url": "https://beyn.io/retail-banking/",
        "nature": "Documentation produit officielle",
        "date": "2026-01-01",
        "verification_date": "2026-11-30",
        "reliability": "Haute (Source primaire officielle)",
        "local_cache": "raw_sources/beyn_retail-banking.md",
    },
    {
        "id": "SRC-04",
        "name": "BEYN - Corporate Banking (KANTARA)",
        "url": "https://beyn.io/corporate-banking/",
        "nature": "Documentation produit officielle",
        "date": "2026-01-01",
        "verification_date": "2026-11-30",
        "reliability": "Haute (Source primaire officielle)",
        "local_cache": "raw_sources/beyn_corporate-banking.md",
    },
    {
        "id": "SRC-05",
        "name": "BEYN - Mobile Payment (WIMPAY)",
        "url": "https://beyn.io/mobile-payment/",
        "nature": "Documentation produit officielle",
        "date": "2026-01-01",
        "verification_date": "2026-11-30",
        "reliability": "Haute (Source primaire officielle)",
        "local_cache": "raw_sources/beyn_mobile-payment.md",
    },
    {
        "id": "SRC-06",
        "name": "BEYN - Contact, Carrières, CGU & Confidentialité",
        "url": "https://beyn.io/privacy-policy/",
        "nature": "Pages légales et RH officielles",
        "date": "2026-07-01",
        "verification_date": "2026-11-30",
        "reliability": "Haute (Source primaire officielle)",
        "local_cache": "raw_sources/beyn_privacy-policy.md",
    },
    {
        "id": "SRC-07",
        "name": "BNA - Wimpay-BNA Intrabancaire (Présentation & FAQ)",
        "url": "https://www.bna.dz/particulier-wimpay-bna/",
        "nature": "Documentation bancaire officielle",
        "date": "2025-01-01",
        "verification_date": "2026-11-30",
        "reliability": "Haute (Source primaire officielle BNA)",
        "local_cache": "raw_sources/bna_wimpay_intra.md",
    },
    {
        "id": "SRC-08",
        "name": "BNA - Wimpay-BNA Interbancaire (WIMPAY DZ BNA)",
        "url": "https://www.bna.dz/wimpay-bna-interbancaire/",
        "nature": "Documentation bancaire officielle (Tarifs, Plafonds, FAQ)",
        "date": "2025-07-01",
        "verification_date": "2026-11-30",
        "reliability": "Haute (Source primaire officielle BNA)",
        "local_cache": "raw_sources/bna_wimpay_inter.md",
    },
    {
        "id": "SRC-09",
        "name": "BNA - Wimpay-BNA PRO/Store & Marchand/Caissier",
        "url": "https://www.bna.dz/prowimpay-bna-marchand/",
        "nature": "Documentation bancaire officielle Commerçants",
        "date": "2025-08-01",
        "verification_date": "2026-11-30",
        "reliability": "Haute (Source primaire officielle BNA)",
        "local_cache": "raw_sources/bna_wimpay_marchand.md",
    },
    {
        "id": "SRC-10",
        "name": "BNA - KYC, Confidentialité & Guide Fraude Internet",
        "url": "https://www.bna.dz/kyc/",
        "nature": "Documentation réglementaire & sécurité BNA",
        "date": "2025-05-01",
        "verification_date": "2026-11-30",
        "reliability": "Haute (Source primaire officielle BNA)",
        "local_cache": "raw_sources/bna_kyc.md",
    },
    {
        "id": "SRC-11",
        "name": "BDL - Wimpay-BDL (Éligibilité, Tarification, Plafond)",
        "url": "https://www.bdl.dz/wimpay-bdl/",
        "nature": "Documentation bancaire officielle BDL",
        "date": "2024-01-01",
        "verification_date": "2026-11-30",
        "reliability": "Haute (Source primaire officielle BDL)",
        "local_cache": "raw_sources/bdl_wimpay.md",
    },
    {
        "id": "SRC-12",
        "name": "GIE Monétique - Présentation & Liste des 19 membres",
        "url": "https://www.giemonetique.dz/qui-sommes-nous/gie-monetique/",
        "nature": "Site institutionnel régulateur monétique",
        "date": "2018-02-01",
        "verification_date": "2026-11-30",
        "reliability": "Haute (Source primaire officielle)",
        "local_cache": "raw_sources/gie_apropos.md",
    },
    {
        "id": "SRC-13",
        "name": "Banque d'Algérie - Loi 23-09, Règlements 25-02/25-03 & Instruction 06-2025",
        "url": "https://www.bank-of-algeria.dz/",
        "nature": "Textes législatifs et réglementaires",
        "date": "2025-08-17",
        "verification_date": "2026-11-30",
        "reliability": "Haute (Autorité monétaire officielle)",
        "local_cache": "Synthèse vérifiée via recherche web officielle",
    },
    {
        "id": "SRC-14",
        "name": "JORADP - Lois 18-05, 18-07, 25-11, 09-03, 05-01",
        "url": "https://www.joradp.dz/",
        "nature": "Journal Officiel de la République Algérienne",
        "date": "2025-07-24",
        "verification_date": "2026-11-30",
        "reliability": "Haute (Textes législatifs officiels)",
        "local_cache": "Synthèse vérifiée via recherche web officielle",
    },
]


def ensure_dirs():
    RAG_DIR.mkdir(parents=True, exist_ok=True)
    PDF_DIR.mkdir(parents=True, exist_ok=True)


def build_rag_datasets():
    core_entries = (
        mod_01_beyn.ENTRIES
        + mod_02_wimpay.ENTRIES
        + mod_03_partenaires.ENTRIES
        + mod_04_ecosysteme.ENTRIES
        + mod_05_reglementation.ENTRIES
        + mod_06_securite.ENTRIES
        + mod_08_09_assistance_tech.ENTRIES
    )

    faq_raw = mod_07_faq_part1.FAQ_PART1 + mod_07_faq_part2.FAQ_PART2
    faq_entries = []
    for item in faq_raw:
        variants_str = " | ".join(item["variants"])
        full_content = (
            f"Question principale : {item['title']}\n"
            f"Formulations équivalentes : {variants_str}\n"
            f"Réponse officielle : {item['answer']}"
        )
        faq_entries.append({
            "id": item["id"],
            "title": item["title"],
            "category": item["category"],
            "content": full_content,
            "keywords": item["keywords"] + item["variants"],
            "source_url": item["source_url"],
            "source_name": item["source_name"],
            "publication_date": item["publication_date"],
            "verification_date": item["verification_date"],
            "reliability": item["reliability"],
            "status": item["status"],
        })

    all_entries = core_entries + faq_entries

    # Write JSON & JSONL
    (RAG_DIR / "wimpy_kb.json").write_text(
        json.dumps(all_entries, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    with (RAG_DIR / "wimpy_kb.jsonl").open("w", encoding="utf-8") as f:
        for e in all_entries:
            f.write(json.dumps(e, ensure_ascii=False) + "\n")

    (RAG_DIR / "wimpy_faq.json").write_text(
        json.dumps(faq_entries, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    with (RAG_DIR / "wimpy_faq.jsonl").open("w", encoding="utf-8") as f:
        for e in faq_entries:
            f.write(json.dumps(e, ensure_ascii=False) + "\n")

    return core_entries, faq_raw, all_entries


def build_index_and_registry(all_entries):
    # Section D: Index Documentaire
    index_data = [
        {
            "id": e["id"],
            "title": e["title"],
            "category": e["category"],
            "source_name": e["source_name"],
            "source_url": e["source_url"],
            "reliability": e["reliability"],
            "status": e["status"],
            "relevance_wimpy": "Critique (Réponse directe RAG)" if e["id"].startswith("FAQ") else "Fondamentale (Connaissance domaine)",
        }
        for e in all_entries
    ]
    (BASE_DIR / "INDEX_DOCUMENTAIRE.json").write_text(
        json.dumps(index_data, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    md_lines = [
        "# Index Documentaire — Base de Connaissances WIMPY (BEYN / Wimpay)",
        "",
        f"**Total d'unités documentaires structurées (chunks RAG) :** {len(all_entries)}",
        "",
        "| ID | Catégorie | Titre | Source | Fiabilité | Statut |",
        "| :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    for d in index_data:
        md_lines.append(
            f"| `{d['id']}` | {d['category']} | {d['title']} | {d['source_name']} | {d['reliability']} | `{d['status']}` |"
        )
    (BASE_DIR / "INDEX_DOCUMENTAIRE.md").write_text("\n".join(md_lines), encoding="utf-8")

    # Section E: Registre des Sources
    (BASE_DIR / "REGISTRE_SOURCES.json").write_text(
        json.dumps(SOURCES_REGISTRY, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    src_lines = [
        "# Registre Officiel des Sources — Base de Connaissances WIMPY",
        "",
        "Toutes les sources ci-dessous ont été consultées et vérifiées au **30 novembre 2026**.",
        "",
        "| ID | Nom de la Source | Nature | Date Pub. | Date Vérif. | Fiabilité | URL Directe |",
        "| :--- | :--- | :--- | :---: | :---: | :--- | :--- |",
    ]
    for s in SOURCES_REGISTRY:
        src_lines.append(
            f"| `{s['id']}` | {s['name']} | {s['nature']} | {s['date']} | {s['verification_date']} | {s['reliability']} | {s['url']} |"
        )
    (BASE_DIR / "REGISTRE_SOURCES.md").write_text("\n".join(src_lines), encoding="utf-8")


def get_styles():
    styles = getSampleStyleSheet()
    styles.add(
        ParagraphStyle(
            name="CoverTitle",
            fontName="Helvetica-Bold",
            fontSize=24,
            leading=30,
            textColor=colors.HexColor("#0F2942"),
            spaceAfter=14,
        )
    )
    styles.add(
        ParagraphStyle(
            name="CoverSub",
            fontName="Helvetica",
            fontSize=13,
            leading=18,
            textColor=colors.HexColor("#334E68"),
            spaceAfter=20,
        )
    )
    styles.add(
        ParagraphStyle(
            name="ChapterTitle",
            fontName="Helvetica-Bold",
            fontSize=16,
            leading=22,
            textColor=colors.HexColor("#0F2942"),
            spaceBefore=12,
            spaceAfter=10,
        )
    )
    styles.add(
        ParagraphStyle(
            name="EntryTitle",
            fontName="Helvetica-Bold",
            fontSize=11.5,
            leading=15,
            textColor=colors.HexColor("#102A43"),
            spaceBefore=10,
            spaceAfter=4,
        )
    )
    styles.add(
        ParagraphStyle(
            name="MetaInfo",
            fontName="Helvetica-Oblique",
            fontSize=8.5,
            leading=11,
            textColor=colors.HexColor("#486581"),
            spaceAfter=5,
        )
    )
    styles.add(
        ParagraphStyle(
            name="BodyJustified",
            fontName="Helvetica",
            fontSize=10,
            leading=14.5,
            textColor=colors.HexColor("#1F2933"),
            spaceAfter=8,
        )
    )
    return styles


def add_page_number(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#627D98"))
    canvas.drawString(2 * cm, 1.2 * cm, "WIMPY Knowledge Base — BEYN / WIMPAY Algérie (Vérifié 30/11/2026)")
    canvas.drawRightString(A4[0] - 2 * cm, 1.2 * cm, f"Page {doc.page}")
    canvas.restoreState()


def render_entries_to_story(story, title, subtitle, entries, styles, is_faq=False):
    story.append(Paragraph(escape(title), styles["ChapterTitle"]))
    story.append(Paragraph(escape(subtitle), styles["MetaInfo"]))
    story.append(Spacer(1, 0.3 * cm))

    for e in entries:
        story.append(Paragraph(f"[{escape(e['id'])}] {escape(e['title'])}", styles["EntryTitle"]))
        meta = (
            f"Catégorie : {e['category']} | Source : {e['source_name']} ({e['source_url']}) | "
            f"Fiabilité : {e['reliability']} | Statut : {e['status']} | Vérifié le : {e['verification_date']}"
        )
        story.append(Paragraph(escape(meta), styles["MetaInfo"]))

        if is_faq:
            variants = " • ".join(e["variants"])
            story.append(Paragraph(f"<b>Variantes sémantiques :</b> {escape(variants)}", styles["BodyJustified"]))
            story.append(Paragraph(f"<b>Réponse officielle :</b> {escape(e['answer'])}", styles["BodyJustified"]))
        else:
            story.append(Paragraph(escape(e["content"]), styles["BodyJustified"]))

        kw = ", ".join(e["keywords"][:8])
        story.append(Paragraph(f"<b>Mots-clés RAG :</b> {escape(kw)}", styles["MetaInfo"]))
        story.append(Spacer(1, 0.25 * cm))


def generate_pdf(filepath, doc_title, doc_subtitle, sections, styles):
    doc = SimpleDocTemplate(
        str(filepath),
        pagesize=A4,
        rightMargin=2 * cm,
        leftMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
        title=doc_title,
    )
    story = []
    # Cover / Header Block
    story.append(Paragraph(escape(doc_title), styles["CoverTitle"]))
    story.append(Paragraph(escape(doc_subtitle), styles["CoverSub"]))

    summary_table = Table(
        [
            ["Projet", "Chatbot WIMPY — Base de Connaissances RAG (BEYN / WIMPAY)"],
            ["Date de vérification", "30 novembre 2026"],
            ["Règle d'intégrité", "Aucune information inventée — Sources primaires privilégiées"],
            ["Nombre de fiches", str(sum(len(s["entries"]) for s in sections))],
        ],
        colWidths=[4.5 * cm, 12 * cm],
    )
    summary_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#E6EFF8")),
            ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor("#102A43")),
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#BCCCDC")),
            ("PADDING", (0, 0), (-1, -1), 6),
        ])
    )
    story.append(summary_table)
    story.append(Spacer(1, 0.8 * cm))

    for idx, sec in enumerate(sections):
        if idx > 0:
            story.append(PageBreak())
        render_entries_to_story(
            story,
            sec["title"],
            sec["subtitle"],
            sec["entries"],
            styles,
            is_faq=sec.get("is_faq", False),
        )

    doc.build(story, onFirstPage=add_page_number, onLaterPages=add_page_number)


def main():
    ensure_dirs()
    core_entries, faq_raw, all_entries = build_rag_datasets()
    build_index_and_registry(all_entries)
    styles = get_styles()

    faq_all = mod_07_faq_part1.FAQ_PART1 + mod_07_faq_part2.FAQ_PART2
    ast_only = [e for e in mod_08_09_assistance_tech.ENTRIES if e["id"].startswith("AST")]
    tec_only = [e for e in mod_08_09_assistance_tech.ENTRIES if e["id"].startswith("TEC")]

    thematic_specs = [
        ("01_BEYN_Entreprise_Organisation.pdf", "BEYN : Entreprise et Organisation", "Histoire, identité, gouvernance, solutions SELA/KANTARA/Wimpay", mod_01_beyn.ENTRIES, False),
        ("02_Wimpay_Fonctionnalites_Utilisation.pdf", "Wimpay : Fonctionnalités et Utilisation", "Parcours d'inscription, tarifs, plafonds et déclinaisons bancaires", mod_02_wimpay.ENTRIES, False),
        ("03_Partenaires_Collaborateurs.pdf", "Partenaires et Collaborateurs", "Banques partenaires confirmées vs acteurs de l'écosystème", mod_03_partenaires.ENTRIES, False),
        ("04_Ecosysteme_Financier_Algerien.pdf", "Écosystème Financier Algérien", "GIE Monétique, SATIM, DZ Mob Pay, Banque d'Algérie, CIB/Edahabia", mod_04_ecosysteme.ENTRIES, False),
        ("05_Reglementation_Algerienne.pdf", "Réglementation Algérienne", "Loi 23-09, Règlements 25-02/25-03, Instruction 06-2025, Lois 18-07/25-11", mod_05_reglementation.ENTRIES, False),
        ("06_Securite_Confidentialite.pdf", "Sécurité et Confidentialité", "Biométrie, OTP, anti-fraude, protection des données", mod_06_securite.ENTRIES, False),
        ("07_FAQ_Massive_Wimpy.pdf", "FAQ Massive WIMPY (20 Catégories)", "Questions-réponses autonomes et variantes sémantiques RAG", faq_all, True),
        ("08_Assistance_Resolution_Problemes.pdf", "Assistance et Résolution des Problèmes", "Cas pratiques, diagnostics, escalade et annuaire officiel", ast_only, False),
        ("09_Documentation_Technique_Cas_Pratiques.pdf", "Documentation Technique", "Architecture QR Code, Switch SATIM et spécifications RAG", tec_only, False),
    ]

    master_sections = []
    for fname, title, sub, entries, is_faq in thematic_specs:
        generate_pdf(
            PDF_DIR / fname,
            title,
            sub,
            [{"title": title, "subtitle": sub, "entries": entries, "is_faq": is_faq}],
            styles,
        )
        master_sections.append({"title": title, "subtitle": sub, "entries": entries, "is_faq": is_faq})

    # Generate Master Encyclopedic PDF (Section A)
    generate_pdf(
        BASE_DIR / "WIMPY_KB_Master_Encyclopedie.pdf",
        "ENCYCLOPÉDIE DOCUMENTAIRE WIMPY — BEYN & WIMPAY ALGÉRIE",
        "Grand Dossier Principal de Connaissances pour Architecture RAG (Vérifié au 30/11/2026)",
        master_sections,
        styles,
    )

    print(f"SUCCESS: Generated {len(all_entries)} RAG entries, 9 thematic PDFs, 1 Master PDF, Index & Registry.")


if __name__ == "__main__":
    main()
