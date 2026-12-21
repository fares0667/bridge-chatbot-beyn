import httpx

from backend.rag.config import settings

SYSTEM_PROMPT = """Tu es l'assistant service client de la banque.
Règles strictes :
1. Réponds uniquement à partir des extraits documentaires fournis ci-dessous.
2. Si l'information n'est pas dans les extraits, dis clairement que tu ne l'as pas et invite le client à contacter le support.
3. Réponds dans la même langue que le client (français, arabe ou darija).
4. Tu n'as aucun accès aux comptes bancaires ni aux opérations (virement, blocage).
"""


def generate_answer(query: str, contexts: list[dict], history: list[dict] | None = None) -> dict:
    if not contexts:
        return {
            "answer": (
                "Je ne trouve pas d'information fiable dans la documentation bancaire pour répondre "
                "à cette question. Vous pouvez la reformuler ou contacter un conseiller."
            ),
            "model": settings.ollama_model,
            "ollama_ready": True,
        }

    context_block = "\n\n".join(
        f"[{i + 1}] ({c.get('source', '')}) {c.get('text', '')}"
        for i, c in enumerate(contexts)
    )
    user_prompt = f"Extraits documentaires :\n{context_block}\n\nQuestion client : {query}"

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    if history:
        messages.extend(history)
    messages.append({"role": "user", "content": user_prompt})

    try:
        resp = httpx.post(
            f"{settings.ollama_url}/api/chat",
            json={
                "model": settings.ollama_model,
                "messages": messages,
                "stream": False,
            },
            timeout=120.0,
        )
        resp.raise_for_status()
        data = resp.json()
        return {
            "answer": data.get("message", {}).get("content", ""),
            "model": settings.ollama_model,
            "ollama_ready": True,
        }
    except httpx.ConnectError as exc:
        return {
            "answer": (
                "Ollama n'est pas démarré sur ce poste (port 11434 inaccessible), mais la recherche "
                "Qdrant a bien trouvé les extraits correspondants."
            ),
            "model": settings.ollama_model,
            "ollama_ready": False,
            "error": str(exc),
        }
    except httpx.TimeoutException as exc:
        return {
            "answer": (
                "Le modèle local met trop de temps à répondre (timeout 120s). "
                "Réessayez dans quelques instants."
            ),
            "model": settings.ollama_model,
            "ollama_ready": False,
            "error": str(exc),
        }
    except Exception as exc:
        return {
            "answer": "Une erreur est survenue lors de la génération de la réponse locale.",
            "model": settings.ollama_model,
            "ollama_ready": False,
            "error": str(exc),
        }
