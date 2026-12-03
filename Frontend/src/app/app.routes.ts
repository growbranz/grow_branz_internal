import { Routes } from '@angular/router';
import { authGuard, moduleGuard } from './core/guards';
import { MODULES } from './core/resources';
import { LoginComponent } from './features/login.component';
import { ShellComponent } from './layout/shell.component';
import { DashboardComponent } from './features/dashboard.component';
import { ResourcePageComponent } from './features/resource-page.component';
import { NotificationsComponent } from './features/notifications.component';
import { ProfileComponent } from './features/profile.component';
import { PermissionsComponent } from './features/permissions.component';
import { ForgotPasswordComponent, ResetPasswordComponent } from './features/password-reset.component';

const children: Routes = [{ path: 'dashboard', component: DashboardComponent }];
for (const [key, m] of Object.entries(MODULES)) {
  children.push({ path: `${key}/dashboard`, component: DashboardComponent, data: { module: key }, canActivate: [moduleGuard] });
  for (const r of m.resources)
    children.push({ path: `${key}/${r.path}`, component: ResourcePageComponent, data: { module: key, cfg: r }, canActivate: [moduleGuard] });
}
children.push({ path: 'notifications', component: NotificationsComponent }, { path: 'profile', component: ProfileComponent },
  { path: 'settings/permissions/:id', component: PermissionsComponent, data: { module: 'settings' }, canActivate: [moduleGuard] });
children.push({ path: '', pathMatch: 'full', redirectTo: 'dashboard' });

export const routes: Routes = [
  { path: 'login', component: LoginComponent },
  { path: 'forgot-password', component: ForgotPasswordComponent },
  { path: 'reset-password', component: ResetPasswordComponent },
  { path: '', component: ShellComponent, canActivate: [authGuard], children },
  { path: '**', redirectTo: '' },
];
