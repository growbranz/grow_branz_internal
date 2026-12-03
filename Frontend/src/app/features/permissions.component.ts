import { Component, inject, OnInit, signal } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { forkJoin } from 'rxjs';
import { ApiService } from '../core/api.service';

const ACTIONS = ['view', 'create', 'edit', 'delete', 'export'];
@Component({
  selector: 'app-permissions',
  template: `
  <h2 class="text-2xl font-semibold mb-1">Module permissions</h2><p class="text-sm text-slate-500 mb-4">User: {{ username() }}. The Owner role always has full access.</p>
  @if (msg()) { <div class="card mb-3 text-sm">{{ msg() }}</div> }
  <div class="card overflow-x-auto"><table class="text-sm w-full">
    <thead><tr class="text-left"><th class="p-2">Module</th>@for (a of actions; track a) { <th class="p-2 capitalize">{{ a }}</th> }</tr></thead>
    <tbody>@for (m of modules(); track m.key) { <tr class="border-t"><td class="p-2">{{ m.label }}</td>
      @for (a of actions; track a) { <td class="p-2"><input type="checkbox" [checked]="grid()[m.key]?.['can_' + a]" (change)="toggle(m.key, a, $any($event.target).checked)" /></td> }</tr> }</tbody>
  </table><button class="btn mt-4" (click)="save()">Save permissions</button></div>`,
})
export class PermissionsComponent implements OnInit {
  private api = inject(ApiService); private route = inject(ActivatedRoute);
  actions = ACTIONS; modules = signal<{ key: string; label: string }[]>([]); grid = signal<Record<string, any>>({}); username = signal(''); msg = signal('');
  private id = Number(this.route.snapshot.paramMap.get('id'));
  ngOnInit() {
    forkJoin([this.api.raw('permissions/'), this.api.raw(`users/${this.id}/permissions/`), this.api.get('users', this.id)]).subscribe(([mx, perms, u]) => {
      this.modules.set(mx.modules); this.username.set(u.username);
      this.grid.set(Object.fromEntries(perms.map((p: any) => [p.module, p])));
    });
  }
  toggle(m: string, a: string, v: boolean) { this.grid.update(g => ({ ...g, [m]: { ...(g[m] ?? { module: m }), module: m, ['can_' + a]: v } })); }
  save() {
    const rows = Object.values(this.grid()).filter((r: any) => ACTIONS.some(a => r['can_' + a]));
    this.api.put(`users/${this.id}/permissions/`, rows).subscribe({ next: () => this.msg.set('Permissions saved.'), error: () => this.msg.set('Save failed (owner access required).') });
  }
}
