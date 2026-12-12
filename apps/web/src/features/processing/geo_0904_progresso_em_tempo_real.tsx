"use client";

import { useCallback, useEffect, useEffectEvent, useRef, useState } from "react";

// GEO-0904 (lote 4b, parte web): painel de progresso de um job. Recebe eventos SSE (evento "progress")
// por caminho relativo (/api/v1/..., via rewrite do Next) e cai em polling de 2 s após 3 falhas seguidas.
// A composição pode limitar a apresentação aos rótulos locais.

export const POLL_INTERVAL_MS = 2000;
export const MAX_CONSECUTIVE_ERRORS = 3;
export const FALLBACK_NOTICE = "conexão em tempo real indisponível; atualizando a cada 2 s";

export const jobUrl = (projectId: string, jobId: string): string =>
  `/api/v1/projects/${encodeURIComponent(projectId)}/jobs/${encodeURIComponent(jobId)}`;

const LIFECYCLES = ["pending", "preparing", "running", "compositing", "publishing", "completed", "failed", "cancelled"] as const;
export type Lifecycle = (typeof LIFECYCLES)[number];
export const STEPS: readonly Lifecycle[] = ["pending", "preparing", "running", "compositing", "publishing", "completed"];
export const LIFECYCLE_LABEL: Readonly<Record<Lifecycle, string>> = {
  pending: "Na fila",
  preparing: "Preparando",
  running: "Executando",
  compositing: "Compondo",
  publishing: "Publicando",
  completed: "Concluído",
  failed: "Falhou",
  cancelled: "Cancelado",
};
const PHASE_LABEL: Readonly<Record<string, string>> = {
  PREPARING: "Preparando",
  EXECUTING: "Executando",
  COMPOSITING: "Compondo",
  PUBLISHING: "Publicando",
  CANCELLING: "Cancelando",
};
const ERROR_TEXT: Readonly<Record<number, string>> = {
  404: "Job não encontrado",
  409: "Ação não permitida no estado atual",
  429: "Muitas conexões abertas; tente em instantes",
  503: "Serviço de jobs indisponível",
  401: "Sem autenticação (use o modo local)",
};
export const errorText = (status: number): string => ERROR_TEXT[status] ?? ERROR_TEXT[503] ?? "";

export const isTerminal = (lifecycle: Lifecycle | undefined): boolean =>
  lifecycle === "completed" || lifecycle === "failed" || lifecycle === "cancelled";

export interface JobView {
  readonly lifecycle: Lifecycle;
  readonly phase?: string | undefined;
  readonly message?: string | undefined;
  readonly attempts?: number | undefined;
  readonly roles?: readonly string[] | undefined;
  readonly error_code?: string | undefined;
  /** Pares role/artifact_id válidos, só para composições que encadeiam jobs (ex.: Quick Edit); nunca exibidos. */
  readonly artifacts?: readonly JobArtifact[] | undefined;
}

export interface JobArtifact {
  readonly role: string;
  readonly artifact_id: string;
}

const asLifecycle = (value: unknown): Lifecycle | undefined => LIFECYCLES.find((item) => item === value);

const phaseLabel = (value: unknown): string | undefined => (typeof value === "string" && Object.hasOwn(PHASE_LABEL, value) ? PHASE_LABEL[value] : undefined);
const intOrUndefined = (value: unknown): number | undefined => (typeof value === "number" && Number.isInteger(value) ? value : undefined);
const roleOf = (item: unknown): unknown => (typeof item === "object" && item !== null ? (item as Record<string, unknown>)["role"] : undefined);

function rolesOf(artifacts: unknown): readonly string[] | undefined {
  if (!Array.isArray(artifacts)) return undefined;
  return (artifacts as unknown[]).map(roleOf).filter((role): role is string => typeof role === "string");
}

