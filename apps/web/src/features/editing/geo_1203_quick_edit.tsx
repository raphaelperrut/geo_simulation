"use client";

import { useEffect, useId, useRef, useState, type KeyboardEvent, type RefObject } from "react";
import { JobProgressPanel, type JobView } from "../processing/geo_0904_progresso_em_tempo_real";

// GEO-1203@1.9 parte 6b (só web): Quick Edit por instrução em linguagem natural sobre a máscara já preparada.
// Toda decisão (licença, recusa do roteador, estado de sessão) é do servidor; o cliente só valida por UX,
// mostra mensagens próprias por status e nunca exibe prompt interno, ids técnicos ou corpo problem+json.
// As imagens das variações vivem só como blob/objectURL (revogado ao trocar/desmontar), nunca em storage.

export const MAX_INSTRUCTION = 1000;
export const MIN_VARIATIONS = 1;
export const MAX_VARIATIONS = 3;
export const REFUSED_MESSAGE = "Edição por IA indisponível neste ambiente";

const API = "/api/v1";
const MSG = {
  emptyMask: "Desenhe a máscara e gere a prévia antes de editar.",
  emptyInstruction: "Escreva a instrução de edição.",
  longInstruction: `A instrução pode ter até ${String(MAX_INSTRUCTION)} caracteres.`,
  badVariations: `Escolha de ${String(MIN_VARIATIONS)} a ${String(MAX_VARIATIONS)} variações.`,
  generic: "Não foi possível concluir a edição. Tente novamente.",
  network: "Sem conexão com o servidor. Verifique sua internet e tente novamente.",
  cancelled: "Edição cancelada. Nada foi aplicado.",
  termsMissing: "Os termos da licença desta fonte não estão cadastrados.",
  termsChanged: "O texto da licença mudou. Leia o novo texto e aceite novamente.",
  needLicense: "Aceite a licença da fonte para habilitar a edição.",
} as const;

const SUBMIT_ERRORS: ReadonlyMap<number, string> = new Map([
  [401, "Sua sessão expirou. Entre novamente."],
  [403, "A licença desta fonte não permite editar. Aceite a licença como dono da fonte."],
  [404, "A base ou a máscara não foi encontrada. Gere a prévia novamente."],
  [409, "A sessão de edição não é mais válida. Envie a edição novamente."],
  [422, "A instrução ou a seleção é inválida. Revise e tente novamente."],
  [502, "O serviço de edição falhou. Tente novamente."],
]);
const SESSION_ERRORS: ReadonlyMap<number, string> = new Map([
  [401, SUBMIT_ERRORS.get(401) ?? MSG.generic],
  [403, SUBMIT_ERRORS.get(403) ?? MSG.generic],
  [404, "A sessão de edição não foi encontrada. Envie a edição novamente."],
  [409, "A sessão de edição não é mais válida. Envie a edição novamente."],
  [422, "Escolha inválida. Selecione uma das variações exibidas."],
  [502, SUBMIT_ERRORS.get(502) ?? MSG.generic],
]);

const idempotency = (): Record<string, string> => ({ "Idempotency-Key": crypto.randomUUID() });
const JSON_HEADERS = { "Content-Type": "application/json" } as const;

/** SHA-256 hex (64) do texto exatamente como exibido; Web Crypto, sem chave. O hash não é segredo. */
export async function sha256Hex(text: string): Promise<string> {
  const subtle: SubtleCrypto | undefined = (globalThis as { crypto?: Crypto }).crypto?.subtle;
  if (subtle === undefined) throw new Error("Web Crypto indisponível");
  const digest = await subtle.digest("SHA-256", new TextEncoder().encode(text));
  return [...new Uint8Array(digest)].map((byte) => byte.toString(16).padStart(2, "0")).join("");
}

export type Result<T> = { readonly ok: true; readonly value: T } | { readonly ok: false; readonly status: number; readonly refused?: boolean };

const isText = (value: unknown): value is string => typeof value === "string" && value !== "";
const asRecord = (value: unknown): Record<string, unknown> => (typeof value === "object" && value !== null ? (value as Record<string, unknown>) : {});

