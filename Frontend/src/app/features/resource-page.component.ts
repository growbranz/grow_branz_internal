import { Component, inject, signal } from '@angular/core';
import { FormControl, FormGroup, FormsModule, ReactiveFormsModule } from '@angular/forms';
import { ActivatedRoute, Router } from '@angular/router';
import { ApiService } from '../core/api.service';
import { Resource, RowAction } from '../core/resources';
import { CalendarComponent } from './calendar.component';

@Component({
  selector: 'app-resource-page', imports: [ReactiveFormsModule, FormsModule, CalendarComponent],
  template: `
  <div class="flex flex-wrap gap-2 items-center mb-4">
    <h2 class="text-2xl font-semibold mr-auto">{{ cfg.title }}</h2>
    <input class="inp !w-48" placeholder="Search…" [(ngModel)]="search" (keyup.enter)="reload()" />
    @if (cfg.filter) {
      <select class="inp !w-44" [(ngModel)]="filterVal" (change)="reload()">
        <option value="">All</option>@for (o of cfg.filter.options; track o) { <option [value]="o">{{ o }}</option> }
      </select>
    }
    @if (cfg.calendar) { <button class="btn alt" (click)="view.set(view() === 'list' ? 'calendar' : 'list')">{{ view() === 'list' ? 'Calendar view' : 'List view' }}</button> }
    @if (cfg.export) {
      <input class="inp !w-28" placeholder="YYYY-MM" title="Optional month filter for exports" [(ngModel)]="exportMonth" />
      @for (e of cfg.export; track e.name) {
        <button class="btn alt" (click)="doExport(e.name, 'xlsx')">{{ e.label }} XLSX</button>
        <button class="btn alt" (click)="doExport(e.name, 'pdf')">{{ e.label }} PDF</button>
      }
    }
    @if (!cfg.noCreate) { <button class="btn" (click)="openForm(null)">+ New</button> }
  </div>
  @if (msg()) { <div class="card mb-3 text-sm whitespace-pre-wrap" [class.text-red-600]="isErr()">{{ msg() }}</div> }
  @if (formOpen()) {
    <form [formGroup]="form" (ngSubmit)="save()" class="card mb-4 grid grid-cols-1 md:grid-cols-2 gap-3">
      @for (f of cfg.fields; track f.key) {
        <label class="flex flex-col text-sm gap-1" [class]="f.type === 'textarea' || f.type === 'items' ? 'md:col-span-2' : ''">{{ f.label }}{{ f.required ? ' *' : '' }}
          @switch (f.type) {
            @case ('textarea') { <textarea class="inp" rows="3" [formControlName]="f.key"></textarea> }
            @case ('select') { <select class="inp" [formControlName]="f.key">@for (o of f.options; track o) { <option [value]="o">{{ o }}</option> }</select> }
            @case ('fk') { <select class="inp" [formControlName]="f.key"><option value="">— none —</option>
              @for (o of fkOpts()[f.key] ?? []; track o.id) { <option [value]="o.id">{{ o[f.fk!.label] }}</option> }</select> }
            @case ('items') {
              <div class="space-y-2">
                @for (it of items; track $index) {
                  <div class="flex gap-2">
                    <input class="inp" placeholder="Description" [ngModelOptions]="{standalone:true}" [(ngModel)]="it.description" />
                    <input class="inp !w-24" type="number" placeholder="Qty" [ngModelOptions]="{standalone:true}" [(ngModel)]="it.quantity" />
                    <input class="inp !w-32" type="number" placeholder="Unit price" [ngModelOptions]="{standalone:true}" [(ngModel)]="it.unit_price" />
                    <button type="button" class="btn danger" (click)="items.splice($index,1)">×</button>
                  </div>
                }
                <button type="button" class="btn alt" (click)="items.push({description:'',quantity:1,unit_price:0})">+ Add item</button>
              </div> }
            @case ('checkbox') { <input type="checkbox" class="!w-5 !h-5" [formControlName]="f.key" /> }
            @default { <input class="inp" [type]="f.type" [formControlName]="f.key" /> }
          }
        </label>
      }
      <div class="md:col-span-2 flex gap-2"><button class="btn" [disabled]="form.invalid">Save</button>
        <button type="button" class="btn alt" (click)="formOpen.set(false)">Cancel</button></div>
    </form>
  }
  @if (view() === 'calendar' && cfg.calendar) {
    <app-calendar [ep]="cfg.ep" [dateKey]="cfg.calendar.dateKey" [titleKey]="cfg.calendar.titleKey" />
  } @else {
  <div class="card overflow-x-auto">
    @if (loading()) { <p>Loading…</p> }
    @else if (rows().length === 0) { <p class="text-slate-500">No records found.</p> }
    @else {
      <table class="w-full text-sm">
        <thead><tr class="text-left border-b">@for (c of cfg.columns; track c) { <th class="p-2 capitalize">{{ c.replaceAll('_',' ') }}</th> }<th></th></tr></thead>
        <tbody>@for (r of rows(); track r.id) {
          <tr class="border-b">@for (c of cfg.columns; track c) { <td class="p-2">{{ fmt(r[c]) }}</td> }
            <td class="p-2 text-right whitespace-nowrap">
              @for (a of cfg.rowActions ?? []; track a.label) { <button class="btn alt mr-1" (click)="run(a, r)">{{ a.label }}</button> }
              @if (!cfg.noEdit) { <button class="btn alt" (click)="openForm(r)">Edit</button> }
              @if (!cfg.noDelete) { <button class="btn danger ml-1" (click)="del(r)">Delete</button> }</td></tr> }
        </tbody>
      </table>
      <div class="flex justify-between items-center mt-3 text-sm">
        <span>{{ count() }} records</span>
        <span><button class="btn alt" [disabled]="page()<=1" (click)="go(-1)">Prev</button>
          <span class="mx-2">Page {{ page() }}</span>
          <button class="btn alt" [disabled]="page()*20>=count()" (click)="go(1)">Next</button></span>
      </div>
    }
  </div>
  }`,
})
export class ResourcePageComponent {
  private api = inject(ApiService); private route = inject(ActivatedRoute); private router = inject(Router);
  cfg!: Resource;
  rows = signal<any[]>([]); count = signal(0); page = signal(1); loading = signal(false);
  formOpen = signal(false); editing: any = null; form = new FormGroup({});
  items: any[] = []; fkOpts = signal<Record<string, any[]>>({});
  search = ''; filterVal = ''; exportMonth = ''; view = signal<'list' | 'calendar'>('list');
  msg = signal(''); isErr = signal(false);

