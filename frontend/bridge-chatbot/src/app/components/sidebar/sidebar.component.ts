import { Component, EventEmitter, Input, Output } from '@angular/core';
import { CommonModule } from '@angular/common';
import { NavSection } from '../../models/chat.models';

interface NavEntry {
  id: NavSection;
  label: string;
}

@Component({
  selector: 'app-sidebar',
  standalone: true,
  imports: [CommonModule],
  template: `
    <aside class="nav-sidebar">
      <button type="button" class="brand-lockup" (click)="select.emit('assistant')" aria-label="Retour à l'assistant">
        <svg class="brand-diamond" width="24" height="24" viewBox="0 0 24 24" fill="none" aria-hidden="true">
          <path d="M12 2.5L21.5 12L12 21.5L2.5 12L12 2.5Z" stroke="#3965d1" stroke-width="2.2" stroke-linejoin="round" />
          <circle cx="6.2" cy="12" r="2" fill="#3965d1" />
          <circle cx="17.8" cy="12" r="2" fill="#3965d1" />
        </svg>
        <span class="brand-name"><strong>Retail</strong>Banking</span>
      </button>

      <div class="nav-divider"></div>
      <p class="nav-section">Général</p>
      <nav class="nav-list" aria-label="Navigation principale">
        @for (item of items; track item.id) {
          <button
            type="button"
            class="nav-item"
            [class.active]="activeSection === item.id"
            (click)="select.emit(item.id)"
          >
            @if (activeSection === item.id) {
              <span class="nav-indicator"></span>
            }
            <span>{{ item.label }}</span>
          </button>
        }
      </nav>

      <div class="sidebar-footer">
        <span class="tenant-badge">{{ tenantId }}</span>
        <span class="readonly-hint">Mode lecture seule</span>
      </div>
    </aside>
  `,
  styles: [`
    .nav-sidebar {
      width: 248px;
      height: 100%;
      flex-shrink: 0;
      background: var(--cds-glass-main);
      backdrop-filter: blur(14px);
      border: 1px solid var(--cds-border);
      border-radius: var(--cds-radius-4xl);
      padding: 24px 16px;
      display: flex;
      flex-direction: column;
      gap: 12px;
    }
    .brand-lockup {
      display: flex;
      align-items: center;
      gap: 8px;
      border: none;
      background: transparent;
      cursor: pointer;
      padding: 4px;
      text-align: left;
    }
    .brand-name { font-size: 16px; color: #333; }
    .nav-divider { height: 1px; background: var(--cds-border); margin: 4px 0; }
    .nav-section { font-size: 12px; font-weight: 600; color: var(--cds-text-muted); padding: 0 8px; }
    .nav-list { display: flex; flex-direction: column; gap: 4px; }
    .nav-item {
      display: flex;
      align-items: center;
      gap: 10px;
      width: 100%;
      padding: 10px 12px;
      border: none;
      background: transparent;
      border-radius: var(--cds-radius-lg);
      font-size: 14px;
      font-weight: 500;
      color: var(--cds-text-secondary);
      cursor: pointer;
      text-align: left;
      transition: background 0.15s ease, color 0.15s ease;
    }
    .nav-item:hover { background: rgba(57, 101, 209, 0.06); color: var(--cds-accent-600); }
    .nav-item.active { background: var(--cds-accent-25); color: var(--cds-accent-600); font-weight: 600; }
    .nav-indicator { width: 3px; height: 16px; border-radius: 2px; background: var(--cds-accent-600); }
    .sidebar-footer {
      margin-top: auto;
      padding: 12px 10px 0;
      border-top: 1px solid var(--cds-border);
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
    }
    .tenant-badge {
      font-size: 11px;
      font-weight: 700;
      color: var(--cds-accent-600);
      background: var(--cds-accent-25);
      padding: 3px 8px;
      border-radius: 999px;
    }
    .readonly-hint { font-size: 11px; color: var(--cds-text-muted); }
  `],
})
export class SidebarComponent {
  @Input() activeSection: NavSection = 'assistant';
  @Input() tenantId = 'BRIDGE';
  @Output() select = new EventEmitter<NavSection>();

  readonly items: NavEntry[] = [
    { id: 'assistant', label: 'Assistant' },
    { id: 'accounts', label: 'Comptes & Cartes' },
    { id: 'transfers', label: 'Virements' },
    { id: 'history', label: 'Historique' },
  ];
}
