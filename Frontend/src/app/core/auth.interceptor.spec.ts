import { TestBed } from '@angular/core/testing';
import { HttpClient, provideHttpClient, withInterceptors } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { provideRouter } from '@angular/router';
import { authInterceptor } from './auth.interceptor';

describe('authInterceptor', () => {
  let http: HttpClient, ctrl: HttpTestingController;
  beforeEach(() => {
    localStorage.clear(); localStorage.setItem('gb_access', 'old'); localStorage.setItem('gb_refresh', 'R');
    TestBed.configureTestingModule({ providers: [provideRouter([]), provideHttpClient(withInterceptors([authInterceptor])), provideHttpClientTesting()] });
    http = TestBed.inject(HttpClient); ctrl = TestBed.inject(HttpTestingController);
  });
  it('adds the bearer token', () => {
    http.get('/api/crm/leads/').subscribe();
    const r = ctrl.expectOne('/api/crm/leads/'); expect(r.request.headers.get('Authorization')).toBe('Bearer old'); r.flush({});
  });
  it('does not add a token to login', () => {
    http.post('/api/auth/login/', {}).subscribe();
    const r = ctrl.expectOne('/api/auth/login/'); expect(r.request.headers.has('Authorization')).toBe(false); r.flush({});
  });
  it('refreshes once on 401 and retries with the new token', () => {
    let body: any; http.get('/api/crm/leads/').subscribe(b => (body = b));
    ctrl.expectOne('/api/crm/leads/').flush({}, { status: 401, statusText: 'Unauthorized' });
    ctrl.expectOne('/api/auth/refresh/').flush({ access: 'new' });
    const retry = ctrl.expectOne('/api/crm/leads/'); expect(retry.request.headers.get('Authorization')).toBe('Bearer new'); retry.flush({ ok: 1 });
    expect(body.ok).toBe(1);
  });
});