function artifactsOf(artifacts: unknown): readonly JobArtifact[] | undefined {
  if (!Array.isArray(artifacts)) return undefined;
  const pairs: JobArtifact[] = [];
  for (const item of artifacts as unknown[]) {
    const record = typeof item === "object" && item !== null ? (item as Record<string, unknown>) : {};
    const { role, artifact_id: id } = record;
    if (typeof role === "string" && typeof id === "string" && id !== "") pairs.push({ role, artifact_id: id });
  }
  return pairs;
}

/** Lê só campos conhecidos e validados; artifact_id fica em `artifacts` e não é renderizado pelo painel. */
export function parseJob(raw: unknown, withMessage: boolean): JobView | undefined {
  if (typeof raw !== "object" || raw === null) return undefined;
  const body = raw as Record<string, unknown>;
  const lifecycle = asLifecycle(body["lifecycle"]);
  if (lifecycle === undefined) return undefined;
  const text = body["message"];
  const message = withMessage && typeof text === "string" && text !== "" ? text : undefined;
  const code = body["error_code"];
  return {
    lifecycle, phase: phaseLabel(body["progress_phase"]), message, attempts: intOrUndefined(body["attempts"]),
    roles: rolesOf(body["artifacts"]), artifacts: artifactsOf(body["artifacts"]), error_code: typeof code === "string" ? code : undefined,
  };
}

const CSS = `
.geo-job{--jb-fg:var(--geo-fg,#14202B);--jb-surface:var(--geo-surface,#FFFFFF);--jb-border:var(--geo-border,#D5DCE4);--jb-muted:var(--geo-muted,#566372);
--jb-accent:var(--geo-accent-text,#2358BD);--jb-error:var(--geo-error,#A11D1D);--jb-focus:var(--geo-focus,#4C8DFF);
--jb-touch:var(--geo-touch,2.75rem);--jb-gap:var(--geo-gap,1rem);--jb-radius:var(--geo-radius,0.5rem);
display:flex;flex-direction:column;gap:var(--jb-gap);min-width:0;color:var(--jb-fg);background:var(--jb-surface);border:1px solid var(--jb-border);border-radius:var(--jb-radius);padding:var(--jb-gap)}
.geo-job h2{margin:0;font-size:1.1rem}
.geo-job__steps{display:flex;flex-wrap:wrap;gap:calc(var(--jb-gap) / 2);margin:0;padding:0;list-style:none;min-width:0}
.geo-job__step{display:flex;flex-direction:column;min-width:0;padding:calc(var(--jb-gap) / 2);border:2px dashed var(--jb-border);border-radius:var(--jb-radius);color:var(--jb-muted);overflow-wrap:anywhere}
.geo-job__step[data-state="done"]{border-style:solid;border-color:var(--jb-muted);color:var(--jb-fg)}
.geo-job__step[data-state="current"]{border-style:solid;border-color:var(--jb-accent);border-width:4px;color:var(--jb-fg);font-weight:700}
.geo-job__step[data-state="failed"]{border-style:double;border-color:var(--jb-error);border-width:4px;color:var(--jb-error);font-weight:700}
.geo-job__step[data-state="cancelled"]{border-style:dotted;border-color:var(--jb-muted);border-width:4px;color:var(--jb-fg);font-weight:700}
.geo-job__step small{font-weight:400}
.geo-job__row{display:flex;flex-wrap:wrap;align-items:center;gap:calc(var(--jb-gap) / 2);min-width:0}
.geo-job button{min-height:var(--jb-touch);min-width:var(--jb-touch);font:inherit;color:var(--jb-fg);background:var(--jb-surface);border:2px solid var(--jb-muted);border-radius:var(--jb-radius);padding:0 var(--jb-gap);cursor:pointer;overflow-wrap:anywhere}
.geo-job button:disabled{cursor:not-allowed;opacity:0.7;border-style:dashed}
.geo-job button:focus-visible{outline:3px solid var(--jb-focus);outline-offset:2px}
.geo-job p,.geo-job dl,.geo-job dd{margin:0;overflow-wrap:anywhere;min-width:0}
.geo-job__message{font-weight:700}
.geo-job__note{color:var(--jb-muted)}
.geo-job__error{color:var(--jb-error);border-left:4px solid var(--jb-error);padding-left:calc(var(--jb-gap) / 2)}
`;

