import { Component, EventEmitter, Input, Output } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { Conversation } from '../../models/chat.models';

interface TxRow {
  label: string;
  category: string;
  date: string;
  amount: string;
}

@Component({
  selector: 'app-history-view',
  standalone: true,
  imports: [CommonModule, FormsModule],
  template: `
    <div class="view-page">
      <div class="view-head">
        <div>
          <h1>Historique</h1>
          <p class="muted">Transactions récentes (démo) et discussions enregistrées localement.</p>
        </div>
        <input
          type="text"
          class="filter-input"
          placeholder="Filtrer..."
          aria-label="Filtrer l'historique"
          [(ngModel)]="filter"
        />
      </div>

      <section class="card">
        <h2>Opérations récentes (démo)</h2>
        @for (tx of filteredTx; track tx.label) {
          <div class="tx-row">
            <div>
              <strong>{{ tx.label }}</strong>
              <div class="sub">{{ tx.category }} · {{ tx.date }}</div>
            </div>
            <span class="tx-amt">{{ tx.amount }}</span>
          </div>
        }
      </section>

      <section class="card">
        <h2>Discussions avec l'assistant ({{ conversations.length }})</h2>
        @for (c of conversations; track c.id) {
          <button type="button" class="conv-link" (click)="openConversation.emit(c.id)">
            <span dir="auto"><strong>{{ c.title }}</strong> · {{ c.messages.length }} message(s)</span>
            <span class="sub">{{ c.tenantId }} · {{ c.updatedAt }} →</span>
          </button>
        }
      </section>
    </div>
  `,
  styles: [`
    .view-page { padding: 28px; display: flex; flex-direction: column; gap: 20px; overflow-y: auto; height: 100%; }
    .view-head { display: flex; justify-content: space-between; align-items: center; gap: 16px; flex-wrap: wrap; }
    h1 { font-size: 24px; font-weight: 700; color: var(--cds-text-primary); }
    h2 { font-size: 16px; font-weight: 600; margin-bottom: 10px; }
    .muted { font-size: 13px; color: var(--cds-text-muted); margin-top: 4px; }
    .filter-input { height: 38px; border: 1px solid var(--cds-border); border-radius: 12px; padding: 0 12px; font-size: 13px; background: #fff; }
    .card { background: #fff; border: 1px solid var(--cds-border); border-radius: 18px; padding: 20px; display: flex; flex-direction: column; gap: 8px; }
    .tx-row { display: flex; justify-content: space-between; align-items: center; padding: 10px 0; border-bottom: 1px solid #f1f5f9; font-size: 13px; }
    .tx-row:last-child { border-bottom: none; }
    .sub { font-size: 12px; color: var(--cds-text-muted); }
    .tx-amt { font-weight: 700; color: var(--cds-text-primary); }
    .conv-link { display: flex; justify-content: space-between; align-items: center; border: 1px solid var(--cds-border); background: #f8fafc; padding: 10px 12px; border-radius: 12px; cursor: pointer; font-size: 13px; text-align: left; }
    .conv-link:hover { background: #eef2ff; border-color: var(--cds-accent-600); }
  `],
})
export class HistoryViewComponent {
  @Input() conversations: Conversation[] = [];
  @Output() openConversation = new EventEmitter<string>();

  filter = '';

  readonly transactions: TxRow[] = [
    { label: 'Supermarché Uno', category: 'Alimentation & courses', date: '25 déc', amount: '-6 450,00 DZD' },
    { label: 'Facture Sonelgaz', category: 'Factures & télécoms', date: '21 déc', amount: '-4 200,00 DZD' },
    { label: 'Recharge Mobilité / Yassir', category: 'Transport', date: '19 déc', amount: '-1 850,00 DZD' },
    { label: 'Paiement WimPay', category: 'Autres', date: '15 déc', amount: '-3 100,00 DZD' },
  ];

  get filteredTx(): TxRow[] {
    const q = this.filter.trim().toLowerCase();
    if (!q) return this.transactions;
    return this.transactions.filter(
      (t) => t.label.toLowerCase().includes(q) || t.category.toLowerCase().includes(q)
    );
  }
}
