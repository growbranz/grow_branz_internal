import { TestBed } from '@angular/core/testing';
import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { CalendarComponent, iso } from './calendar.component';
import { BarChartComponent } from './bar-chart.component';

describe('CalendarComponent', () => {
  beforeEach(() => TestBed.configureTestingModule({ imports: [CalendarComponent], providers: [provideHttpClient(), provideHttpClientTesting()] }));
  it('requests the visible range and places items on their day', () => {
    const f = TestBed.createComponent(CalendarComponent); f.componentRef.setInput('ep', 'marketing/content'); f.componentRef.setInput('dateKey', 'planned_date'); f.componentRef.setInput('titleKey', 'title');
    f.detectChanges(); const req = TestBed.inject(HttpTestingController).expectOne(r => r.url === '/api/marketing/content/');
    expect(req.request.params.get('planned_date__gte')).toBeTruthy(); expect(req.request.params.get('page_size')).toBe('500');
    expect(f.componentInstance.days().length).toBe(42);
    const day = iso(new Date()); req.flush({ results: [{ id: 1, planned_date: day, title: 'Launch post' }] }); f.detectChanges();
    expect(f.nativeElement.textContent).toContain('Launch post');
  });
  it('switches to a 7-day week view', () => {
    const f = TestBed.createComponent(CalendarComponent); f.componentRef.setInput('ep', 'personal/weekly-tasks'); f.detectChanges();
    TestBed.inject(HttpTestingController).expectOne(r => r.url === '/api/personal/weekly-tasks/').flush({ results: [] });
    f.componentInstance.mode.set('week'); expect(f.componentInstance.days().length).toBe(7);
  });
});
describe('BarChartComponent', () => {
  it('renders one bar per data point', () => {
    const f = TestBed.createComponent(BarChartComponent); f.componentRef.setInput('title', 'T'); f.componentRef.setInput('data', [{ label: 'a', value: 1 }, { label: 'b', value: 3 }]);
    f.detectChanges(); expect(f.nativeElement.querySelectorAll('rect').length).toBe(2);
  });
  it('shows an empty message without data', () => {
    const f = TestBed.createComponent(BarChartComponent); f.detectChanges(); expect(f.nativeElement.textContent).toContain('No data');
  });
});