const parseJson = (text: unknown): unknown => {
  try {
    return typeof text === "string" ? (JSON.parse(text) as unknown) : undefined;
  } catch {
    return undefined;
  }
};

async function request(url: string, method: "GET" | "POST"): Promise<{ status: number; body: unknown }> {
  try {
    const res = method === "GET" ? await fetch(url) : await fetch(url, { method });
    return { status: res.status, body: await res.json().catch(() => undefined) };
  } catch {
    return { status: 0, body: undefined };
  }
}
const isOk = (status: number): boolean => status >= 200 && status < 300;

interface Sink {
  readonly onView: (view: JobView) => void;
  readonly onError: (text: string) => void;
  readonly onFallback: () => void;
}

/** Conexão SSE com fallback de polling; devolve a função que encerra tudo. */
function connect(base: string, sink: Sink): () => void {
  let source: EventSource | undefined;
  let timer: ReturnType<typeof setTimeout> | undefined;
  let stopped = false;
  let failures = 0;
  const closed = () => stopped;
  const stop = () => {
    stopped = true;
    source?.close();
    source = undefined;
    clearTimeout(timer);
  };
  const apply = (next: JobView) => {
    sink.onView(next);
    if (isTerminal(next.lifecycle)) stop();
  };
  const poll = async () => {
    const reply = await request(base, "GET");
    if (stopped) return;
    const next = isOk(reply.status) ? parseJob(reply.body, false) : undefined;
    if (next !== undefined) apply(next);
    else sink.onError(errorText(reply.status));
    if (next === undefined && (reply.status === 404 || reply.status === 401)) stop();
    if (!closed()) timer = setTimeout(() => { void poll(); }, POLL_INTERVAL_MS);
  };
  const live = new EventSource(`${base}/events`);
  source = live;
  live.onopen = () => { failures = 0; };
  live.addEventListener("progress", (event) => {
    if (stopped) return;
    failures = 0;
    const next = parseJob(parseJson(event.data), true);
    if (next !== undefined) apply(next);
  });
  live.onerror = () => {
    failures += 1;
    if (stopped || (failures < MAX_CONSECUTIVE_ERRORS && live.readyState !== 2)) return;
    live.close();
    source = undefined;
    sink.onFallback();
    void poll();
  };
  return stop;
}

function useJobProgress(projectId: string, jobId: string, onLifecycleChange: JobProgressPanelProps["onLifecycleChange"]) {
  const [view, setView] = useState<JobView | undefined>(undefined);
  const [fallback, setFallback] = useState(false);
  const [error, setError] = useState("");
  const [generation, setGeneration] = useState(0);
  const [busy, setBusy] = useState(false);
  const alive = useRef(true);
  const notify = useEffectEvent((next: JobView) => { onLifecycleChange?.(next); });

  useEffect(() => {
    alive.current = true;
    setFallback(false);
    const stop = connect(jobUrl(projectId, jobId), {
      onView: (next) => { setView(next); setError(""); notify(next); },
      onError: setError,
      onFallback: () => { setFallback(true); },
    });
    return () => {
      alive.current = false;
      stop();
    };
  }, [projectId, jobId, generation]);

  const act = useCallback(async (action: "cancel" | "retry") => {
    setBusy(true);
    const reply = await request(`${jobUrl(projectId, jobId)}/${action}`, "POST");
    if (!alive.current) return;
    setBusy(false);
    setError(isOk(reply.status) ? "" : errorText(reply.status));
    if (isOk(reply.status) && action === "retry") {
      setView(undefined);
      setGeneration((value) => value + 1);
    }
  }, [projectId, jobId]);

  return { view, fallback, error, busy, act };
}

