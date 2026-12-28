import { Component, EventEmitter, Input, Output } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { Conversation } from '../../models/chat.models';

@Component({
  selector: 'app-conversation-list',
  standalone: true,
  imports: [CommonModule, FormsModule],
  template: `
    <section class="conv-panel" aria-label="Liste des conversations">
      <div class="conv-head">
        <h2>Conversations</h2>
        <button type="button" class="new-chat-btn" (click)="newChat.emit()">+ Nouvelle discussion</button>
        <div class="search-wrap">
          <input
            type="text"
            class="search-input"
            placeholder="Rechercher une discussion..."
            aria-label="Rechercher une discussion"
            [(ngModel)]="searchTerm"
          />
          @if (searchTerm) {
            <button type="button" class="clear-search" (click)="searchTerm = ''" aria-label="Effacer la recherche">×</button>
          }
        </div>
      </div>

      <div class="conv-list">
        @if (filteredConversations.length === 0) {
          <p class="empty-filter">Aucune discussion ne correspond à « {{ searchTerm }} ».</p>
        } @else {
          @for (conv of filteredConversations; track conv.id) {
            <div class="conv-row" [class.active-conv]="conv.id === activeId">
              <button type="button" class="conv-item" (click)="selectConversation.emit(conv.id)">
                <div class="conv-avatar" [class.bot-avatar]="conv.id === activeId">
                  {{ initialsFor(conv.title) }}
                </div>
                <div class="conv-text">
                  <div class="conv-name" dir="auto">{{ conv.title }}</div>
                  <div class="conv-meta">
                    <span class="badge-tenant">{{ conv.tenantId }}</span>
                    <span>· {{ conv.updatedAt }}</span>
                  </div>
                </div>
              </button>
              <button
                type="button"
                class="delete-btn"
                title="Supprimer cette discussion"
                aria-label="Supprimer la discussion"
                (click)="deleteConversation.emit(conv.id); $event.stopPropagation()"
              >
                ×
              </button>
            </div>
          }
        }
      </div>
    </section>
  `,
  styles: [`
    .conv-panel {
      width: 288px;
      height: 100%;
      flex-shrink: 0;
      background: var(--cds-glass-main);
      backdrop-filter: blur(14px);
      border: 1px solid var(--cds-border);
      border-radius: var(--cds-radius-xl);
      display: flex;
      flex-direction: column;
      overflow: hidden;
    }
    .conv-head {
      padding: 18px 16px;
      display: flex;
      flex-direction: column;
      gap: 10px;
      border-bottom: 1px solid var(--cds-border);
    }
    .conv-head h2 { font-size: 18px; font-weight: 600; }
    .new-chat-btn {
      height: 38px;
      border: none;
      border-radius: var(--cds-radius-lg);
      background: #18181b;
      color: #fff;
      font-size: 13px;
      font-weight: 600;
      cursor: pointer;
    }
    .new-chat-btn:hover { background: #27272a; }
    .search-wrap { position: relative; display: flex; align-items: center; }
    .search-input {
      width: 100%;
      height: 40px;
      border: 1px solid var(--cds-border);
      border-radius: var(--cds-radius-lg);
      padding: 0 32px 0 12px;
      font-size: 13px;
      background: #fff;
      outline: none;
    }
    .search-input:focus { border-color: var(--cds-accent-600); }
    .clear-search {
      position: absolute;
      right: 8px;
      border: none;
      background: transparent;
      color: var(--cds-text-muted);
      font-size: 16px;
      cursor: pointer;
    }
    .conv-list {
      padding: 12px;
      overflow-y: auto;
      display: flex;
      flex-direction: column;
      gap: 6px;
    }
    .conv-row {
      display: flex;
      align-items: center;
      border-radius: var(--cds-radius-lg);
      transition: background 0.15s ease;
    }
    .conv-row:hover { background: rgba(24, 24, 27, 0.04); }
    .conv-row.active-conv { background: var(--cds-accent-25); }
    .conv-item {
      flex: 1;
      min-width: 0;
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 10px;
      border: none;
      background: transparent;
      cursor: pointer;
      text-align: left;
    }
    .conv-avatar {
      width: 34px;
      height: 34px;
      border-radius: 50%;
      flex-shrink: 0;
      background: #eef2ff;
      color: var(--cds-accent-600);
      font-size: 12px;
      font-weight: 700;
      display: flex;
      align-items: center;
      justify-content: center;
    }
    .bot-avatar { background: var(--cds-accent-600); color: #fff; }
    .conv-text { min-width: 0; flex: 1; }
    .conv-name {
      font-size: 13px;
      font-weight: 600;
      color: var(--cds-text-primary);
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }
    .conv-meta { font-size: 11px; color: var(--cds-text-muted); margin-top: 2px; display: flex; gap: 4px; align-items: center; }
    .badge-tenant { font-weight: 600; color: var(--cds-accent-600); }
    .delete-btn {
      width: 28px;
      height: 28px;
      margin-right: 6px;
      border: none;
      background: transparent;
      border-radius: 8px;
      color: var(--cds-text-muted);
      cursor: pointer;
      font-size: 16px;
      flex-shrink: 0;
    }
    .delete-btn:hover { background: rgba(220, 38, 38, 0.1); color: #dc2626; }
    .empty-filter { font-size: 12px; color: var(--cds-text-muted); padding: 12px 6px; text-align: center; }
  `],
})
export class ConversationListComponent {
  @Input() conversations: Conversation[] = [];
  @Input() activeId: string | null = null;
  @Output() newChat = new EventEmitter<void>();
  @Output() selectConversation = new EventEmitter<string>();
  @Output() deleteConversation = new EventEmitter<string>();

  searchTerm = '';

  get filteredConversations(): Conversation[] {
    const q = this.searchTerm.trim().toLowerCase();
    if (!q) return this.conversations;
    return this.conversations.filter(
      (c) =>
        c.title.toLowerCase().includes(q) ||
        c.messages.some((m) => m.text.toLowerCase().includes(q))
    );
  }

  initialsFor(title: string): string {
    const words = title.trim().split(/\s+/).filter(Boolean);
    if (words.length >= 2) {
      return (words[0][0] + words[1][0]).toUpperCase();
    }
    return (title.slice(0, 2) || 'BD').toUpperCase();
  }
}
