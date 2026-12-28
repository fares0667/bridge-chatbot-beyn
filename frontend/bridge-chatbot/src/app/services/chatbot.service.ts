import { Injectable } from '@angular/core';
import { HttpClient, HttpHeaders, HttpParams } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../environments/environment';
import { ActionCta, AskResponse, DataCard, HealthResponse, SourceItem } from '../models/chat.models';

export interface StreamMetaEvent {
  session_id: string;
  query: string;
  intent: string;
  intent_source?: string;
  pii_masked: boolean;
  pii_types?: string[];
  tenant_id: string;
  memory_backend: string;
  analytics_mode?: string;
  data_card: DataCard | null;
  action_cta: ActionCta | null;
  sources: SourceItem[];
}

export interface StreamCallbacks {
  onMeta: (meta: StreamMetaEvent) => void;
  onToken: (token: string) => void;
  onDone: (ollamaReady: boolean) => void;
  onError: (err: unknown) => void;
}

@Injectable({ providedIn: 'root' })
export class ChatbotService {
  private readonly apiUrl = environment.apiUrl;

  constructor(private readonly http: HttpClient) {}

  health(): Observable<HealthResponse> {
    return this.http.get<HealthResponse>(`${this.apiUrl}/health`);
  }

  ask(
    query: string,
    sessionId: string | null,
    tenantId: string = environment.defaultTenant,
    userJwt?: string
  ): Observable<AskResponse> {
    let headers = new HttpHeaders({ 'Content-Type': 'application/json' });
    if (userJwt) {
      headers = headers.set('Authorization', `Bearer ${userJwt}`);
    }
    return this.http.post<AskResponse>(
      `${this.apiUrl}/rag/ask`,
      {
        query,
        tenant_id: tenantId,
        session_id: sessionId,
        top_k: 4,
      },
      { headers }
    );
  }

  async askStream(
    query: string,
    sessionId: string | null,
    tenantId: string,
    callbacks: StreamCallbacks,
    signal?: AbortSignal,
    userJwt?: string
  ): Promise<void> {
    const headers: Record<string, string> = {
      'Content-Type': 'application/json',
      Accept: 'text/event-stream',
    };
    if (userJwt) {
      headers['Authorization'] = `Bearer ${userJwt}`;
    }

    try {
      const response = await fetch(`${this.apiUrl}/rag/ask/stream`, {
        method: 'POST',
        headers,
        body: JSON.stringify({
          query,
          tenant_id: tenantId,
          session_id: sessionId,
          top_k: 4,
        }),
        signal,
      });

      if (!response.ok || !response.body) {
        throw new Error(`HTTP ${response.status}`);
      }

      const reader = response.body.getReader();
      const decoder = new TextDecoder('utf-8');
      let buffer = '';

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        buffer += decoder.decode(value, { stream: true });

        const frames = buffer.split('\n\n');
        buffer = frames.pop() ?? '';

        for (const frame of frames) {
          let eventName = 'message';
          let dataRaw = '';
          for (const line of frame.split('\n')) {
            if (line.startsWith('event:')) {
              eventName = line.slice(6).trim();
            } else if (line.startsWith('data:')) {
              dataRaw += line.slice(5).trim();
            }
          }
          if (!dataRaw) continue;
          const payload = JSON.parse(dataRaw);
          if (eventName === 'meta') {
            callbacks.onMeta(payload as StreamMetaEvent);
          } else if (eventName === 'token') {
            callbacks.onToken(payload.token ?? '');
          } else if (eventName === 'done') {
            callbacks.onDone(Boolean(payload.ollama_ready));
          }
        }
      }
    } catch (err) {
      callbacks.onError(err);
    }
  }

  resetSession(
    sessionId: string,
    tenantId: string = environment.defaultTenant
  ): Observable<{ status: string }> {
    const params = new HttpParams().set('tenant_id', tenantId);
    return this.http.delete<{ status: string }>(
      `${this.apiUrl}/rag/session/${encodeURIComponent(sessionId)}`,
      { params }
    );
  }
}
