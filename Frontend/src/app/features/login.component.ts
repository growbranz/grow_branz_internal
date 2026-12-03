import { Component, inject, signal } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';
import { AuthService } from '../core/auth.service';

@Component({
  selector: 'app-login', imports: [ReactiveFormsModule, RouterLink],
  template: `
  <div class="min-h-screen flex items-center justify-center bg-gradient-to-br from-slate-100 via-blue-50 to-indigo-100 dark:from-slate-900 dark:via-slate-800 dark:to-indigo-900 p-4">
    <div class="w-full max-w-md animate-fade-in">
      <!-- Logo Section -->
      <div class="text-center mb-8 animate-float">
        <div class="flex justify-center items-end gap-2 mb-4">
          <!-- Logo Bars - Based on the Grow Branz logo -->
          <div class="flex flex-col gap-1">
            <div class="w-3 h-3 rounded-sm bg-red-500 animate-pulse-custom" style="animation-delay: 0s;"></div>
            <div class="w-3 h-3 rounded-sm bg-red-500 opacity-70"></div>
            <div class="w-3 h-3 rounded-sm bg-red-500 opacity-40"></div>
          </div>
          <div class="flex flex-col gap-1">
            <div class="w-3 h-3 rounded-sm bg-yellow-500 animate-pulse-custom" style="animation-delay: 0.2s;"></div>
            <div class="w-3 h-3 rounded-sm bg-yellow-500 opacity-70"></div>
            <div class="w-3 h-3 rounded-sm bg-yellow-500 opacity-40"></div>
          </div>
          <div class="flex flex-col gap-1">
            <div class="w-3 h-3 rounded-sm bg-green-500 animate-pulse-custom" style="animation-delay: 0.4s;"></div>
            <div class="w-3 h-3 rounded-sm bg-green-500 opacity-70"></div>
            <div class="w-3 h-3 rounded-sm bg-green-500 opacity-40"></div>
          </div>
          <div class="flex flex-col gap-1">
            <div class="w-3 h-3 rounded-sm bg-blue-500 animate-pulse-custom" style="animation-delay: 0.6s;"></div>
            <div class="w-3 h-3 rounded-sm bg-blue-500 opacity-70"></div>
            <div class="w-3 h-3 rounded-sm bg-blue-500 opacity-40"></div>
          </div>
        </div>
        <h1 class="text-4xl font-bold text-gradient">Grow Branz</h1>
        <p class="text-slate-600 dark:text-slate-400 mt-2">Internal Management System</p>
      </div>

      <!-- Login Card -->
      <form [formGroup]="f" (ngSubmit)="submit()" class="card space-y-6">
        <div class="space-y-4">
          <div class="animate-slide-left" style="animation-delay: 0.1s;">
            <label class="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">Email</label>
            <input class="inp" formControlName="username" placeholder="Enter your email" autocomplete="username" />
          </div>
          <div class="animate-slide-right" style="animation-delay: 0.2s;">
            <label class="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">Password</label>
            <input class="inp" type="password" formControlName="password" placeholder="Enter your password" autocomplete="current-password" />
          </div>
        </div>

        @if (error()) {
          <div class="bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 text-red-600 dark:text-red-400 px-4 py-3 rounded-lg text-sm animate-fade-in">
            {{ error() }}
          </div>
        }

        <button class="btn w-full text-lg" [disabled]="f.invalid || busy()">
          @if (busy()) {
            <span class="inline-flex items-center gap-2">
              <svg class="animate-spin h-5 w-5" viewBox="0 0 24 24">
                <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4" fill="none"></circle>
                <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
              </svg>
              Signing in…
            </span>
          } @else {
            Sign in
          }
        </button>

        <div class="text-center animate-fade-in" style="animation-delay: 0.3s;">
          <a routerLink="/forgot-password" class="text-sm text-indigo-600 dark:text-indigo-400 hover:text-indigo-700 dark:hover:text-indigo-300 transition-colors">
            Forgot password?
          </a>
        </div>
      </form>

      <!-- Footer -->
      <p class="text-center text-slate-500 dark:text-slate-400 text-sm mt-6 animate-fade-in" style="animation-delay: 0.4s;">
        © 2026 Grow Branz. All rights reserved.
      </p>
    </div>
  </div>`,
  styles: `
    :host {
      display: block;
    }
  `
})
export class LoginComponent {
  private fb = inject(FormBuilder); private auth = inject(AuthService); private router = inject(Router);
  f = this.fb.nonNullable.group({ username: ['', [Validators.required, Validators.email]], password: ['', Validators.required] });
  error = signal(''); busy = signal(false);
  submit() {
    this.busy.set(true); this.error.set('');
    const { username, password } = this.f.getRawValue();
    this.auth.login(username, password).subscribe({
      next: () => this.router.navigate(['/dashboard']),
      error: () => { this.busy.set(false); this.error.set('Invalid email or password.'); },
    });
  }
}