async function call(url: string, init: RequestInit, success: number): Promise<Result<Record<string, unknown>>> {
  let response: Response;
  try {
    response = await fetch(url, init);
  } catch {
    return { ok: false, status: 0 };
  }
  const body = asRecord(await response.json().catch(() => undefined));
  if (response.status === success) return { ok: true, value: body };
  // Só a presença de reason_codes diferencia a recusa tipada de um 422 comum; o conteúdo nunca é exibido.
  return { ok: false, status: response.status, refused: response.status === 422 && Array.isArray(body["reason_codes"]) };
}

export interface QuickEditSubmission {
  readonly instruction: string;
  readonly sourceId: string;
  readonly baseId: string;
  readonly maskId: string;
  readonly variations: number;
}
export interface Accepted { readonly sessionId: string; readonly jobId: string }

const projectUrl = (projectId: string) => `${API}/projects/${encodeURIComponent(projectId)}`;
const sessionUrl = (sessionId: string) => `${API}/quick-edits/${encodeURIComponent(sessionId)}`;

export async function submitQuickEdit(projectId: string, input: QuickEditSubmission): Promise<Result<Accepted>> {
  const reply = await call(`${projectUrl(projectId)}/quick-edits`, {
    method: "POST", headers: { ...JSON_HEADERS, ...idempotency() },
    body: JSON.stringify({
      instruction: input.instruction, source_id: input.sourceId, base_id: input.baseId, mask_id: input.maskId, variations: input.variations,
    }),
  }, 202);
  if (!reply.ok) return reply;
  const { session_id: sessionId, job_id: jobId } = reply.value;
  return isText(sessionId) && isText(jobId) ? { ok: true, value: { sessionId, jobId } } : { ok: false, status: 0 };
}

export async function chooseVariation(sessionId: string, index: number): Promise<Result<true>> {
  const reply = await call(`${sessionUrl(sessionId)}/choice`, { method: "POST", headers: JSON_HEADERS, body: JSON.stringify({ index }) }, 200);
  return reply.ok ? { ok: true, value: true } : reply;
}

export async function rollbackQuickEdit(sessionId: string): Promise<Result<true>> {
  const reply = await call(`${sessionUrl(sessionId)}/rollback`, { method: "POST" }, 200);
  return reply.ok ? { ok: true, value: true } : reply;
}

/** PNG da variação com credenciais de sessão; sem cache próprio (o servidor responde private, no-store). */
export async function fetchVariationImage(sessionId: string, index: number): Promise<Result<string>> {
  try {
    const response = await fetch(`${sessionUrl(sessionId)}/variations/${String(index)}/image`, { credentials: "same-origin", cache: "no-store" });
    if (response.status !== 200) return { ok: false, status: response.status };
    return { ok: true, value: URL.createObjectURL(await response.blob()) };
  } catch {
    return { ok: false, status: 0 };
  }
}

export interface LicenseTerms { readonly text: string }

export async function fetchLicenseTerms(projectId: string, sourceId: string): Promise<Result<LicenseTerms>> {
  const reply = await call(`${projectUrl(projectId)}/sources/${encodeURIComponent(sourceId)}/license-terms`, {}, 200);
  if (!reply.ok) return reply;
  const text = reply.value["license_text"];
  return isText(text) ? { ok: true, value: { text } } : { ok: false, status: 404 };
}

/** Envia o hash do texto exibido; o servidor decide (201 aceito, 409 texto mudou, 404 sem termos). */
export async function acceptLicense(projectId: string, sourceId: string, shownText: string): Promise<Result<true>> {
  let hash: string;
  try {
    hash = await sha256Hex(shownText);
  } catch {
    return { ok: false, status: 0 };
  }
  const reply = await call(`${projectUrl(projectId)}/sources/${encodeURIComponent(sourceId)}/license-acceptance`, {
    method: "POST", headers: JSON_HEADERS, body: JSON.stringify({ license_text_hash: hash }),
  }, 201);
  return reply.ok ? { ok: true, value: true } : reply;
}

// ---------------------------------------------------------------------------------------------------
// Licença do dono (ADR-062): modal com o texto vindo do servidor + aceite.

type TermsState =
  | { readonly kind: "loading" }
  | { readonly kind: "ready"; readonly text: string }
  | { readonly kind: "error"; readonly message: string };

const FOCUSABLE = "button:not(:disabled),input:not(:disabled),textarea:not(:disabled),[tabindex]:not([tabindex='-1'])";

