import { Component, inject, OnInit, signal } from '@angular/core';
import { FormBuilder, ReactiveFormsModule } from '@angular/forms';
import { ApiService } from '../core/api.service';
import { AuthService } from '../core/auth.service';

@Component({
  selector: 'app-profile', imports: [ReactiveFormsModule],
  template: `
  <div class="animate-fade-in">
    <div class="mb-8">
      <h2 class="text-3xl font-bold text-gradient mb-2">Profile & Preferences</h2>
      <p class="text-slate-600 dark:text-slate-400">Manage your account settings and preferences</p>
    </div>

    @if (msg()) {
      <div class="card mb-6 p-4" [class.bg-green-50]="!err()" [class.dark:bg-green-900/20]="!err()"
           [class.bg-red-50]="err()" [class.dark:bg-red-900/20]="err()"
           [class.text-green-600]="!err()" [class.dark:text-green-400]="!err()"
           [class.text-red-600]="err()" [class.dark:text-red-400]="err()">
        <div class="flex items-center gap-2">
          <span>{{ err() ? '⚠️' : '✅' }}</span>
          <span>{{ msg() }}</span>
        </div>
      </div>
    }

    <!-- Profile Form -->
    <form [formGroup]="f" (ngSubmit)="save()" class="card grid md:grid-cols-2 gap-6 mb-8">
      <div class="md:col-span-2 flex items-center gap-4 pb-6 border-b border-slate-200 dark:border-slate-700">
        <div class="w-16 h-16 rounded-full bg-gradient-to-br from-indigo-500 to-purple-500 flex items-center justify-center text-white text-2xl font-bold">
          {{ auth.user()?.username?.charAt(0).toUpperCase() }}
        </div>
        <div>
          <div class="font-semibold text-lg">{{ f.value.first_name }} {{ f.value.last_name }}</div>
          <div class="text-sm text-slate-500 dark:text-slate-400">{{ f.value.email }}</div>
          <div class="text-xs text-slate-400 dark:text-slate-500 mt-1">Role: {{ auth.user()?.role }}</div>
        </div>
      </div>

      <div class="space-y-2">
        <label class="block text-sm font-medium text-slate-700 dark:text-slate-300">First name</label>
        <input class="inp" formControlName="first_name" placeholder="Enter first name" />
      </div>
      <div class="space-y-2">
        <label class="block text-sm font-medium text-slate-700 dark:text-slate-300">Last name</label>
        <input class="inp" formControlName="last_name" placeholder="Enter last name" />
      </div>
      <div class="space-y-2">
        <label class="block text-sm font-medium text-slate-700 dark:text-slate-300">Email</label>
        <input class="inp" type="email" formControlName="email" placeholder="Enter email" />
      </div>
      <div class="space-y-2">
        <label class="block text-sm font-medium text-slate-700 dark:text-slate-300">Theme</label>
        <select class="inp" formControlName="theme">
          <option value="light">☀️ Light</option>
          <option value="dark">🌙 Dark</option>
        </select>
      </div>
      <div class="space-y-2">
        <label class="block text-sm font-medium text-slate-700 dark:text-slate-300">Date format</label>
        <select class="inp" formControlName="date_format">
          <option>DD/MM/YYYY</option>
          <option>MM/DD/YYYY</option>
          <option>YYYY-MM-DD</option>
        </select>
      </div>
      <div class="space-y-2">
        <label class="block text-sm font-medium text-slate-700 dark:text-slate-300">Time zone</label>
        <input class="inp" formControlName="timezone" placeholder="e.g., Asia/Kolkata" />
      </div>
      <div class="md:col-span-2 flex items-center gap-3 p-4 bg-slate-50 dark:bg-slate-700/50 rounded-lg">
        <input type="checkbox" formControlName="notifications_enabled" class="w-5 h-5 rounded" />
        <label class="text-sm font-medium text-slate-700 dark:text-slate-300">Enable notifications</label>
      </div>
      <div class="md:col-span-2">
        <button class="btn px-8 py-3 text-lg" [disabled]="f.invalid">
          💾 Save preferences
        </button>
      </div>
    </form>

    <!-- Change Password Form -->
    <form [formGroup]="pw" (ngSubmit)="changePw()" class="card grid md:grid-cols-2 gap-6">
      <div class="md:col-span-2 flex items-center gap-2 pb-4 border-b border-slate-200 dark:border-slate-700">
        <span class="text-2xl">🔐</span>
        <h3 class="font-semibold text-lg">Change password</h3>
      </div>
      <div class="space-y-2">
        <label class="block text-sm font-medium text-slate-700 dark:text-slate-300">Current password</label>
        <input class="inp" type="password" placeholder="Enter current password" formControlName="old_password" />
      </div>
      <div class="space-y-2">
        <label class="block text-sm font-medium text-slate-700 dark:text-slate-300">New password</label>
        <input class="inp" type="password" placeholder="Enter new password" formControlName="new_password" />
      </div>
      <div class="md:col-span-2">
        <button class="btn px-8 py-3 text-lg" [disabled]="pw.invalid">
          🔑 Change password
        </button>
      </div>
    </form>
  </div>`,
  styles: `
    :host {
      display: block;
    }
  `
})
export class ProfileComponent implements OnInit {
  private fb = inject(FormBuilder); private api = inject(ApiService); private auth = inject(AuthService);
  msg = signal(''); err = signal(false);
  f = this.fb.nonNullable.group({ first_name: [''], last_name: [''], email: [''], theme: ['light'], date_format: ['DD/MM/YYYY'], timezone: ['Asia/Kolkata'], notifications_enabled: [true] });
  pw = this.fb.nonNullable.group({ old_password: [''], new_password: [''] });
  ngOnInit() { this.api.raw('auth/me/').subscribe(u => this.f.patchValue(u)); }
  save() {
    this.api.patch('auth/me/', this.f.getRawValue()).subscribe({
      next: u => { this.auth.user.set(u); document.documentElement.classList.toggle('dark', u.theme === 'dark'); localStorage.setItem('gb_dark', u.theme === 'dark' ? '1' : '0'); this.show('Saved successfully!', false); },
      error: e => this.show(JSON.stringify(e.error), true) });
  }
  changePw() {
    this.api.post('auth/change-password/', this.pw.getRawValue()).subscribe({ next: () => { this.pw.reset(); this.show('Password changed successfully!', false); }, error: e => this.show(JSON.stringify(e.error), true) });
  }
  private show(m: string, e: boolean) { this.msg.set(m); this.err.set(e); }
}