  constructor() {
    this.cfg = this.route.snapshot.data['cfg'];
    this.reload();
    this.cfg.fields.filter(f => f.type === 'fk').forEach(f =>
      this.api.list(f.fk!.ep, { page_size: 500 }).subscribe(r => this.fkOpts.update(o => ({ ...o, [f.key]: r.results }))));
  }
  fmt(v: any) { return v === true ? 'Yes' : v === false ? 'No' : v ?? ''; }
  reload() { this.page.set(1); this.load(); }
  go(d: number) { this.page.update(p => p + d); this.load(); }
  load() {
    this.loading.set(true);
    const p: any = { page: this.page(), search: this.search };
    if (this.cfg.filter && this.filterVal) p[this.cfg.filter.key] = this.filterVal;
    this.api.list(this.cfg.ep, p).subscribe({
      next: r => { this.rows.set(r.results); this.count.set(r.count); this.loading.set(false); },
      error: e => { this.loading.set(false); this.fail(e); },
    });
  }
  openForm(row: any) {
    this.editing = row; this.msg.set('');
    const g: Record<string, FormControl> = {};
    this.cfg.fields.filter(f => f.type !== 'items').forEach(f => {
      const v = row ? row[f.key] : f.type === 'select' ? f.options![0] : f.type === 'checkbox' ? true : '';
      g[f.key] = new FormControl(v ?? '');
    });
    this.form = new FormGroup(g);
    this.items = row?.items ? row.items.map((i: any) => ({ ...i })) : [];
    this.formOpen.set(true);
  }
  save() {
    const body: any = {};
    for (const f of this.cfg.fields) {
      if (f.type === 'items') { body.items = this.items; continue; }
      let v = (this.form.value as any)[f.key];
      if (f.type === 'password' && !v) continue;
      if (v === '' || v == null) { if (['date','datetime-local','number','fk'].includes(f.type)) v = null; else if (!f.required && this.editing == null) continue; }
      body[f.key] = v;
    }
    const req = this.editing ? this.api.update(this.cfg.ep, this.editing.id, body) : this.api.create(this.cfg.ep, body);
    req.subscribe({ next: () => { this.formOpen.set(false); this.ok('Saved.'); this.load(); }, error: e => this.fail(e) });
  }
  del(r: any) {
    if (!confirm('Delete this record?')) return;
    this.api.remove(this.cfg.ep, r.id).subscribe({ next: () => { this.ok('Deleted.'); this.load(); }, error: e => this.fail(e) });
  }
  run(a: RowAction, r: any) {
    let extra = '';
    if (a.prompt) { const v = prompt(a.prompt); if (!v) return; extra = v; }
    if (a.kind === 'link') { this.router.navigateByUrl(a.url!.replace(':id', r.id)); return; }
    if (a.kind === 'download') {
      let url = a.url!.replace(':id', r.id); if (extra) url += `${url.includes('?') ? '&' : '?'}month=${encodeURIComponent(extra)}`;
      this.api.download(url, `${this.cfg.path}-${r.id}.${a.ext}`).subscribe({ error: e => this.fail(e) }); return;
    }
    const body = a.path === 'reset-password' ? { new_password: extra } : {};
    this.api.post(`${this.cfg.ep}/${r.id}/${a.path}/`, body).subscribe({ next: () => { this.ok(`${a.label}: done.`); this.load(); }, error: e => this.fail(e) });
  }
  doExport(name: string, file: 'xlsx' | 'pdf') {
    let url = `reports/${name}/?file=${file}`;
    if (this.exportMonth) url += `&month=${encodeURIComponent(this.exportMonth)}`;
    if (this.cfg.filter && this.filterVal) url += `&${this.cfg.filter.key}=${encodeURIComponent(this.filterVal)}`;
    this.api.download(url, `${name}.${file}`).subscribe({ error: e => this.fail(e) });
  }
  private ok(m: string) { this.isErr.set(false); this.msg.set(m); }
  private fail(e: any) {
    this.isErr.set(true);
    this.msg.set(e.status === 403 ? 'Permission denied.' : e.error instanceof Blob ? 'Request failed.' : JSON.stringify(e.error ?? 'Request failed', null, 1));
  }
}
