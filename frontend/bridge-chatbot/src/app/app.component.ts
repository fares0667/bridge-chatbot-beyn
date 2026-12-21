import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { ActionCta, ChatbotService, DataCard, SourceItem } from './services/chatbot.service';

export interface ChatMessage {
  role: 'user' | 'assistant';
  text: string;
  time: string;
  intent?: string;
  piiMasked?: boolean;
  dataCard?: DataCard | null;
  actionCta?: ActionCta | null;
  sources?: SourceItem[];
}

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './app.component.html',
  styleUrls: ['./app.component.css'],
})
export class AppComponent {
  userName = 'Yasmine';
  draft = '';
  loading = false;
  showConversations = true;
  sessionId: string | null = null;
  messages: ChatMessage[] = [];
  searchTerm = '';

  readonly suggestions: string[] = [
    'Quels sont les horaires d’ouverture de mon agence ?',
    'Comment obtenir mon RIB ?',
    'Combien je dépense par mois en moyenne ?',
    'Comment bloquer ma carte ?',
  ];

  readonly archivedConversations = [
    { initials: 'SR', title: 'Plafond carte', meta: '18 sept · Samia R.' },
    { initials: 'KM', title: 'Carte perdue — opposition', meta: '2 sept · Karim M.' },
  ];

  constructor(private readonly chatbot: ChatbotService) {}

  get hasMessages(): boolean {
    return this.messages.length > 0;
  }

  sendMessage(text?: string): void {
    const query = (text ?? this.draft).trim();
    if (!query || this.loading) return;

    this.draft = '';
    this.messages.push({
      role: 'user',
      text: query,
      time: this.nowLabel(),
    });
    this.loading = true;

    this.chatbot.ask(query, this.sessionId).subscribe({
      next: (res) => {
        this.sessionId = res.session_id;
        this.messages.push({
          role: 'assistant',
          text: res.answer,
          time: this.nowLabel(),
          intent: res.intent,
          piiMasked: res.pii_masked,
          dataCard: res.data_card,
          actionCta: res.action_cta,
          sources: res.sources,
        });
        this.loading = false;
      },
      error: () => {
        this.messages.push({
          role: 'assistant',
          text: "Impossible de joindre l'assistant pour le moment. Vérifiez que le serveur FastAPI est lancé sur http://127.0.0.1:8000.",
          time: this.nowLabel(),
        });
        this.loading = false;
      },
    });
  }

  startNewChat(): void {
    if (this.sessionId) {
      this.chatbot.resetSession(this.sessionId).subscribe({ error: () => {} });
    }
    this.sessionId = null;
    this.messages = [];
    this.draft = '';
  }

  handleCta(cta: ActionCta): void {
    alert(`Redirection vers la section ${cta.route} de l'application Bridge.`);
  }

  private nowLabel(): string {
    return new Date().toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' });
  }
}
