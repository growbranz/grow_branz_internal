import { Injectable, inject, signal } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Router } from '@angular/router';
import { switchMap, tap } from 'rxjs';

@Injectable({ providedIn: 'root' })
export class AuthService {
  private http = inject(HttpClient);
  private router = inject(Router);
  user = signal<any | null>(null);
  get access() { return localStorage.getItem('gb_access'); }
  get refresh() { return localStorage.getItem('gb_refresh'); }
  private store(t: any) {
    if (t.access) localStorage.setItem('gb_access', t.access);
    if (t.refresh) localStorage.setItem('gb_refresh', t.refresh);
  }
  login(username: string, password: string) {
    return this.http.post<any>('/api/auth/login/', { username, password })
      .pipe(tap(t => this.store(t)), switchMap(() => this.loadMe()));
  }
  loadMe() { return this.http.get<any>('/api/auth/me/').pipe(tap(u => this.user.set(u))); }
  refreshToken() {
    return this.http.post<any>('/api/auth/refresh/', { refresh: this.refresh }).pipe(tap(t => this.store(t)));
  }
  logout() {
    localStorage.removeItem('gb_access'); localStorage.removeItem('gb_refresh');
    this.user.set(null); this.router.navigate(['/login']);
  }
  /** UI hint only. The Django backend is the real authority. */
  canAccess(module: string): boolean {
    const u = this.user(); if (!u) return false;
    if (u.role === 'owner') return true;
    if (u.role === 'personal') return module === 'personal';
    return (u.modules || []).some((m: any) => m.module === module && m.can_view);
  }
}