function stepState(step: Lifecycle, current: Lifecycle): "done" | "current" | "todo" | "failed" | "cancelled" {
  const index = STEPS.indexOf(step);
  const at = STEPS.indexOf(current);
  if (current === "failed" || current === "cancelled") return step === "completed" ? current : "todo";
  if (index < at) return "done";
  return index === at ? "current" : "todo";
}
const STATE_TEXT = { done: "concluída", current: "atual", todo: "pendente", failed: "falhou", cancelled: "cancelada" } as const;
const MARK = { done: "✓", current: "●", todo: "○", failed: "✕", cancelled: "⊘" } as const;

function Steps({ lifecycle }: { readonly lifecycle: Lifecycle }) {
  return (
    <ol className="geo-job__steps" aria-label="Etapas do processamento">
      {STEPS.map((step) => {
        const state = stepState(step, lifecycle);
        const label = state === "failed" || state === "cancelled" ? LIFECYCLE_LABEL[state] : LIFECYCLE_LABEL[step];
        return (
          <li key={step} className="geo-job__step" data-state={state} data-testid={`step-${step}`}
            aria-current={state === "current" || state === "failed" || state === "cancelled" ? "step" : undefined}>
            <span><span aria-hidden="true">{MARK[state]} </span>{label}</span>
            <small>{STATE_TEXT[state]}</small>
          </li>
        );
      })}
    </ol>
  );
}

export interface JobProgressPanelProps {
  readonly projectId: string;
  readonly jobId: string;
  readonly onLifecycleChange?: (view: JobView) => void;
  readonly showServerDetails?: boolean;
}

type Act = (action: "cancel" | "retry") => Promise<void>;

function Details({ view }: { readonly view: JobView }) {
  const { phase, attempts, roles } = view;
  return (
    <>
      {view.message !== undefined && <p className="geo-job__message" data-testid="job-message">{view.message}</p>}
      <dl className="geo-job__note">
        {phase !== undefined && <dd data-testid="job-phase">Fase: {phase}</dd>}
        {attempts !== undefined && <dd data-testid="job-attempts">Tentativas: {String(attempts)}</dd>}
        {roles !== undefined && roles.length > 0 && <dd data-testid="job-roles">Resultados: {roles.join(", ")}</dd>}
      </dl>
    </>
  );
}

function Actions({ lifecycle, busy, act }: { readonly lifecycle: Lifecycle | undefined; readonly busy: boolean; readonly act: Act }) {
  return (
    <div className="geo-job__row">
      {!isTerminal(lifecycle) && <button type="button" disabled={busy} onClick={() => { void act("cancel"); }}>Cancelar</button>}
      {lifecycle === "failed" && <button type="button" disabled={busy} onClick={() => { void act("retry"); }}>Tentar de novo</button>}
    </div>
  );
}

export function JobProgressPanel({ projectId, jobId, onLifecycleChange, showServerDetails = true }: JobProgressPanelProps) {
  const { view, fallback, error, busy, act } = useJobProgress(projectId, jobId, onLifecycleChange);
  const lifecycle = view?.lifecycle;
  return (
    <section className="geo-job" aria-labelledby="geo-job-title" data-testid="job-progress-panel">
      <style>{CSS}</style>
      <h2 id="geo-job-title">Progresso do processamento</h2>
      {lifecycle === undefined ? <p className="geo-job__note">Aguardando eventos do job…</p> : <Steps lifecycle={lifecycle} />}
      <p className="geo-job__note" role="status" aria-live="polite" data-testid="job-step-status">
        {lifecycle === undefined ? "" : `Etapa: ${LIFECYCLE_LABEL[lifecycle]}`}
      </p>
      {showServerDetails && view !== undefined && <Details view={view} />}
      {fallback && <p className="geo-job__note" data-testid="job-fallback">{FALLBACK_NOTICE}</p>}
      {error !== "" && <p className="geo-job__error" role="alert" data-testid="job-error">{error}</p>}
      <Actions lifecycle={lifecycle} busy={busy} act={act} />
    </section>
  );
}
