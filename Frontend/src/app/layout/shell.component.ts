import { Component, computed, inject, signal } from '@angular/core';
import { NavigationEnd, Router, RouterLink, RouterLinkActive, RouterOutlet } from '@angular/router';
import { filter } from 'rxjs';
import { AuthService } from '../core/auth.service';
import { ApiService } from '../core/api.service';
import { MODULES } from '../core/resources';

@Component({
  selector: 'app-shell', imports: [RouterOutlet, RouterLink, RouterLinkActive],
  template: `
  <div class="flex min-h-screen bg-gradient-to-br from-slate-50 via-blue-50 to-indigo-50 dark:from-slate-900 dark:via-slate-800 dark:to-indigo-900 text-slate-800 dark:text-slate-100">
    <!-- Sidebar -->
    <aside [class.translate-x-0]="sidebarOpen()" [class.-translate-x-full]="!sidebarOpen()" class="fixed md:sticky md:top-0 z-50 w-60 h-screen bg-white dark:bg-slate-800 border-r border-slate-200 dark:border-slate-700 flex flex-col transition-transform duration-300 md:translate-x-0">
      <!-- Logo -->
      <div class="p-3 border-b border-slate-200 dark:border-slate-700">
        <div class="flex items-center justify-center">
          <img [src]="isDark() ? '/dark-logo.png' : '/logos
          .png'" alt="Grow Branz" class="h-20 w-20 object-contain">
        </div>
      </div>

      <!-- Navigation -->
      <nav class="flex-1 overflow-y-auto p-3 space-y-1">
        <a routerLink="/dashboard" routerLinkActive="bg-indigo-50 dark:bg-indigo-900/30 text-indigo-600 dark:text-indigo-400"
           class="flex items-center gap-3 px-4 py-3 rounded-lg hover:bg-slate-100 dark:hover:bg-slate-700 transition-all duration-200">
          <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2V6zM14 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2V6zM4 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2v-2zM14 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2v-2z"></path></svg>
          <span class="font-medium">Dashboard</span>
        </a>
        <a routerLink="/dashboard" routerLinkActive="bg-indigo-50 dark:bg-indigo-900/30 text-indigo-600 dark:text-indigo-400"
           class="flex items-center gap-3 px-4 py-3 rounded-lg hover:bg-slate-100 dark:hover:bg-slate-700 transition-all duration-200">
          <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z"></path></svg>
          <span class="font-medium">Common Dashboard</span>
        </a>
        @if (key() !== 'home') {
          <a [routerLink]="['/', key(), 'dashboard']" routerLinkActive="bg-indigo-50 dark:bg-indigo-900/30 text-indigo-600 dark:text-indigo-400"
             class="flex items-center gap-3 px-4 py-3 rounded-lg hover:bg-slate-100 dark:hover:bg-slate-700 transition-all duration-200">
            <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 5a1 1 0 011-1h14a1 1 0 011 1v2a1 1 0 01-1 1H5a1 1 0 01-1-1V5zM4 13a1 1 0 011-1h6a1 1 0 011 1v6a1 1 0 01-1 1H5a1 1 0 01-1-1v-6zM16 13a1 1 0 011-1h2a1 1 0 011 1v6a1 1 0 01-1 1h-2a1 1 0 01-1-1v-6z"></path></svg>
            <span class="font-medium">Module Dashboard</span>
          </a>
          @for (r of mod().resources; track r.path) {
            <a [routerLink]="['/', key(), r.path]" routerLinkActive="bg-indigo-50 dark:bg-indigo-900/30 text-indigo-600 dark:text-indigo-400"
               class="flex items-center gap-3 px-4 py-3 rounded-lg hover:bg-slate-100 dark:hover:bg-slate-700 transition-all duration-200">
              <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-6 9l2 2 4-4"></path></svg>
              <span class="font-medium">{{ r.title }}</span>
            </a>
          }
        }
      </nav>

      <!-- User Profile -->
      <div class="p-4 border-t border-slate-200 dark:border-slate-700">
        <div class="flex items-center gap-3">
          <div class="w-10 h-10 rounded-full bg-gradient-to-br from-indigo-500 to-purple-500 flex items-center justify-center text-white font-bold">
            {{ auth.user()?.username?.charAt(0).toUpperCase() }}
          </div>
          <div class="flex-1">
            <div class="font-medium text-sm">{{ auth.user()?.username }}</div>
            <div class="text-xs text-slate-500 dark:text-slate-400">Premium User</div>
          </div>
        </div>
      </div>
    </aside>

    <!-- Overlay for mobile -->
    @if (sidebarOpen()) {
      <div class="fixed inset-0 bg-black/50 z-40 md:hidden" (click)="sidebarOpen.set(false)"></div>
    }

    <!-- Main Content -->
    <div class="flex-1 flex flex-col">
      <!-- Header - Static/Fixed -->
      <header class="sticky top-0 z-40 h-16 bg-white/95 dark:bg-slate-800/95 backdrop-blur-lg border-b border-slate-200 dark:border-slate-700 flex items-center justify-between px-6 shadow-sm">
        <div class="flex items-center gap-4 flex-1">
          <button class="md:hidden p-2 rounded-lg hover:bg-slate-100 dark:hover:bg-slate-700" (click)="sidebarOpen.set(!sidebarOpen())">
            @if (sidebarOpen()) {
              <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path></svg>
            } @else {
              <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6h16M4 12h16M4 18h16"></path></svg>
            }
          </button>
          <div class="relative flex-1 max-w-md">
            <svg class="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-slate-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"></path></svg>
            <input
              type="text"
              placeholder="Search modules, goals..."
              class="w-full pl-10 pr-4 py-2 bg-slate-100 dark:bg-slate-700 border-0 rounded-lg focus:ring-2 focus:ring-indigo-500 dark:focus:ring-indigo-400 transition-all"
            />
            <span class="absolute right-3 top-1/2 -translate-y-1/2 text-xs text-slate-400 bg-slate-200 dark:bg-slate-600 px-2 py-0.5 rounded">
              Ctrl + K
            </span>
          </div>
        </div>
        <div class="flex items-center gap-3">
          <button class="btn alt px-4 py-2 flex items-center gap-2 hover:scale-105 transition-transform" (click)="open.set(!open())">
            <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2V6zM14 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2V6zM4 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2v-2zM14 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2v-2z"></path></svg>
            <span class="hidden sm:inline">Modules</span>
          </button>
          <button class="p-2 rounded-lg hover:bg-slate-100 dark:hover:bg-slate-700 transition-colors" (click)="toggleTheme()" title="Toggle Theme">
            @if (isDark()) {
              <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 3v1m0 16v1m9-9h-1M4 12H3m15.364 6.364l-.707-.707M6.343 6.343l-.707-.707m12.728 0l-.707.707M6.343 17.657l-.707.707M16 12a4 4 0 11-8 0 4 4 0 018 0z"></path></svg>
            } @else {
              <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M20.354 15.354A9 9 0 018.646 3.646 9.003 9.003 0 0012 21a9.003 9.003 0 008.354-5.646z"></path></svg>
            }
          </button>
          <a routerLink="/notifications" class="relative p-2 rounded-lg hover:bg-slate-100 dark:hover:bg-slate-700 transition-colors" title="Notifications">
            <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 17h5l-1.405-1.405A2.032 2.032 0 0118 14.158V11a6.002 6.002 0 00-4-5.659V5a2 2 0 10-4 0v.341C7.67 6.165 6 8.388 6 11v3.159c0 .538-.214 1.055-.595 1.436L4 17h5m6 0v1a3 3 0 11-6 0v-1m6 0H9"></path></svg>
            @if (unread() > 0) {
              <span class="absolute -top-1 -right-1 bg-red-500 text-white text-xs rounded-full w-5 h-5 flex items-center justify-center font-bold">
                {{ unread() }}
              </span>
            }
          </a>
          <div class="relative">
            <button class="flex items-center gap-2 px-3 py-2 rounded-lg hover:bg-slate-100 dark:hover:bg-slate-700 transition-colors" (click)="userMenuOpen.set(!userMenuOpen())">
              <div class="w-8 h-8 rounded-full bg-gradient-to-br from-indigo-500 to-purple-500 flex items-center justify-center text-white font-bold text-sm">
                {{ auth.user()?.username?.charAt(0).toUpperCase() }}
              </div>
              <span class="hidden sm:inline text-sm font-medium">{{ auth.user()?.username }}</span>
              <span class="hidden sm:inline text-xs text-slate-500 dark:text-slate-400">({{ auth.user()?.role }})</span>
              <svg class="w-4 h-4 text-slate-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"></path></svg>
            </button>
            @if (userMenuOpen()) {
              <div class="absolute right-0 top-full mt-2 w-64 bg-white dark:bg-slate-800 rounded-xl shadow-xl border border-slate-200 dark:border-slate-700 z-50 overflow-hidden">
                <!-- User Info Header -->
                <div class="p-4 bg-gradient-to-r from-indigo-500 to-purple-600 text-white">
                  <div class="flex items-center gap-3">
                    <div class="w-12 h-12 rounded-full bg-white/20 flex items-center justify-center text-white font-bold text-xl">
                      {{ auth.user()?.username?.charAt(0).toUpperCase() }}
                    </div>
                    <div>
                      <div class="font-semibold text-lg">{{ auth.user()?.username }}</div>
                      <div class="text-sm text-indigo-100 capitalize">{{ auth.user()?.role }}</div>
                    </div>
                  </div>
                </div>
                <!-- Menu Items -->
                <div class="p-2">
                  <a routerLink="/profile" class="flex items-center gap-3 px-4 py-3 hover:bg-slate-100 dark:hover:bg-slate-700 rounded-lg transition-colors">
                    <svg class="w-5 h-5 text-slate-500" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z"></path></svg>
                    <span class="text-slate-700 dark:text-slate-200">Profile</span>
                  </a>
                  <a routerLink="/settings" class="flex items-center gap-3 px-4 py-3 hover:bg-slate-100 dark:hover:bg-slate-700 rounded-lg transition-colors">
                    <svg class="w-5 h-5 text-slate-500" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z"></path><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"></path></svg>
                    <span class="text-slate-700 dark:text-slate-200">Settings</span>
                  </a>
                  <div class="border-t border-slate-200 dark:border-slate-700 my-2"></div>
                  <button class="flex items-center gap-3 px-4 py-3 hover:bg-red-50 dark:hover:bg-red-900/20 text-red-600 dark:text-red-400 rounded-lg transition-colors w-full" (click)="auth.logout()">
                    <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1"></path></svg>
                    <span>Logout</span>
                  </button>
                </div>
              </div>
            }
          </div>
        </div>
      </header>

      <!-- Module Dropdown -->
      @if (open()) {
        <div class="absolute right-6 top-20 z-50 bg-white dark:bg-slate-800 rounded-2xl shadow-2xl border border-slate-200 dark:border-slate-700 p-5 w-96 animate-fade-in overflow-hidden">
          <div class="mb-4 pb-3 border-b border-slate-200 dark:border-slate-700">
            <h3 class="text-lg font-bold text-slate-800 dark:text-slate-100">Select Module</h3>
          </div>
          <div class="grid grid-cols-2 gap-3">
            @for (m of modules(); track m.key; let i = $index) {
              <a [routerLink]="['/', m.key, 'dashboard']" (click)="open.set(false)"
                 class="group flex flex-col items-center p-4 rounded-xl border-2 transition-all duration-300 hover:scale-105 hover:shadow-xl hover:-translate-y-1"
                 [style.animation-delay.ms]="i * 50"
                 [class.border-indigo-500]="key() === m.key"
                 [class.border-slate-200]="key() !== m.key"
                 [class.dark:border-slate-600]="key() !== m.key"
                 [class.bg-gradient-to-br]="key() === m.key"
                 [class.from-indigo-50]="key() === m.key"
                 [class.to-purple-50]="key() === m.key"
                 [class.dark:from-indigo-900/30]="key() === m.key"
                 [class.dark:to-purple-900/30]="key() === m.key"
                 [class.hover:from-indigo-100]="key() !== m.key"
                 [class.hover:to-purple-100]="key() !== m.key">
                <div class="w-12 h-12 rounded-full flex items-center justify-center mb-3 transition-transform group-hover:rotate-12" [style.background-color]="m.color">
                  @switch (m.key) {
                    @case ('home') {
                      <svg class="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6"></path></svg>
                    }
                    @case ('personal') {
                      <svg class="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z"></path></svg>
                    }
                    @case ('crm') {
                      <svg class="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0zm6 3a2 2 0 11-4 0 2 2 0 014 0zM7 10a2 2 0 11-4 0 2 2 0 014 0z"></path></svg>
                    }
                    @case ('marketing') {
                      <svg class="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M11 5.882V19.24a1.76 1.76 0 01-3.417.592l-2.147-2.147a1.701 1.701 0 010-2.404l2.147-2.147a1.76 1.76 0 011.594-.593V5.882a2 2 0 012-2h2a2 2 0 012 2v.293l2.446-2.445a1.701 1.701 0 012.404 0l2.446 2.445a1.701 1.701 0 010 2.404l-2.446 2.445a1.701 1.701 0 01-2.404 0l-2.446-2.445A2 2 0 0112 12.293V5.882z"></path></svg>
                    }
                    @default {
                      <svg class="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-6 9l2 2 4-4"></path></svg>
                    }
                  }
                </div>
                <span class="text-sm font-semibold text-center text-slate-700 dark:text-slate-200 group-hover:text-indigo-600 dark:group-hover:text-indigo-400 transition-colors">{{ m.label }}</span>
              </a>
            }
          </div>
        </div>
      }

      <!-- Main Content Area -->
      <main class="p-6">
        <router-outlet />
      </main>
    </div>
  </div>`,
  styles: `
    :host {
      display: block;
    }
  `
})
export class ShellComponent {
  auth = inject(AuthService);
  private router = inject(Router);
  private api = inject(ApiService);
  open = signal(false);
  unread = signal(0);
  sidebarOpen = signal(false);
  userMenuOpen = signal(false);
  isDark = signal(false);
  private url = signal(this.router.url);

