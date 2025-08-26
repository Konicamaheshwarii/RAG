import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../environments/environment';

@Injectable({ providedIn: 'root' })
export class ChatService {
  private apiUrl = environment.apiBase;  // Swaps between dev/prod (Docker uses 'backend:8000')

  constructor(private http: HttpClient) {}

  uploadPdf(file: File): Observable<any> {
    const formData = new FormData();
    formData.append('file', file);
    return this.http.post(`${this.apiUrl}/upload`, formData);
  }

  askQuestion(docId: string, question: string): Observable<any> {
    return this.http.post(`${this.apiUrl}/ask`, { doc_id: docId, question });
  }
}
