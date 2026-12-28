export type NavSection = 'assistant' | 'accounts' | 'transfers' | 'history';

export interface BreakdownItem {
  name: string;
  amount: string;
  percent: number;
}

export interface DataCard {
  type: 'balance' | 'monthly_spend' | 'categories';
  label: string;
  value: string;
  subtitle: string;
  breakdown?: BreakdownItem[];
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
  retrieval?: string;
}

export interface AskResponse {
  session_id: string;
  query: string;
  intent: string;
  intent_source?: string;
  pii_masked: boolean;
  pii_types?: string[];
  tenant_id: string;
  memory_backend: string;
  analytics_mode?: string;
  answer: string;
  data_card: DataCard | null;
  action_cta: ActionCta | null;
  llm_provider?: string;
  llm_model?: string;
  llm_ready?: boolean;
  ollama_ready: boolean;
  sources: SourceItem[];
}

export interface HealthResponse {
  status: string;
  memory_backend: string;
  analytics_mode: string;
  llm_provider?: string;
  llm_model?: string;
  embedding_provider?: string;
  embedding_model: string;
  hybrid_search: boolean;
  allowed_tenants: string[];
  tenant_profiles_loaded?: string[];
}

export interface ChatMessage {
  role: 'user' | 'assistant';
  text: string;
  time: string;
  intent?: string;
  intentSource?: string;
  piiMasked?: boolean;
  piiTypes?: string[];
  ollamaReady?: boolean;
  dataCard?: DataCard | null;
  actionCta?: ActionCta | null;
  sources?: SourceItem[];
}

export interface Conversation {
  id: string;
  title: string;
  sessionId: string | null;
  tenantId: string;
  updatedAt: string;
  messages: ChatMessage[];
}

export interface ToastNotice {
  message: string;
  kind: 'info' | 'success' | 'warning';
}