function trapTab(event: KeyboardEvent<HTMLDivElement>, dialog: HTMLDivElement): void {
  const items = [...dialog.querySelectorAll<HTMLElement>(FOCUSABLE)];
  const first = items[0];
  const last = items[items.length - 1];
  if (first === undefined || last === undefined) {
    event.preventDefault();
    dialog.focus();
    return;
  }
  const current = document.activeElement;
  if (!(current instanceof HTMLElement) || !dialog.contains(current) || current === (event.shiftKey ? first : last)) {
    event.preventDefault();
    (event.shiftKey ? last : first).focus();
  }
}

const termsError = (status: number): string => (status === 404 ? MSG.termsMissing : status === 401 ? "Sua sessão expirou. Entre novamente." : MSG.generic);

interface LicenseDialogProps {
  readonly projectId: string;
  readonly sourceId: string;
  readonly onAccepted: () => void;
  readonly onClose: () => void;
}

function useTerms(projectId: string, sourceId: string, reload: number): TermsState {
  const [terms, setTerms] = useState<TermsState>({ kind: "loading" });
  useEffect(() => {
    let live = true;
    setTerms({ kind: "loading" });
    void fetchLicenseTerms(projectId, sourceId).then((reply) => {
      if (live) setTerms(reply.ok ? { kind: "ready", text: reply.value.text } : { kind: "error", message: termsError(reply.status) });
    });
    return () => { live = false; };
  }, [projectId, sourceId, reload]);
  return terms;
}

const acceptFailure = (status: number): string =>
  status === 404 ? MSG.termsMissing : (SESSION_ERRORS.get(status) ?? (status === 0 ? MSG.network : MSG.generic));

function useAcceptance({ projectId, sourceId, onAccepted }: LicenseDialogProps) {
  const [reload, setReload] = useState(0);
  const [checked, setChecked] = useState(false);
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState("");
  const terms = useTerms(projectId, sourceId, reload);
  useEffect(() => { setChecked(false); }, [terms]);
  const ready = terms.kind === "ready";

  async function accept() {
    if (terms.kind !== "ready" || !checked || busy) return;
    setBusy(true);
    const reply = await acceptLicense(projectId, sourceId, terms.text);
    setBusy(false);
    if (reply.ok) {
      onAccepted();
    } else if (reply.status === 409) {
      setNotice(MSG.termsChanged);
      setReload((value) => value + 1);
    } else {
      setNotice(acceptFailure(reply.status));
    }
  }
  return { terms, ready, checked, setChecked, busy, notice, accept };
}

function TermsBody({ terms }: { readonly terms: TermsState }) {
  if (terms.kind === "loading") return <p role="status" aria-busy="true">Carregando o texto da licença…</p>;
  if (terms.kind === "error") return <p role="alert" data-testid="quick-edit-license-error">{terms.message}</p>;
  return <pre className="geo-qe__terms" tabIndex={0} data-testid="quick-edit-license-text">{terms.text}</pre>;
}

function LicenseDialog(props: LicenseDialogProps) {
  const uid = useId();
  const dialogRef = useRef<HTMLDivElement | null>(null);
  const { terms, ready, checked, setChecked, busy, notice, accept } = useAcceptance(props);
  useEffect(() => { dialogRef.current?.focus(); }, []);

  const onKeyDown = (event: KeyboardEvent<HTMLDivElement>) => {
    if (event.key === "Escape") {
      event.stopPropagation();
      props.onClose();
    } else if (event.key === "Tab" && dialogRef.current !== null) {
      trapTab(event, dialogRef.current);
    }
  };

  return (
    <div className="geo-qe__backdrop" data-testid="quick-edit-license-backdrop">
      <div ref={dialogRef} className="geo-qe__dialog" role="dialog" aria-modal="true" tabIndex={-1} onKeyDown={onKeyDown}
        aria-labelledby={`${uid}-title`} data-testid="quick-edit-license-dialog">
        <h2 id={`${uid}-title`}>Licença da fonte</h2>
        <TermsBody terms={terms} />
        {notice !== "" && <p role="alert" data-testid="quick-edit-license-notice">{notice}</p>}
        <label className="geo-qe__check">
          <input type="checkbox" checked={checked} disabled={!ready} onChange={(event) => { setChecked(event.target.checked); }} />
          Li e aceito a licença como dono da fonte
        </label>
        <div className="geo-qe__row">
          <button type="button" onClick={props.onClose}>Cancelar</button>
          <button type="button" disabled={!ready || !checked || busy} aria-busy={busy}
            onClick={() => { void accept(); }}>Aceitar licença</button>
        </div>
      </div>
    </div>
  );
}

