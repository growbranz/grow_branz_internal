import { Injectable, inject } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { tap } from 'rxjs';

@Injectable({ providedIn: 'root' })
export class ApiService {
  private http = inject(HttpClient);
  list(ep: string, params: Record<string, any> = {}) {
    let p = new HttpParams();
    Object.entries(params).forEach(([k, v]) => { if (v !== '' && v != null) p = p.set(k, v); });
    return this.http.get<any>(`/api/${ep}/`, { params: p });
  }
  get(ep: string, id: number) { return this.http.get<any>(`/api/${ep}/${id}/`); }
  create(ep: string, body: any) { return this.http.post<any>(`/api/${ep}/`, body); }
  update(ep: string, id: number, body: any) { return this.http.patch<any>(`/api/${ep}/${id}/`, body); }
  remove(ep: string, id: number) { return this.http.delete(`/api/${ep}/${id}/`); }
  raw(url: string) { return this.http.get<any>(`/api/${url}`); }
  post(url: string, body: any = {}) { return this.http.post<any>(`/api/${url}`, body); }
  patch(url: string, body: any) { return this.http.patch<any>(`/api/${url}`, body); }
  put(url: string, body: any) { return this.http.put<any>(`/api/${url}`, body); }
  /** Authenticated file download (PDF/XLSX) via the interceptor. */
  download(url: string, filename: string) {
    return this.http.get(`/api/${url}`, { responseType: 'blob' }).pipe(tap(b => {
      const a = document.createElement('a'); a.href = URL.createObjectURL(b); a.download = filename; a.click(); URL.revokeObjectURL(a.href);
    }));
  }
}
