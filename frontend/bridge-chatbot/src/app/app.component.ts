import { Component, ElementRef, OnDestroy, OnInit, ViewChild } from '@angular/core';
import { CommonModule } from '@angular/common';
import { environment } from '../environments/environment';
import {
  ActionCta,
  ChatMessage,
  Conversation,
  HealthResponse,
  NavSection,
  ToastNotice,
} from './models/chat.models';
import { ChatbotService } from './services/chatbot.service';
import { ConversationStoreService } from './services/conversation-store.service';
import { MarkdownBlock, parseMarkdownBlocks } from './utils/markdown.util';
import { SidebarComponent } from './components/sidebar/sidebar.component';
import { ConversationListComponent } from './components/conversation-list/conversation-list.component';
import { DataCardComponent } from './components/data-card/data-card.component';
import { SourcesPanelComponent } from './components/sources-panel/sources-panel.component';
import { ComposerComponent } from './components/composer/composer.component';
import { AccountsViewComponent } from './components/secondary-views/accounts-view.component';
import { TransfersViewComponent } from './components/secondary-views/transfers-view.component';
import { HistoryViewComponent } from './components/secondary-views/history-view.component';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [
    CommonModule,
    SidebarComponent,
    ConversationListComponent,
    DataCardComponent,
    SourcesPanelComponent,
    ComposerComponent,
    AccountsViewComponent,
    TransfersViewComponent,
    HistoryViewComponent,
  ],
  templateUrl: './app.component.html',
  styleUrls: ['./app.component.css'],
})
export class AppComponent implements OnInit, OnDestroy {
  @ViewChild('threadContainer') private threadContainer?: ElementRef<HTMLDivElement>;

  userName = 'Yasmine';
  userInitials = 'YM';
  activeSection: NavSection = 'assistant';
  selectedTenant = environment.defaultTenant;
  readonly availableTenants = environment.availableTenants;

  loading = false;
  showConversations = true;
  profileOpen = false;
  apiOnline = false;
  healthInfo: HealthResponse | null = null;
  ollamaWarning = false;

  conversations: Conversation[] = [];
  activeConversationId: string | null = null;
  toast: ToastNotice | null = null;

  private toastTimer?: ReturnType<typeof setTimeout>;
  private streamAbort?: AbortController;

  readonly suggestions: string[] = [
    'Quels sont les horaires d’ouverture de mon agence ?',
    'Comment obtenir mon RIB ?',
    'Combien je dépense par mois en moyenne ?',
    'Comment bloquer ma carte ?',
  ];

  constructor(
    private readonly chatbot: ChatbotService,
    private readonly store: ConversationStoreService
  ) {}

  ngOnInit(): void {
    this.conversations = this.store.loadAll();
    this.checkHealth();
  }

  ngOnDestroy(): void {
    this.streamAbort?.abort();
    if (this.toastTimer) clearTimeout(this.toastTimer);
  }

  get activeConversation(): Conversation | null {
    if (!this.activeConversationId) return null;
    return this.conversations.find((c) => c.id === this.activeConversationId) ?? null;
  }

  get messages(): ChatMessage[] {
    return this.activeConversation?.messages ?? [];
  }

  get hasMessages(): boolean {
    return this.messages.length > 0;
  }

  get sectionTitle(): string {
    const labels: Record<NavSection, string> = {
      assistant: 'Messagerie',
      accounts: 'Comptes & Cartes',
      transfers: 'Virements',
      history: 'Historique',
    };
    return labels[this.activeSection];
  }

  parseBlocks(text: string): MarkdownBlock[] {
    return parseMarkdownBlocks(text);
  }

  checkHealth(): void {
    this.chatbot.health().subscribe({
      next: (info) => {
        this.apiOnline = true;
        this.healthInfo = info;
      },
      error: () => {
        this.apiOnline = false;
        this.healthInfo = null;
      },
    });
  }

  switchSection(section: NavSection): void {
    this.activeSection = section;
    this.profileOpen = false;
  }

  selectTenant(tenant: string): void {
    this.selectedTenant = tenant;
    this.profileOpen = false;
    this.showToast(`Banque active : ${tenant}`, 'info');
  }

  startNewChat(): void {
    this.stopStreaming();
    this.activeConversationId = null;
    this.activeSection = 'assistant';
    this.ollamaWarning = false;
  }

  selectConversation(id: string): void {
    this.stopStreaming();
    this.activeConversationId = id;
    this.activeSection = 'assistant';
    this.scrollToBottom();
  }