// ---------------------------------------------------------------------------------------------------
// Painel Quick Edit.

type View =
  | { readonly kind: "idle" }
  | { readonly kind: "submitting" }
  | { readonly kind: "running"; readonly sessionId: string; readonly jobId: string; readonly count: number }
  | { readonly kind: "loading"; readonly sessionId: string }
  | { readonly kind: "candidates"; readonly sessionId: string; readonly urls: readonly string[] }
  | { readonly kind: "applied"; readonly sessionId: string; readonly url: string }
  | { readonly kind: "refused" }
  | { readonly kind: "cancelled" }
  | { readonly kind: "error"; readonly message: string; readonly retry: boolean };

export interface QuickEditPanelProps {
  readonly projectId?: string | undefined;
  readonly sourceId?: string | undefined;
  /** Ids opacos do prepare_preview (patch/mask); nunca digitados pelo usuário. */
  readonly baseId?: string | undefined;
  readonly maskId?: string | undefined;
  /** Fonte com licença do dono (Google, ADR-062): o envio só habilita após o aceite. */
  readonly requiresLicense?: boolean | undefined;
}

interface Target {
  readonly projectId: string;
  readonly sourceId: string;
  readonly baseId: string;
  readonly maskId: string;
}

function targetOf({ projectId, sourceId, baseId, maskId }: QuickEditPanelProps): Target | undefined {
  return projectId === undefined || sourceId === undefined || baseId === undefined || maskId === undefined
    ? undefined : { projectId, sourceId, baseId, maskId };
}

export function validate(instruction: string, variations: number, ready: boolean): string {
  if (!ready) return MSG.emptyMask;
  if (instruction.trim() === "") return MSG.emptyInstruction;
  if (instruction.trim().length > MAX_INSTRUCTION) return MSG.longInstruction;
  if (!Number.isInteger(variations) || variations < MIN_VARIATIONS || variations > MAX_VARIATIONS) return MSG.badVariations;
  return "";
}

type Failure = Extract<Result<never>, { readonly ok: false }>;

function failureView(reply: Failure, messages: ReadonlyMap<number, string>): View {
  if (reply.refused === true) return { kind: "refused" };
  const message = reply.status === 0 ? MSG.network : (messages.get(reply.status) ?? MSG.generic);
  return { kind: "error", message, retry: reply.status === 0 || reply.status === 502 };
}

function useObjectUrls() {
  const urls = useRef(new Set<string>());
  const track = (url: string) => { urls.current.add(url); return url; };
  const revoke = (keep?: string) => {
    for (const url of [...urls.current]) {
      if (url === keep) continue;
      URL.revokeObjectURL(url);
      urls.current.delete(url);
    }
  };
  useEffect(() => () => { revoke(); }, []);
  return { track, revoke };
}

interface Flow {
  readonly view: View;
  readonly setView: (view: View) => void;
  readonly token: { current: number };
  readonly urls: ReturnType<typeof useObjectUrls>;
}

const isWorking = (view: View): boolean => view.kind === "submitting" || view.kind === "running" || view.kind === "loading";

/** Job concluído -> busca as imagens; cancelado/falho/recusado -> estado próprio, nunca overlay parcial. */
function useJobResult({ view, setView, token, urls }: Flow) {
  async function showCandidates(sessionId: string, count: number, mine: number) {
    setView({ kind: "loading", sessionId });
    const replies = await Promise.all([...new Array<undefined>(count).keys()].map((index) => fetchVariationImage(sessionId, index)));
    const loaded = replies.flatMap((reply) => (reply.ok ? [urls.track(reply.value)] : []));
    const failed = replies.find((reply): reply is Failure => !reply.ok);
    if (mine !== token.current || failed !== undefined) urls.revoke();
    if (mine !== token.current) return;
    setView(failed === undefined ? { kind: "candidates", sessionId, urls: loaded } : failureView({ ...failed, refused: false }, SESSION_ERRORS));
  }

  return function onJobChange(next: JobView) {
    if (view.kind !== "running") return;
    if (next.lifecycle === "completed") void showCandidates(view.sessionId, view.count, token.current);
    else if (next.lifecycle === "cancelled") setView({ kind: "cancelled" });
    else if (next.lifecycle === "failed") {
      console.warn("O processamento da edição falhou.");
      setView(next.error_code === "EDIT_REFUSED" ? { kind: "refused" } : { kind: "error", message: MSG.generic, retry: true });
    }
  };
}

