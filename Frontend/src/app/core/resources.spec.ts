import { MODULES } from './resources';

describe('resource configuration', () => {
  it('defines the four modules', () => { expect(Object.keys(MODULES).sort()).toEqual(['crm', 'marketing', 'personal', 'settings']); });
  it('has unique paths and endpoints per module', () => {
    for (const m of Object.values(MODULES)) {
      const paths = m.resources.map(r => r.path); expect(new Set(paths).size).toBe(paths.length);
      for (const r of m.resources) expect(r.ep).toBeTruthy();
    }
  });
  it('every foreign key field declares its source endpoint and items only on documents', () => {
    for (const m of Object.values(MODULES)) for (const r of m.resources) for (const f of r.fields) {
      if (f.type === 'fk') expect(f.fk?.ep).toBeTruthy();
      if (f.type === 'items') expect(['quotations', 'invoices']).toContain(r.path);
    }
  });
  it('marketing and settings now have real pages', () => {
    expect(MODULES['marketing'].resources.map(r => r.path)).toEqual(['clients', 'content', 'campaigns']);
    expect(MODULES['settings'].resources.map(r => r.path)).toEqual(['users', 'audit-logs']);
  });
});
