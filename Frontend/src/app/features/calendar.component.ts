import { Component, computed, inject, input, OnInit, signal } from '@angular/core';
import { ApiService } from '../core/api.service';

export const iso = (d: Date) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;

@Component({
  selector: 'app-calendar',
  template: `
  <div class="card">
    <div class="flex items-center gap-2 mb-3">
      <button class="btn alt" (click)="step(-1)">‹</button>
      <span class="font-semibold w-48 text-center">{{ label() }}</span>
      <button class="btn alt" (click)="step(1)">›</button>
      <button class="btn alt ml-auto" [class.!bg-indigo-600]="mode() === 'month'" (click)="setMode('month')">Month</button>
      <button class="btn alt" [class.!bg-indigo-600]="mode() === 'week'" (click)="setMode('week')">Week</button>
    </div>
    <div class="grid grid-cols-7 gap-1 text-xs">
      @for (h of heads; track h) { <div class="font-semibold text-center">{{ h }}</div> }
      @for (d of days(); track d.key) {
        <div class="border rounded p-1 min-h-20" [class.opacity-40]="d.other" [class.min-h-40]="mode() === 'week'">
          <div class="text-right text-slate-500">{{ d.date.getDate() }}</div>
          @for (it of byDay()[d.key] ?? []; track it.id) { <div class="truncate rounded bg-indigo-100 dark:bg-indigo-900 px-1 mb-0.5" [title]="it[titleKey()]">{{ it[titleKey()] }}</div> }
        </div>
      }
    </div>
  </div>`,
})
export class CalendarComponent implements OnInit {
  private api = inject(ApiService);
  ep = input.required<string>(); dateKey = input('date'); titleKey = input('title');
  heads = ['Sun','Mon','Tue','Wed','Thu','Fri','Sat'];
  anchor = signal(new Date()); mode = signal<'month' | 'week'>('month'); items = signal<any[]>([]);
  days = computed(() => {
    const a = this.anchor(); let start: Date, n: number;
    if (this.mode() === 'month') { const f = new Date(a.getFullYear(), a.getMonth(), 1); start = new Date(f); start.setDate(1 - f.getDay()); n = 42; }
    else { start = new Date(a); start.setDate(a.getDate() - a.getDay()); n = 7; }
    return Array.from({ length: n }, (_, i) => { const d = new Date(start); d.setDate(start.getDate() + i); return { date: d, key: iso(d), other: this.mode() === 'month' && d.getMonth() !== a.getMonth() }; });
  });
  byDay = computed(() => { const m: Record<string, any[]> = {}; for (const it of this.items()) (m[it[this.dateKey()]] ??= []).push(it); return m; });
  label = computed(() => this.mode() === 'month' ? this.anchor().toLocaleString('default', { month: 'long', year: 'numeric' }) : `Week of ${iso(this.days()[0].date)}`);
  ngOnInit() { this.load(); }
  setMode(m: 'month' | 'week') { this.mode.set(m); this.load(); }
  step(dir: number) {
    const a = new Date(this.anchor());
    if (this.mode() === 'month') a.setMonth(a.getMonth() + dir, 1); else a.setDate(a.getDate() + 7 * dir);
    this.anchor.set(a); this.load();
  }
  load() {
    const d = this.days(), k = this.dateKey();
    this.api.list(this.ep(), { [`${k}__gte`]: d[0].key, [`${k}__lte`]: d[d.length - 1].key, page_size: 500 }).subscribe(r => this.items.set(r.results));
  }
}