  key = computed(() => {
    const k = this.url().split('/')[1];
    return MODULES[k] ? k : 'home';
  });

  mod = computed(() =>
    MODULES[this.key()] ?? { label: 'Grow Branz', icon: '🏠', color: '#6366f1', resources: [] }
  );

  modules = computed(() =>
    Object.entries(MODULES)
      .filter(([k]) => this.auth.canAccess(k))
      .map(([key, m]) => ({ key, ...m }))
  );

  crumb = computed(() =>
    this.url().split('?')[0].split('/').filter(Boolean).join(' / ') || 'dashboard'
  );

  constructor() {
    this.router.events
      .pipe(filter((e) => e instanceof NavigationEnd))
      .subscribe(() => {
        this.url.set(this.router.url);
        this.refreshUnread();
      });
    this.isDark.set(localStorage.getItem('gb_dark') === '1');
    if (this.isDark()) {
      document.documentElement.classList.add('dark');
    }
  }

  refreshUnread() {
    this.api.raw('notifications/unread-count/').subscribe({
      next: (r: any) => this.unread.set(r.count),
      error: () => {},
    });
  }

  toggleTheme() {
    const d = document.documentElement.classList.toggle('dark');
    this.isDark.set(d);
    localStorage.setItem('gb_dark', d ? '1' : '0');
  }
}