interface Form { readonly instruction: string; readonly variations: number }

function useSend(flow: Flow, target: Target | undefined, form: Form, allowed: boolean) {
  const [hint, setHint] = useState("");
  const { view, setView, token, urls } = flow;
  async function send() {
    const problem = validate(form.instruction, form.variations, target !== undefined);
    setHint(problem);
    if (problem !== "" || target === undefined || isWorking(view) || !allowed) return;
    const mine = ++token.current;
    urls.revoke();
    setView({ kind: "submitting" });
    const { projectId, ...ids } = target;
    const reply = await submitQuickEdit(projectId, { ...ids, instruction: form.instruction.trim(), variations: form.variations });
    if (mine !== token.current) return;
    if (reply.ok) setView({ kind: "running", ...reply.value, count: form.variations });
    else setView(failureView(reply, SUBMIT_ERRORS));
  }
  return { hint, send };
}

/** Escolha (só a escolhida vira overlay) e rollback; as demais URLs são revogadas. */
function useSessionActions({ view, setView, urls }: Flow) {
  const [busy, setBusy] = useState(false);
  async function run(action: () => Promise<Result<true>>, onDone: () => void) {
    setBusy(true);
    const reply = await action();
    setBusy(false);
    if (reply.ok) {
      onDone();
      return;
    }
    urls.revoke();
    setView(failureView(reply, SESSION_ERRORS));
  }
  const choose = (index: number) => {
    const chosen = view.kind === "candidates" ? view.urls[index] : undefined;
    if (view.kind !== "candidates" || chosen === undefined || busy) return;
    const { sessionId } = view;
    void run(() => chooseVariation(sessionId, index), () => { urls.revoke(chosen); setView({ kind: "applied", sessionId, url: chosen }); });
  };
  const rollback = () => {
    if (view.kind !== "applied" || busy) return;
    void run(() => rollbackQuickEdit(view.sessionId), () => { urls.revoke(); setView({ kind: "idle" }); });
  };
  return { busy, choose, rollback };
}

const CSS = `
.geo-qe{--qe-fg:var(--geo-fg,#14202B);--qe-surface:var(--geo-surface,#FFFFFF);--qe-border:var(--geo-border,#D5DCE4);--qe-muted:var(--geo-muted,#566372);
--qe-error:var(--geo-error,#A11D1D);--qe-focus:var(--geo-focus,#4C8DFF);--qe-touch:var(--geo-touch,2.75rem);--qe-gap:var(--geo-gap,1rem);--qe-radius:var(--geo-radius,0.5rem);
display:grid;gap:var(--qe-gap);min-width:0;padding:var(--qe-gap);overflow-wrap:anywhere;color:var(--qe-fg);background:var(--qe-surface);border:1px solid var(--qe-border);border-radius:var(--qe-radius)}
.geo-qe h2,.geo-qe p,.geo-qe figure{margin:0}
.geo-qe h2{font-size:1.1rem}
.geo-qe label{display:grid;gap:calc(var(--qe-gap) / 4);min-width:0}
.geo-qe textarea,.geo-qe select{box-sizing:border-box;width:100%;min-width:0;min-height:var(--qe-touch);font:inherit;color:inherit;background:var(--qe-surface);border:2px solid var(--qe-muted);border-radius:var(--qe-radius);padding:calc(var(--qe-gap) / 2)}
.geo-qe button{display:inline-flex;align-items:center;justify-content:center;min-width:var(--qe-touch);min-height:var(--qe-touch);max-width:100%;box-sizing:border-box;padding:0 var(--qe-gap);font:inherit;color:inherit;background:var(--qe-surface);border:2px solid var(--qe-muted);border-radius:var(--qe-radius);cursor:pointer}
.geo-qe button:disabled{color:var(--qe-muted);border-style:dashed;cursor:not-allowed}
.geo-qe :is(button,textarea,select,input,pre):focus-visible{outline:3px solid var(--qe-focus);outline-offset:2px}
.geo-qe__row{display:flex;flex-wrap:wrap;align-items:center;gap:calc(var(--qe-gap) / 2);min-width:0}
.geo-qe__grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,9rem),1fr));gap:var(--qe-gap);margin:0;padding:0;list-style:none;min-width:0}
.geo-qe__grid li{display:grid;gap:calc(var(--qe-gap) / 2);min-width:0}
.geo-qe img{display:block;width:100%;max-width:100%;height:auto;aspect-ratio:1/1;object-fit:contain;background:var(--qe-border);border:1px solid var(--qe-border)}
.geo-qe__error{color:var(--qe-error);border-left:4px solid var(--qe-error);padding-left:calc(var(--qe-gap) / 2)}
.geo-qe__muted{color:var(--qe-muted)}
.geo-qe__backdrop{position:fixed;inset:0;z-index:1000;display:flex;align-items:center;justify-content:center;padding:var(--qe-gap);background:var(--geo-scrim,rgba(20,32,43,0.6))}
.geo-qe__dialog{display:grid;gap:var(--qe-gap);box-sizing:border-box;width:min(100%,36rem);max-height:100%;overflow:auto;padding:var(--qe-gap);color:var(--qe-fg);background:var(--qe-surface);border:1px solid var(--qe-border);border-radius:var(--qe-radius)}
.geo-qe__terms{margin:0;max-height:16rem;overflow:auto;white-space:pre-wrap;overflow-wrap:anywhere;padding:calc(var(--qe-gap) / 2);border:1px solid var(--qe-border);border-radius:var(--qe-radius)}
.geo-qe__check{display:flex!important;align-items:center;gap:calc(var(--qe-gap) / 2);min-height:var(--qe-touch)}
.geo-qe__check input{width:1.5rem;height:1.5rem;flex:none}
`;

