import { Injectable } from '@angular/core';
import { Conversation } from '../models/chat.models';

const STORAGE_KEY = 'bridge_chatbot_conversations_v1';

const SEED_CONVERSATIONS: Conversation[] = [
  {
    id: 'seed-plafond',
    title: 'Plafond carte CIB',
    sessionId: null,
    tenantId: 'BRIDGE',
    updatedAt: '18 sept',
    messages: [
      {
        role: 'user',
        text: 'Quel est le plafond de ma carte CIB ?',
        time: '10:12',
      },
      {
        role: 'assistant',
        text: 'Les plafonds de paiement et de retrait dépendent de votre offre bancaire. Vous pouvez consulter les détails dans la section **Comptes & Cartes**.',
        time: '10:12',
        intent: 'info_rag',
        actionCta: { label: 'Ouvrir Comptes & Cartes', route: '/accounts' },
      },
    ],
  },
  {
    id: 'seed-opposition',
    title: 'Carte perdue — opposition',
    sessionId: null,
    tenantId: 'BRIDGE',
    updatedAt: '2 sept',
    messages: [
      {
        role: 'user',
        text: 'Comment bloquer ma carte en cas de perte ?',
        time: '14:40',
      },
      {
        role: 'assistant',
        text: "Pour bloquer votre carte immédiatement :\n- Rendez-vous dans **Comptes & Cartes**\n- Sélectionnez votre carte puis **Faire opposition**\n- Pour votre sécurité, l'assistant ne bloque pas de carte à votre place.",
        time: '14:40',
        intent: 'info_rag',
        actionCta: { label: 'Ouvrir Comptes & Cartes', route: '/accounts' },
      },
    ],
  },
];

@Injectable({ providedIn: 'root' })
export class ConversationStoreService {
  loadAll(): Conversation[] {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (!raw) return [...SEED_CONVERSATIONS];
      const parsed = JSON.parse(raw) as Conversation[];
      return Array.isArray(parsed) && parsed.length > 0 ? parsed : [...SEED_CONVERSATIONS];
    } catch {
      return [...SEED_CONVERSATIONS];
    }
  }

  saveAll(conversations: Conversation[]): void {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(conversations));
    } catch {
      // Ignore storage quota errors in private browsing modes
    }
  }

  clearAll(): Conversation[] {
    try {
      localStorage.removeItem(STORAGE_KEY);
    } catch {
      // Ignore
    }
    return [];
  }
}
