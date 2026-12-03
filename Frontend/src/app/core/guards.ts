import { inject } from '@angular/core';
import { CanActivateFn, Router } from '@angular/router';
import { catchError, map, of } from 'rxjs';
import { AuthService } from './auth.service';

export const authGuard: CanActivateFn = () => {
  const auth = inject(AuthService), router = inject(Router);
  if (!auth.access) return router.createUrlTree(['/login']);
  if (auth.user()) return true;
  return auth.loadMe().pipe(map(() => true), catchError(() => of(router.createUrlTree(['/login']))));
};
export const moduleGuard: CanActivateFn = route => {
  const auth = inject(AuthService), router = inject(Router);
  const m = route.data['module'];
  return !m || auth.canAccess(m) ? true : router.createUrlTree(['/dashboard']);
};
