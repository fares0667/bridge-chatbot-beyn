import { Component, EventEmitter, Output } from '@angular/core';
import { CommonModule } from '@angular/common';

@Component({
  selector: 'app-accounts-view',
  standalone: true,
  imports: [CommonModule],
  template: `
    <div class="view-page">
      <div class="view-head">
        <div>
          <h1>Comptes &amp; Cartes</h1>
          <p class="muted">Données de démonstration en lecture seule · Aucune opération sensible n'est exécutée par l'assistant.</p>
        </div>
        <button type="button" class="primary-btn" (click)="askAssistant.emit('Comment obtenir mon RIB ?')">
          Demander de l'aide à l'assistant
        </button>
      </div>

      <div class="grid">
        <article class="panel-card">
          <span class="tag">Compte courant DZD</span>
          <div class="amount">124 500,00 DZD</div>
          <div class="sub">RIB : 001 •••• •••• •••• 4821</div>
          <div class="actions">
            <button type="button" class="ghost-btn" (click)="copyRib()">Copier le RIB masqué</button>
            <button type="button" class="ghost-btn" (click)="askAssistant.emit('Combien je dépense par mois en moyenne ?')">
              Analyser mes dépenses
            </button>
          </div>
        </article>

        <article class="panel-card">
          <span class="tag">Carte CIB / Edahabia</span>
          <div class="card-number">•••• •••• •••• 7319</div>
          <div class="sub">Statut : <strong>{{ cardFrozen ? 'Opposition simulée (démo)' : 'Active' }}</strong></div>
          <div class="actions">
            <button type="button" class="ghost-btn" (click)="cardFrozen = !cardFrozen; notify.emit(cardFrozen ? 'Blocage temporaire simulé (mode démo).' : 'Carte réactivée (mode démo).')">
              {{ cardFrozen ? 'Réactiver (démo)' : 'Simuler opposition' }}
            </button>
            <button type="button" class="ghost-btn" (click)="askAssistant.emit('Comment bloquer ma carte en cas de perte ?')">
              Procédure officielle
            </button>
          </div>
        </article>
      </div>
    </div>
  `,
  styles: [`
    .view-page { padding: 28px; display: flex; flex-direction: column; gap: 20px; overflow-y: auto; height: 100%; }
    .view-head { display: flex; justify-content: space-between; align-items: flex-start; gap: 16px; flex-wrap: wrap; }
    h1 { font-size: 24px; font-weight: 700; color: var(--cds-text-primary); }
    .muted { font-size: 13px; color: var(--cds-text-muted); margin-top: 4px; }
    .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 16px; }
    .panel-card { background: #fff; border: 1px solid var(--cds-border); border-radius: 18px; padding: 20px; display: flex; flex-direction: column; gap: 10px; }
    .tag { align-self: flex-start; font-size: 11px; font-weight: 700; color: var(--cds-accent-600); background: var(--cds-accent-25); padding: 4px 10px; border-radius: 999px; }
    .amount, .card-number { font-size: 24px; font-weight: 700; color: var(--cds-text-primary); }
    .sub { font-size: 13px; color: var(--cds-text-secondary); }
    .actions { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 8px; }
    .primary-btn { border: none; background: var(--cds-accent-600); color: #fff; padding: 10px 14px; border-radius: 12px; font-size: 13px; font-weight: 600; cursor: pointer; }
    .ghost-btn { border: 1px solid var(--cds-border); background: #f8fafc; color: var(--cds-text-primary); padding: 8px 12px; border-radius: 10px; font-size: 12px; font-weight: 600; cursor: pointer; }
    .ghost-btn:hover { background: #eef2ff; color: var(--cds-accent-600); }
  `],
})
export class AccountsViewComponent {
  @Output() askAssistant = new EventEmitter<string>();
  @Output() notify = new EventEmitter<string>();

  cardFrozen = false;

  copyRib(): void {
    navigator.clipboard?.writeText('001 •••• •••• •••• 4821').catch(() => {});
    this.notify.emit('RIB masqué copié dans le presse-papiers.');
  }
}
