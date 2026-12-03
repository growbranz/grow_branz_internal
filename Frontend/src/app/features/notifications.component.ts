import { Component, inject, OnInit, signal } from '@angular/core';
import { ApiService } from '../core/api.service';

@Component({
  selector: 'app-notifications',
  template: `
  <div class="flex items-center mb-4"><h2 class="text-2xl font-semibold mr-auto">Notifications</h2>
    <button class="btn alt mr-2" (click)="generate()">Check for new</button><button class="btn" (click)="readAll()">Mark all read</button></div>
  <div class="card">
    @if (!items().length) { <p class="text-slate-500">No notifications.</p> }
    @for (n of items(); track n.id) {
      <div class="flex items-center gap-3 border-b py-2" [class.font-bold]="!n.is_read">
        <span class="text-xs rounded bg-slate-200 dark:bg-slate-700 px-2">{{ n.kind }}</span><span class="mr-auto">{{ n.message }}</span>
        <span class="text-xs text-slate-500">{{ n.created_at.slice(0,10) }}</span>
        @if (!n.is_read) { <button class="btn alt" (click)="read(n)">Mark read</button> }
      </div>
    }
  </div>`,
})
export class NotificationsComponent implements OnInit {
  private api = inject(ApiService); items = signal<any[]>([]);
  ngOnInit() { this.generate(); }
  load() { this.api.list('notifications', { page_size: 100 }).subscribe(r => this.items.set(r.results)); }
  generate() { this.api.post('notifications/generate/').subscribe(() => this.load()); }
  read(n: any) { this.api.post(`notifications/${n.id}/read/`).subscribe(() => this.load()); }
  readAll() { this.api.post('notifications/read-all/').subscribe(() => this.load()); }
}
