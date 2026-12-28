import { Component, EventEmitter, Input, Output } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';

@Component({
  selector: 'app-composer',
  standalone: true,
  imports: [CommonModule, FormsModule],
  template: `
    <div class="composer-shell">
      @if (menuOpen) {
        <div class="quick-menu" role="menu" aria-label="Actions rapides">
          @for (item of quickPrompts; track item.label) {
            <button type="button" class="quick-item" role="menuitem" (click)="pickPrompt(item.prompt)">
              {{ item.label }}
            </button>
          }
        </div>
      }

      <form class="composer" [class.composer-centered]="centered" (ngSubmit)="submit()">
        <button
          type="button"
          class="attach-btn"
          aria-label="Ouvrir les suggestions rapides"
          title="Actions et questions rapides"
          (click)="menuOpen = !menuOpen"
        >
          +
        </button>
        <input
          type="text"
          class="composer-input"
          dir="auto"
          placeholder="Écrivez votre question (FR, العربية, darija, arabizi)..."
          aria-label="Écrire une question"
          [(ngModel)]="draft"
          name="draft"
        />
        @if (loading) {
          <button
            type="button"
            class="stop-btn"
            aria-label="Arrêter la génération"
            title="Arrêter"
            (click)="stop.emit()"
          >
            ■
          </button>
        } @else {
          <button
            type="submit"
            class="send-btn"
            aria-label="Envoyer le message"
            [disabled]="!draft.trim()"
          >
            ↑
          </button>
        }
      </form>
    </div>
  `,
  styles: [`
    .composer-shell { position: relative; width: 100%; }
    .quick-menu {
      position: absolute;
      bottom: calc(100% + 8px);
      left: 0;
      width: 280px;
      padding: 6px;
      border-radius: 14px;
      background: #fff;
      border: 1px solid var(--cds-border);
      box-shadow: 0 12px 30px rgba(15, 23, 42, 0.12);
      display: flex;
      flex-direction: column;
      gap: 2px;
      z-index: 20;
    }
    .quick-item {
      border: none;
      background: transparent;
      text-align: left;
      padding: 8px 10px;
      border-radius: 10px;
      font-size: 13px;
      color: var(--cds-text-primary);
      cursor: pointer;
    }
    .quick-item:hover { background: var(--cds-accent-25); color: var(--cds-accent-600); }
    .composer {
      display: flex;
      align-items: center;
      gap: 8px;
      background: #fff;
      border: 1px solid var(--cds-border);
      border-radius: 999px;
      padding: 6px 8px;
      box-shadow: 0 6px 20px rgba(15, 23, 42, 0.05);
    }
    .composer-centered { width: 100%; max-width: 680px; }
    .attach-btn, .send-btn, .stop-btn {
      width: 36px;
      height: 36px;
      border-radius: 50%;
      border: none;
      flex-shrink: 0;
      cursor: pointer;
      font-size: 16px;
      display: flex;
      align-items: center;
      justify-content: center;
    }
    .attach-btn { background: #f4f4f5; color: #18181b; }
    .attach-btn:hover { background: #e4e4e7; }
    .send-btn { background: var(--cds-accent-600); color: #fff; }
    .send-btn:disabled { opacity: 0.4; cursor: not-allowed; }
    .stop-btn { background: #dc2626; color: #fff; font-size: 12px; }
    .composer-input {
      flex: 1;
      border: none;
      outline: none;
      font-size: 14px;
      background: transparent;
      padding: 4px 6px;
      min-width: 0;
    }
  `],
})
export class ComposerComponent {
  @Input() loading = false;
  @Input() centered = false;
  @Output() send = new EventEmitter<string>();
  @Output() stop = new EventEmitter<void>();

  draft = '';
  menuOpen = false;

  readonly quickPrompts = [
    { label: 'Mon solde (lecture seule)', prompt: 'Quel est mon solde ?' },
    { label: 'Dépenses moyennes / mois', prompt: 'Combien je dépense par mois en moyenne ?' },
    { label: 'Répartition par catégorie', prompt: 'Quelle est la répartition de mes dépenses ?' },
    { label: 'Question en Darija / Arabizi', prompt: 'Kifech nchof le RIB ta3i ?' },
    { label: 'Parler à un conseiller', prompt: 'Je veux parler à un conseiller humain' },
  ];

  submit(): void {
    const query = this.draft.trim();
    if (!query || this.loading) return;
    this.draft = '';
    this.menuOpen = false;
    this.send.emit(query);
  }

  pickPrompt(prompt: string): void {
    this.menuOpen = false;
    this.send.emit(prompt);
  }
}