function Candidates({ urls, onChoose, busy }: { readonly urls: readonly string[]; readonly onChoose: (index: number) => void; readonly busy: boolean }) {
  return (
    <ul className="geo-qe__grid" aria-label="Variações candidatas" data-testid="quick-edit-candidates">
      {urls.map((url, index) => (
        <li key={url} data-testid={`quick-edit-variation-${String(index)}`}>
          <figure><img src={url} alt={`Variação ${String(index + 1)} da edição (candidata, ainda não aplicada)`} /></figure>
          <button type="button" disabled={busy} data-testid={`quick-edit-choose-${String(index)}`}
            onClick={() => { onChoose(index); }}>Escolher variação {index + 1}</button>
        </li>
      ))}
    </ul>
  );
}

const STATUS_TEXT: Readonly<Partial<Record<View["kind"], string>>> = {
  submitting: "Enviando a edição…",
  loading: "Carregando as variações…",
  candidates: "Variações prontas. Escolha uma para aplicar.",
  applied: "Variação aplicada. Você pode desfazer.",
};

interface ResultProps {
  readonly view: View;
  readonly projectId: string | undefined;
  readonly busy: boolean;
  readonly onJob: (view: JobView) => void;
  readonly onChoose: (index: number) => void;
  readonly onRollback: () => void;
  readonly onRetry: () => void;
}

function ResultArea({ view, projectId, busy, onJob, onChoose, onRollback, onRetry }: ResultProps) {
  switch (view.kind) {
    case "running":
      return <JobProgressPanel key={view.jobId} projectId={projectId ?? ""} jobId={view.jobId} onLifecycleChange={onJob} showServerDetails={false} />;
    case "candidates":
      return <Candidates urls={view.urls} onChoose={onChoose} busy={busy} />;
    case "applied":
      return (
        <figure data-testid="quick-edit-overlay">
          <img src={view.url} alt="Variação aplicada como sobreposição reversível sobre a base" />
          <figcaption>Sobreposição aplicada sobre a base.</figcaption>
          <button type="button" disabled={busy} data-testid="quick-edit-rollback" onClick={onRollback}>Desfazer</button>
        </figure>
      );
    case "refused":
      return <p className="geo-qe__error" role="alert" data-testid="quick-edit-refused">{REFUSED_MESSAGE}</p>;
    case "cancelled":
      return <p role="status" data-testid="quick-edit-cancelled">{MSG.cancelled}</p>;
    case "error":
      return (
        <div className="geo-qe__row">
          <p className="geo-qe__error" role="alert" data-testid="quick-edit-error">{view.message}</p>
          {view.retry && <button type="button" data-testid="quick-edit-retry" onClick={onRetry}>Tentar novamente</button>}
        </div>
      );
    default:
      return null;
  }
}

interface LicenseBarProps {
  readonly licensed: boolean;
  readonly disabled: boolean;
  readonly triggerRef: RefObject<HTMLButtonElement | null>;
  readonly onOpen: () => void;
}

