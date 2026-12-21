import { Injectable } from '@angular/core';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Observable } from 'rxjs';

export interface DataCard {
  type: 'balance' | 'monthly_spend' | 'categories';
  label: string;
  value: string;
  subtitle: string;
  breakdown?: { name: string; amount: string; percent: number }[];
}

export interface ActionCta {
  label: string;
  route: string;
}

export interface SourceItem {
  score: number;
  text: string;
  source: string;
  title: string;
  category: string;
}

export interface AskResponse {
  session_id: string;
  query: string;
  intent: string;
  pii_masked: boolean;
  tenant_id: string;
  memory_backend: string;
  answer: string;
  data_card: DataCard | null;
  action_cta: ActionCta | null;
  ollama_ready: boolean;
  sources: SourceItem[];
}

@Injectable({ providedIn: 'root' })
export class ChatbotService {
  private readonly apiUrl = 'http://127.0.0.1:8000';

  constructor(private readonly http: HttpClient) {}

  ask(query: string, sessionId: string | null, userJwt?: string): Observable<AskResponse> {
    let headers = new HttpHeaders({ 'Content-Type': 'application/json' });
    if (userJwt) {
      headers = headers.set('Authorization', `Bearer ${userJwt}`);
    }
    return this.http.post<AskResponse>(
      `${this.apiUrl}/rag/ask`,
      {
        query,
        tenant_id: 'BRIDGE',
        session_id: sessionId,
        top_k: 4,
      },
      { headers }
    );
  }

  resetSession(sessionId: string): Observable<{ status: string }> {
    return this.http.delete<{ status: string }>(`${this.apiUrl}/rag/session/${sessionId}`);
  }
}
