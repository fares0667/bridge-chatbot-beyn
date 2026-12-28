import { Component, Input } from '@angular/core';
import { CommonModule } from '@angular/common';
import { SourceItem } from '../../models/chat.models';

@Component({
  selector: 'app-sources-panel',
  standalone: true,
  imports: [CommonModule],
  template: `
    @if (sources.length) {
      <div class="sources-wrap">
        <button type="button" class="toggle-btn" (click)="expanded = !expanded">
          <span>{{ expanded ? '▾' : '▸' }} {{ sources.length }} source{{ sources.length > 1 ? 's' : '' }} documentaire{{ sources.length > 1 ? 's' : '' }}</span>
          <span class="mode-pill">{{ sources[0].retrieval || 'hybrid' }}</span>
        </button>

        @if (expanded) {
          <div class="sources-list">
            @for (src of sources; track $index) {
              <article class="source-card">
                <div class="source-head">
                  <strong class="source-title" dir="auto">{{ src.title || src.source }}</strong>
                  <span class="score-pill">score {{ src.score }}</span>
                </div>
                <div class="source-meta">{{ src.source }} @if (src.category) { · {{ src.category }} }</div>
                <p class="source-snippet" dir="auto">{{ src.text }}</p>
              </article>
            }
          </div>
        }
      </div>
    }
  `,
  styles: [`
    .sources-wrap { margin-top: 10px; max-width: 640px; }
    .toggle-btn {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      padding: 6px 10px;
      border-radius: 10px;
      border: 1px solid var(--cds-border);
      background: #f8fafc;
      color: var(--cds-text-secondary);
      font-size: 12px;
      font-weight: 600;
      cursor: pointer;
    }
    .toggle-btn:hover { background: #eef2ff; color: var(--cds-accent-600); }
    .mode-pill {
      font-size: 10px;
      text-transform: uppercase;
      background: var(--cds-accent-25);
      color: var(--cds-accent-600);
      padding: 2px 6px;
      border-radius: 999px;
    }
    .sources-list { margin-top: 8px; display: flex; flex-direction: column; gap: 8px; }
    .source-card {
      padding: 10px 12px;
      border-radius: 10px;
      background: #fff;
      border: 1px solid var(--cds-border);
    }
    .source-head { display: flex; justify-content: space-between; align-items: center; gap: 8px; }
    .source-title { font-size: 12px; color: var(--cds-text-primary); }
    .score-pill { font-size: 11px; color: var(--cds-text-muted); white-space: nowrap; }
    .source-meta { font-size: 11px; color: var(--cds-accent-600); margin: 2px 0 6px; }
    .source-snippet { font-size: 12px; line-height: 1.45; color: var(--cds-text-secondary); white-space: pre-wrap; }
  `],
})
export class SourcesPanelComponent {
  @Input() sources: SourceItem[] = [];
  expanded = false;
}