function LicenseBar({ licensed, disabled, triggerRef, onOpen }: LicenseBarProps) {
  return (
    <div className="geo-qe__row">
      <button ref={triggerRef} type="button" aria-haspopup="dialog" data-testid="quick-edit-license-open" disabled={disabled} onClick={onOpen}>
        {licensed ? "Rever licença" : "Ler e aceitar a licença"}
      </button>
      <p className="geo-qe__muted" data-testid="quick-edit-license-state">{licensed ? "Licença aceita." : MSG.needLicense}</p>
    </div>
  );
}

interface FormFieldsProps {
  readonly form: Form;
  readonly disabled: boolean;
  readonly onChange: (form: Form) => void;
}

function FormFields({ form, disabled, onChange }: FormFieldsProps) {
  return (
    <>
      <label>Instrução de edição
        <textarea value={form.instruction} maxLength={MAX_INSTRUCTION} rows={3} data-testid="quick-edit-instruction" disabled={disabled}
          onChange={(event) => { onChange({ ...form, instruction: event.target.value }); }} />
      </label>
      <label>Variações (1 a 3)
        <select value={form.variations} data-testid="quick-edit-variations" disabled={disabled}
          onChange={(event) => { onChange({ ...form, variations: Number(event.target.value) }); }}>
          {[1, 2, 3].map((count) => <option key={count} value={count}>{count}</option>)}
        </select>
      </label>
    </>
  );
}

function useLicenseState(requiresLicense: boolean) {
  const [licensed, setLicensed] = useState(!requiresLicense);
  const [dialog, setDialog] = useState(false);
  const triggerRef = useRef<HTMLButtonElement | null>(null);
  const close = (accepted: boolean) => {
    if (accepted) setLicensed(true);
    setDialog(false);
    triggerRef.current?.focus();
  };
  return { licensed, dialog, triggerRef, open: () => { setDialog(true); }, close };
}

const blockReason = (licensed: boolean, target: Target | undefined): string =>
  !licensed ? MSG.needLicense : target === undefined ? MSG.emptyMask : "";

export function QuickEditPanel(props: QuickEditPanelProps) {
  const uid = useId();
  const [form, setForm] = useState<Form>({ instruction: "", variations: MIN_VARIATIONS });
  const [view, setView] = useState<View>({ kind: "idle" });
  const token = useRef(0);
  const urls = useObjectUrls();
  const flow: Flow = { view, setView, token, urls };
  const target = targetOf(props);
  const license = useLicenseState(props.requiresLicense === true);
  const { hint, send } = useSend(flow, target, form, license.licensed);
  const onJob = useJobResult(flow);
  const { busy, choose, rollback } = useSessionActions(flow);
  const working = isWorking(view);
  const blocked = blockReason(license.licensed, target);

  return (
    <section className="geo-qe" aria-labelledby={`${uid}-title`} data-testid="quick-edit-panel">
      <style>{CSS}</style>
      <h2 id={`${uid}-title`}>Editar com IA (Quick Edit)</h2>
      {props.requiresLicense === true && (
        <LicenseBar licensed={license.licensed} triggerRef={license.triggerRef} onOpen={license.open} disabled={props.sourceId === undefined} />
      )}
      <FormFields form={form} disabled={working} onChange={setForm} />
      <div className="geo-qe__row">
        <button type="button" data-testid="quick-edit-submit" disabled={working || blocked !== ""} aria-busy={working}
          aria-describedby={`${uid}-hint`} onClick={() => { void send(); }}>Editar</button>
        <p id={`${uid}-hint`} className="geo-qe__muted" data-testid="quick-edit-hint">{blocked}</p>
      </div>
      {hint !== "" && <p className="geo-qe__error" role="alert" data-testid="quick-edit-validation">{hint}</p>}
      <p role="status" aria-live="polite" data-testid="quick-edit-status">{STATUS_TEXT[view.kind] ?? ""}</p>
      <ResultArea view={view} projectId={props.projectId} busy={busy} onJob={onJob} onChoose={choose} onRollback={rollback} onRetry={() => { void send(); }} />
      {license.dialog && props.projectId !== undefined && props.sourceId !== undefined && (
        <LicenseDialog projectId={props.projectId} sourceId={props.sourceId} onClose={() => { license.close(false); }} onAccepted={() => { license.close(true); }} />
      )}
    </section>
  );
}