  deleteConversation(id: string): void {
    const target = this.conversations.find((c) => c.id === id);
    if (target?.sessionId) {
      this.chatbot.resetSession(target.sessionId, target.tenantId).subscribe({ error: () => {} });
    }
    this.conversations = this.conversations.filter((c) => c.id !== id);
    this.store.saveAll(this.conversations);
    if (this.activeConversationId === id) {
      this.activeConversationId = null;
    }
    this.showToast('Discussion supprimée.', 'info');
  }

  clearAllHistory(): void {
    this.stopStreaming();
    this.conversations = this.store.clearAll();
    this.activeConversationId = null;
    this.profileOpen = false;
    this.showToast('Historique local effacé.', 'success');
  }

  askFromSecondaryView(prompt: string): void {
    this.activeSection = 'assistant';
    this.sendMessage(prompt);
  }

  async sendMessage(rawQuery: string): Promise<void> {
    const query = rawQuery.trim();
    if (!query || this.loading) return;

    const conv = this.ensureActiveConversation(query);
    conv.messages.push({ role: 'user', text: query, time: this.nowLabel() });
    const assistantMsg: ChatMessage = {
      role: 'assistant',
      text: '',
      time: this.nowLabel(),
    };
    conv.messages.push(assistantMsg);
    conv.updatedAt = 'Maintenant';
    this.store.saveAll(this.conversations);

    this.loading = true;
    this.ollamaWarning = false;
    this.scrollToBottom();

    this.streamAbort = new AbortController();

    await this.chatbot.askStream(
      query,
      conv.sessionId,
      this.selectedTenant,
      {
        onMeta: (meta) => {
          conv.sessionId = meta.session_id;
          conv.tenantId = meta.tenant_id;
          assistantMsg.intent = meta.intent;
          assistantMsg.intentSource = meta.intent_source;
          assistantMsg.piiMasked = meta.pii_masked;
          assistantMsg.piiTypes = meta.pii_types;
          assistantMsg.dataCard = meta.data_card;
          assistantMsg.actionCta = meta.action_cta;
          assistantMsg.sources = meta.sources;
          this.apiOnline = true;
          this.scrollToBottom();
        },
        onToken: (token) => {
          assistantMsg.text += token;
          this.scrollToBottom();
        },
        onDone: (ollamaReady) => {
          assistantMsg.ollamaReady = ollamaReady;
          this.ollamaWarning = !ollamaReady;
          this.loading = false;
          this.streamAbort = undefined;
          this.store.saveAll(this.conversations);
          this.scrollToBottom();
        },
        onError: (err) => {
          if (err instanceof DOMException && err.name === 'AbortError') {
            assistantMsg.text = assistantMsg.text || 'Génération interrompue.';
          } else {
            this.apiOnline = false;
            assistantMsg.text =
              "Impossible de joindre l'assistant pour le moment. Vérifiez que FastAPI est lancé sur " +
              environment.apiUrl +
              '.';
          }
          this.loading = false;
          this.streamAbort = undefined;
          this.store.saveAll(this.conversations);
          this.scrollToBottom();
        },
      },
      this.streamAbort.signal
    );
  }

  stopStreaming(): void {
    if (this.streamAbort) {
      this.streamAbort.abort();
      this.streamAbort = undefined;
    }
    this.loading = false;
  }

  handleCta(cta: ActionCta): void {
    if (cta.route === '/transfers') {
      this.activeSection = 'transfers';
      this.showToast('Redirection vers la section Virements.', 'info');
      return;
    }
    if (cta.route === '/accounts' || cta.route === '/advisor') {
      this.activeSection = 'accounts';
      this.showToast('Redirection vers Comptes & Cartes.', 'info');
      return;
    }
    this.showToast(`Section ${cta.route} ouverte.`, 'info');
  }

  showToast(message: string, kind: ToastNotice['kind'] = 'info'): void {
    this.toast = { message, kind };
    if (this.toastTimer) clearTimeout(this.toastTimer);
    this.toastTimer = setTimeout(() => {
      this.toast = null;
    }, 3500);
  }

  private ensureActiveConversation(firstPrompt: string): Conversation {
    const existing = this.activeConversation;
    if (existing) return existing;

    const conv: Conversation = {
      id: `conv-${Date.now()}`,
      title: firstPrompt.length > 36 ? `${firstPrompt.slice(0, 36)}…` : firstPrompt,
      sessionId: null,
      tenantId: this.selectedTenant,
      updatedAt: 'Maintenant',
      messages: [],
    };
    this.conversations = [conv, ...this.conversations];
    this.activeConversationId = conv.id;
    return conv;
  }

  private scrollToBottom(): void {
    setTimeout(() => {
      const el = this.threadContainer?.nativeElement;
      if (el) {
        el.scrollTop = el.scrollHeight;
      }
    }, 0);
  }

  private nowLabel(): string {
    return new Date().toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' });
  }
}
