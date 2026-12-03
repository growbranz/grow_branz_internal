import { TestBed } from '@angular/core/testing';
import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { provideRouter } from '@angular/router';
import { AuthService } from './auth.service';

describe('AuthService', () => {
  let auth: AuthService, ctrl: HttpTestingController;
  beforeEach(() => {
    localStorage.clear();
    TestBed.configureTestingModule({ providers: [provideRouter([]), provideHttpClient(), provideHttpClientTesting()] });
    auth = TestBed.inject(AuthService); ctrl = TestBed.inject(HttpTestingController);
  });
  it('stores tokens and loads the profile on login', () => {
    let done = false;
    auth.login('a', 'b').subscribe(() => (done = true));
    ctrl.expectOne('/api/auth/login/').flush({ access: 'A', refresh: 'R' });
    ctrl.expectOne('/api/auth/me/').flush({ username: 'a', role: 'owner', modules: [] });
    expect(done).toBe(true); expect(auth.access).toBe('A'); expect(auth.refresh).toBe('R'); expect(auth.user().username).toBe('a');
  });
  it('canAccess follows role and module grants', () => {
    auth.user.set({ role: 'owner', modules: [] }); expect(auth.canAccess('settings')).toBe(true);
    auth.user.set({ role: 'personal', modules: [] }); expect(auth.canAccess('personal')).toBe(true); expect(auth.canAccess('crm')).toBe(false);
    auth.user.set({ role: 'employee', modules: [{ module: 'crm', can_view: true }] }); expect(auth.canAccess('crm')).toBe(true); expect(auth.canAccess('marketing')).toBe(false);
  });
  it('logout clears tokens and user', () => {
    localStorage.setItem('gb_access', 'x'); auth.user.set({ role: 'owner' }); auth.logout();
    expect(auth.access).toBeNull(); expect(auth.user()).toBeNull();
  });
});
