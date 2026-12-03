import { TestBed } from '@angular/core/testing';
import { UrlTree, provideRouter } from '@angular/router';
import { provideHttpClient } from '@angular/common/http';
import { provideHttpClientTesting } from '@angular/common/http/testing';
import { AuthService } from './auth.service';
import { authGuard, moduleGuard } from './guards';

describe('guards', () => {
  beforeEach(() => { localStorage.clear(); TestBed.configureTestingModule({ providers: [provideRouter([]), provideHttpClient(), provideHttpClientTesting()] }); });
  const run = (g: any, data: any = {}) => TestBed.runInInjectionContext(() => g({ data } as any, {} as any));
  it('authGuard redirects to /login without a token', () => { expect(run(authGuard)).toBeInstanceOf(UrlTree); });
  it('authGuard allows when token and user exist', () => {
    localStorage.setItem('gb_access', 'x'); TestBed.inject(AuthService).user.set({ role: 'owner' }); expect(run(authGuard)).toBe(true);
  });
  it('moduleGuard blocks modules the user cannot access', () => {
    TestBed.inject(AuthService).user.set({ role: 'employee', modules: [{ module: 'crm', can_view: true }] });
    expect(run(moduleGuard, { module: 'crm' })).toBe(true); expect(run(moduleGuard, { module: 'personal' })).toBeInstanceOf(UrlTree);
  });
});
