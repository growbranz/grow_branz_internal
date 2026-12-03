import { HttpInterceptorFn, HttpRequest } from '@angular/common/http';
import { inject } from '@angular/core';
import { catchError, switchMap, throwError } from 'rxjs';
import { AuthService } from './auth.service';

export const authInterceptor: HttpInterceptorFn = (req, next) => {
  const auth = inject(AuthService);
  const isAuthUrl = req.url.includes('/api/auth/login') || req.url.includes('/api/auth/refresh');
  const withToken = (r: HttpRequest<any>) =>
    auth.access ? r.clone({ setHeaders: { Authorization: `Bearer ${auth.access}` } }) : r;
  return next(isAuthUrl ? req : withToken(req)).pipe(
    catchError(err => {
      if (err.status === 401 && !isAuthUrl && auth.refresh) {
        return auth.refreshToken().pipe(
          switchMap(() => next(withToken(req))),
          catchError(e => { auth.logout(); return throwError(() => e); }));
      }
      return throwError(() => err);
    }));
};
