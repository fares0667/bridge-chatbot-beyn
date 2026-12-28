import { Component, EventEmitter, Input, Output } from '@angular/core';
import { CommonModule } from '@angular/common';
import { DataCard } from '../../models/chat.models';

@Component({
  selector: 'app-data-card',
  standalone: true,
  imports: [CommonModule],
  template: `
    <div class="data-card">
      <div class="card-top">
        <span class="data-label">{{ card.label }}</span>
        <button type="button" class="inspect-link" (click)="inspect.emit()">Voir le détail →</button>
      </div>
      <div class="data-value">{{ card.value }}</div>
      <div class="data-sub">{{ card.subtitle }}</div>

      @if (card.breakdown?.length) {
        <div class="breakdown">
          @for (b of card.breakdown; track b.name) {
            <div class="breakdown-item">
              <div class="breakdown-row">
                <span>{{ b.name }}</span>
                <strong>{{ b.amount }}</strong>
              </div>
              <div class="bar-track">
                <div class="bar-fill" [style.width.%]="b.percent"></div>
              </div>
            </div>
          }
        </div>
      }
    </div>
  `,
  styles: [`
    .data-card {
      margin-top: 10px;
      padding: 16px;
      border-radius: 14px;
      background: #ffffff;
      border: 1px solid var(--cds-border);
      max-width: 460px;
    }
    .card-top { display: flex; justify-content: space-between; align-items: center; gap: 8px; }
    .data-label { font-size: 12px; color: var(--cds-text-muted); font-weight: 600; }
    .inspect-link {
      border: none;
      background: transparent;
      color: var(--cds-accent-600);
      font-size: 12px;
      font-weight: 600;
      cursor: pointer;
    }
    .data-value { font-size: 26px; font-weight: 700; color: var(--cds-text-primary); margin: 4px 0; }
    .data-sub { font-size: 12px; color: var(--cds-text-muted); }
    .breakdown { margin-top: 14px; display: flex; flex-direction: column; gap: 10px; }
    .breakdown-row { display: flex; justify-content: space-between; font-size: 13px; margin-bottom: 4px; }
    .bar-track { height: 6px; border-radius: 999px; background: #e5e7eb; overflow: hidden; }
    .bar-fill { height: 100%; border-radius: 999px; background: var(--cds-accent-600); }
  `],
})
export class DataCardComponent {
  @Input({ required: true }) card!: DataCard;
  @Output() inspect = new EventEmitter<void>();
}
