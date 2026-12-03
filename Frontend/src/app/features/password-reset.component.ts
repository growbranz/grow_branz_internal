import { Component, inject, signal } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { ActivatedRoute, RouterLink } from '@angular/router';
import { ApiService } from '../core/api.service';

@Component({
  selector: 'app-forgot-password', imports: [ReactiveFormsModule, RouterLink],
  template: `<div class="min-h-screen flex items-center justify-center bg-slate-100">
    <form [formGroup]="f" (ngSubmit)="go()" class="card w-96 space-y-4">
      <h1 class="text-xl font-bold">Forgot password</h1>
      <input class="inp" type="email" formControlName="email" placeholder="Your account email" />
      @if (msg()) { <p class="text-sm">{{ msg() }}</p> }
      <button class="btn w-full" [disabled]="f.invalid">Send reset link</button><a routerLink="/login" class="text-sm text-indigo-600">Back to login</a>
    </form></div>`,
})
export class ForgotPasswordComponent {
  private api = inject(ApiService); msg = signal('');
  f = inject(FormBuilder).nonNullable.group({ email: ['', [Validators.required, Validators.email]] });
  go() { this.api.post('auth/forgot-password/', this.f.getRawValue()).subscribe({ next: r => this.msg.set(r.detail), error: () => this.msg.set('Request failed.') }); }
}
@Component({
  selector: 'app-reset-password', imports: [ReactiveFormsModule, RouterLink],
  template: `<div class="min-h-screen flex items-center justify-center bg-slate-100">
    <form [formGroup]="f" (ngSubmit)="go()" class="card w-96 space-y-4">
      <h1 class="text-xl font-bold">Set a new password</h1>
      <input class="inp" type="password" formControlName="new_password" placeholder="New password" />
      @if (msg()) { <p class="text-sm" [class.text-red-600]="bad()">{{ msg() }}</p> }
      <button class="btn w-full" [disabled]="f.invalid">Update password</button><a routerLink="/login" class="text-sm text-indigo-600">Back to login</a>
    </form></div>`,
})
export class ResetPasswordComponent {
  private api = inject(ApiService); private route = inject(ActivatedRoute); msg = signal(''); bad = signal(false);
  f = inject(FormBuilder).nonNullable.group({ new_password: ['', [Validators.required, Validators.minLength(8)]] });
  go() {
    const q = this.route.snapshot.queryParams;
    this.api.post('auth/reset-password/', { uid: q['uid'], token: q['token'], new_password: this.f.getRawValue().new_password }).subscribe({
      next: r => { this.bad.set(false); this.msg.set(r.detail); }, error: e => { this.bad.set(true); this.msg.set(JSON.stringify(e.error)); } });
  }
}
