import { Component, EventEmitter, Output } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';

@Component({
  selector: 'app-transfers-view',
  standalone: true,
  imports: [CommonModule, FormsModule],
  template: `
    <div class="view-page">
      <div class="view-head">
        <div>
          <h1>Virements</h1>
          <p class="muted">Section sécurisée dédiée (les virements sont interdits via le chat).</p>
        </div>
        <button type="button" class="ghost-btn" (click)="askAssistant.emit('Combien de temps prend un virement interbancaire ?')">
          Délais &amp; frais
        </button>
      </div>

      <form class="transfer-card" (ngSubmit)="simulate()">
        <label>
          <span>Bénéficiaire</span>
          <input type="text" [(ngModel)]="beneficiary" name="beneficiary" placeholder="Ex: Karim Benali" required />
        </label>
        <label>
          <span>Montant (DZD)</span>
          <input type="number" [(ngModel)]="amount" name="amount" min="100" placeholder="5000" required />
        </label>
        <label>
          <span>Motif</span>
          <input type="text" [(ngModel)]="motif" name="motif" placeholder="Loyer, facture, remboursement..." />
        </label>

        <div class="form-actions">
          <button type="submit" class="primary-btn" [disabled]="!beneficiary.trim() || !amount || amount < 100">
            Préparer le virement (démo)
          </button>
          <span class="note">Validation OTP 2FA requise en production.</span>
        </div>
      </form>
    </div>
  `,
  styles: [`
    .view-page { padding: 28px; display: flex; flex-direction: column; gap: 20px; overflow-y: auto; height: 100%; }
    .view-head { display: flex; justify-content: space-between; align-items: flex-start; gap: 16px; flex-wrap: wrap; }
    h1 { font-size: 24px; font-weight: 700; color: var(--cds-text-primary); }
    .muted { font-size: 13px; color: var(--cds-text-muted); margin-top: 4px; }
    .transfer-card { max-width: 520px; background: #fff; border: 1px solid var(--cds-border); border-radius: 18px; padding: 20px; display: flex; flex-direction: column; gap: 14px; }
    label { display: flex; flex-direction: column; gap: 6px; font-size: 13px; font-weight: 600; color: var(--cds-text-secondary); }
    input { height: 42px; border: 1px solid var(--cds-border); border-radius: 12px; padding: 0 12px; font-size: 14px; outline: none; }
    input:focus { border-color: var(--cds-accent-600); }
    .form-actions { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; margin-top: 6px; }
    .primary-btn { border: none; background: var(--cds-accent-600); color: #fff; padding: 10px 16px; border-radius: 12px; font-size: 13px; font-weight: 600; cursor: pointer; }
    .primary-btn:disabled { opacity: 0.45; cursor: not-allowed; }
    .ghost-btn { border: 1px solid var(--cds-border); background: #f8fafc; color: var(--cds-text-primary); padding: 8px 12px; border-radius: 10px; font-size: 12px; font-weight: 600; cursor: pointer; }
    .note { font-size: 12px; color: var(--cds-text-muted); }
  `],
})
export class TransfersViewComponent {
  @Output() askAssistant = new EventEmitter<string>();
  @Output() notify = new EventEmitter<string>();

  beneficiary = '';
  amount: number | null = 5000;
  motif = '';

  simulate(): void {
    this.notify.emit(
      `Simulation démo enregistrée : ${this.amount} DZD vers ${this.beneficiary.trim()} (aucun transfert réel).`
    );
    this.beneficiary = '';
    this.motif = '';
  }
}
