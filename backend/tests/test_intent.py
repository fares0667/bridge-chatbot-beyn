from backend.router.intent import HybridIntentRouter, Intent, classify_intent


class _FakeEmbedder:
    dimension = 3

    def encode(self, texts: list[str]) -> list[list[float]]:
        out = []
        for t in texts:
            low = t.lower()
            if "compte" in low or "solde" in low or "حسابي" in low:
                out.append([1.0, 0.0, 0.0])
            elif "conseiller" in low or "agent" in low or "مستشار" in low:
                out.append([0.0, 1.0, 0.0])
            else:
                out.append([0.0, 0.0, 1.0])
        return out


def test_greetings_and_escalation():
    assert classify_intent("Bonjour !") == Intent.GREETING
    assert classify_intent("سلام") == Intent.GREETING
    assert classify_intent("Je veux parler à un conseiller humain") == Intent.ESCALATION_HUMAN
    assert classify_intent("أريد التحدث مع مستشار") == Intent.ESCALATION_HUMAN


def test_informational_transfer_questions_go_to_rag():
    assert classify_intent("C'est quoi un virement ?") == Intent.INFO_RAG
    assert classify_intent("Quels sont les frais de virement ?") == Intent.INFO_RAG
    assert classify_intent("Combien de temps prend un virement ?") == Intent.INFO_RAG
    assert classify_intent("Comment bloquer ma carte ?") == Intent.INFO_RAG


def test_write_actions_are_refused():
    assert classify_intent("Fais un virement de 5000 DZD") == Intent.ACTION_REFUSED_WRITE
    assert classify_intent("nb3at draham l sa7bi") == Intent.ACTION_REFUSED_WRITE
    assert classify_intent("bloquer ma carte") == Intent.ACTION_REFUSED_WRITE
    assert classify_intent("دير تحويل 10000") == Intent.ACTION_REFUSED_WRITE


def test_analytics_multilingual():
    assert classify_intent("Quel est mon solde ?") == Intent.ANALYTICS_BALANCE
    assert classify_intent("chhal andi f compte") == Intent.ANALYTICS_BALANCE
    assert classify_intent("Combien je dépense par mois ?") == Intent.ANALYTICS_MONTHLY_SPEND
    assert classify_intent("شحال نصرف شهريا") == Intent.ANALYTICS_MONTHLY_SPEND
    assert classify_intent("Quelle est la répartition de mes dépenses ?") == Intent.ANALYTICS_CATEGORIES


def test_dziribert_semantic_layer_handles_ambiguous_query():
    router = HybridIntentRouter(embedder=_FakeEmbedder(), use_dziribert=True, threshold=0.9)
    intent, source = router.classify_with_source("etat compte ta3i")
    assert intent == Intent.ANALYTICS_BALANCE
    assert source == "dziribert"
