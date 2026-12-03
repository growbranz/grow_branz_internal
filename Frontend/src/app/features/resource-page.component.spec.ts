import { TestBed } from '@angular/core/testing';
import { ActivatedRoute, provideRouter } from '@angular/router';
import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { ResourcePageComponent } from './resource-page.component';
import { MODULES } from '../core/resources';

describe('ResourcePageComponent', () => {
  const cfg = MODULES['crm'].resources.find(r => r.path === 'customers')!;
  beforeEach(() => TestBed.configureTestingModule({ imports: [ResourcePageComponent], providers: [provideRouter([]), provideHttpClient(), provideHttpClientTesting(),
    { provide: ActivatedRoute, useValue: { snapshot: { data: { cfg } } } }] }));
  it('loads rows from the API and renders them', async () => {
    const f = TestBed.createComponent(ResourcePageComponent); const ctrl = TestBed.inject(HttpTestingController);
    ctrl.expectOne(r => r.url === '/api/crm/customers/').flush({ count: 1, results: [{ id: 1, name: 'Acme Ltd', company: '', email: 'a@x.com', phone: '', status: 'active' }] });
    f.detectChanges(); expect(f.nativeElement.textContent).toContain('Acme Ltd'); expect(f.nativeElement.textContent).toContain('1 records');
  });
  it('shows an empty state', () => {
    const f = TestBed.createComponent(ResourcePageComponent); TestBed.inject(HttpTestingController).expectOne(r => r.url === '/api/crm/customers/').flush({ count: 0, results: [] });
    f.detectChanges(); expect(f.nativeElement.textContent).toContain('No records found');
  });
  it('posts a new record to the API on save', () => {
    const f = TestBed.createComponent(ResourcePageComponent), c = f.componentInstance, ctrl = TestBed.inject(HttpTestingController);
    ctrl.expectOne(r => r.url === '/api/crm/customers/').flush({ count: 0, results: [] });
    c.openForm(null); c.form.patchValue({ name: 'New', email: 'n@x.com' }); c.save();
    const post = ctrl.expectOne(r => r.method === 'POST'); expect(post.request.url).toBe('/api/crm/customers/'); expect(post.request.body.email).toBe('n@x.com'); post.flush({ id: 2 });
  });
});
