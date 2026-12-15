"use client";

import { useRef, useState, type ChangeEvent } from "react";

// GEO-1604@1.10: preview antes/depois com slider somente visual e decisão sobre UMA geração.
// Toda regra de negócio (máquina de estados, idempotência, versão, outbox) é do servidor Editing; o cliente só
// dispara a transição com um command_id estável por ação (reenvio/duplo clique reaproveita a mesma chave) e
// mostra o resultado. O slider nunca altera estado: antes = base, depois = overlay publicado (GEO-1603).

export type DecisionAction = "accept" | "discard" | "generate_variation";
export interface DecisionOutcome { readonly status: string; readonly version: number; readonly variationCount: number }
export type Decide = (action: DecisionAction, input: { revisionId: string; version: number; commandId: string }) => Promise<DecisionOutcome>;

export const SLIDER = { min: 0, max: 100, step: 5, initial: 50 } as const;
export const MSG = {
  empty: "Nenhum overlay publicado para comparar.",
  loading: "Carregando a prévia…",
  error: "Não foi possível concluir a ação. Tente novamente.",
  accepted: "Edição aceita.",
  discarded: "Edição descartada. O overlay foi removido.",
  variation: "Nova variação criada",
} as const;

const API = "/api/v1";

export const decideViaApi: Decide = async (action, { revisionId, version, commandId }) => {
  const response = await fetch(`${API}/edit-revisions/${encodeURIComponent(revisionId)}/decisions`, {
    method: "POST",
    headers: { "Content-Type": "application/json", "Idempotency-Key": commandId },
    body: JSON.stringify({ action, expected_version: version }),
  });
  if (!response.ok) throw new Error(String(response.status));
  const body = (await response.json()) as { status: string; version: number; variation_count?: number };
  return { status: body.status, version: body.version, variationCount: body.variation_count ?? 0 };
};

export interface PreviewProps {
  readonly revisionId: string;
  readonly version: number;
  readonly beforeUrl: string;
  readonly afterUrl: string | null;
  readonly loading?: boolean | undefined;
  readonly decide?: Decide | undefined;
}

export function clampSlider(value: number): number {
  if (!Number.isFinite(value)) return SLIDER.initial;
  return Math.min(SLIDER.max, Math.max(SLIDER.min, Math.round(value)));
}

const SUCCESS_MESSAGE: Record<DecisionAction, (count: number) => string> = {
  accept: () => MSG.accepted,
  discard: () => MSG.discarded,
  generate_variation: (count) => `${MSG.variation} (${String(count)})`,
};

interface DecisionState {
  readonly busy: DecisionAction | null;
  readonly finalized: boolean;
  readonly message: string | null;
  readonly failed: boolean;
  readonly run: (action: DecisionAction) => Promise<void>;
  readonly retry: () => void;
}

/** Dispara a transição no servidor; command_id estável por ação e trava de reentrada (duplo clique). */
function useDecision({ revisionId, version, decide = decideViaApi }: PreviewProps): DecisionState {
  const [busy, setBusy] = useState<DecisionAction | null>(null);
  const [finalized, setFinalized] = useState(false);
  const [message, setMessage] = useState<string | null>(null);
  const [failed, setFailed] = useState(false);
  const commandIds = useRef<Map<DecisionAction, string>>(new Map());
  const inFlight = useRef(false);
  const lastAction = useRef<DecisionAction>("accept");

  async function run(action: DecisionAction) {
    if (inFlight.current || finalized) return;
    inFlight.current = true;
    lastAction.current = action;
    setBusy(action);
    setFailed(false);
    setMessage(null);
    const commandId = commandIds.current.get(action) ?? crypto.randomUUID();
    commandIds.current.set(action, commandId);
    try {
      const result = await decide(action, { revisionId, version, commandId });
      setFinalized(result.status !== "draft");
      setMessage(SUCCESS_MESSAGE[action](result.variationCount));
      commandIds.current.delete(action);
    } catch {
      setFailed(true);
      setMessage(MSG.error);
    }
    setBusy(null);
    inFlight.current = false;
  }
  return { busy, finalized, message, failed, run, retry: () => { void run(lastAction.current); } };
}

function Stage({ beforeUrl, afterUrl }: { readonly beforeUrl: string; readonly afterUrl: string }) {
  const [position, setPosition] = useState<number>(SLIDER.initial);
  const onSlide = (event: ChangeEvent<HTMLInputElement>) => { setPosition(clampSlider(Number(event.target.value))); };
  return (
    <div className="geo-pv__stage" data-testid="preview-stage">
      <img className="geo-pv__img" src={beforeUrl} alt="Antes: imagem base" />
      <img className="geo-pv__img geo-pv__after" src={afterUrl} alt="Depois: overlay publicado"
        data-testid="preview-after" style={{ clipPath: `inset(0 0 0 ${String(position)}%)` }} />
      <span className="geo-pv__label geo-pv__label--before">Antes</span>
      <span className="geo-pv__label geo-pv__label--after">Depois</span>
      <input className="geo-pv__slider" type="range" role="slider" aria-label="Comparar antes e depois"
        aria-valuemin={SLIDER.min} aria-valuemax={SLIDER.max} aria-valuenow={position}
        aria-valuetext={`${String(position)}% antes`} min={SLIDER.min} max={SLIDER.max} step={SLIDER.step}
        value={position} onChange={onSlide} data-testid="preview-slider" />
    </div>
  );
}

const ACTIONS: readonly { action: DecisionAction; label: string; title: string; kind: string; id: string }[] = [
  { action: "accept", label: "Aceitar", kind: " geo-pv__btn--primary", id: "preview-accept", title: "Aceitar: aplica esta edição e finaliza a revisão." },
  { action: "discard", label: "Descartar", kind: " geo-pv__btn--danger", id: "preview-discard", title: "Descartar: remove o overlay publicado e marca a revisão como descartada." },
  { action: "generate_variation", label: "Gerar variação", kind: "", id: "preview-variation", title: "Gerar variação: cria uma nova revisão sem alterar esta." },
];

function Actions({ state, disabled }: { readonly state: DecisionState; readonly disabled: boolean }) {
  return (
    <div className="geo-pv__actions">
      {ACTIONS.map(({ action, label, title, kind, id }) => (
        <button key={action} type="button" className={`geo-pv__btn${kind}`} disabled={disabled} aria-busy={state.busy === action}
          title={title} onClick={() => { void state.run(action); }} data-testid={id}>
          {state.busy === action ? <span aria-hidden="true" className="geo-pv__spin" /> : null}{label}
        </button>
      ))}
    </div>
  );
}

function Body({ beforeUrl, afterUrl, loading }: Pick<PreviewProps, "beforeUrl" | "afterUrl" | "loading">) {
  if (loading === true) return <div className="geo-pv__skeleton" role="status" data-testid="preview-loading">{MSG.loading}</div>;
  if (afterUrl === null) return <p className="geo-pv__state" data-testid="preview-empty">{MSG.empty}</p>;
  return <Stage beforeUrl={beforeUrl} afterUrl={afterUrl} />;
}

export function PreviewBeforeAccept(props: PreviewProps) {
  const state = useDecision(props);
  const disabled = state.busy !== null || state.finalized || props.loading === true || props.afterUrl === null;
  return (
    <section className="geo-pv" aria-label="Preview antes de aceitar" aria-busy={props.loading === true || state.busy !== null} data-testid="preview-root">
      <style>{STYLE}</style>
      <Body beforeUrl={props.beforeUrl} afterUrl={props.afterUrl} loading={props.loading} />
      <Actions state={state} disabled={disabled} />
      {state.message !== null ? (
        <p role={state.failed ? "alert" : "status"} className={state.failed ? "geo-pv__state geo-pv__state--error" : "geo-pv__state"} data-testid="preview-message">
          {state.message}
          {state.failed ? <button type="button" className="geo-pv__btn" onClick={state.retry} data-testid="preview-retry">Tentar novamente</button> : null}
        </p>
      ) : null}
    </section>
  );
}

const STYLE = `
.geo-pv{--pv-fg:var(--geo-fg,#14202B);--pv-surface:var(--geo-surface,#FFFFFF);--pv-border:var(--geo-border,#D5DCE4);--pv-focus:var(--geo-focus,#1F5FD6);
--pv-primary:var(--geo-primary,#1F4FB3);--pv-danger:var(--geo-danger,#A11D1D);--pv-touch:var(--geo-touch,2.75rem);--pv-gap:var(--geo-gap,1rem);--pv-radius:var(--geo-radius,0.5rem);
display:grid;gap:var(--pv-gap);min-width:0;padding:var(--pv-gap);color:var(--pv-fg);background:var(--pv-surface);border:1px solid var(--pv-border);border-radius:var(--pv-radius);overflow-wrap:anywhere}
.geo-pv__stage{position:relative;min-width:0;overflow:hidden;border-radius:var(--pv-radius)}
.geo-pv__img{display:block;width:100%;height:auto}
.geo-pv__after{position:absolute;inset:0;height:100%;object-fit:cover}
.geo-pv__label{position:absolute;top:calc(var(--pv-gap) / 2);padding:0.25rem 0.5rem;color:#FFFFFF;background:#14202B;border-radius:var(--pv-radius)}
.geo-pv__label--before{left:calc(var(--pv-gap) / 2)}.geo-pv__label--after{right:calc(var(--pv-gap) / 2)}
.geo-pv__slider{position:absolute;left:0;right:0;bottom:0;width:100%;min-height:var(--pv-touch);margin:0;cursor:col-resize}
.geo-pv__slider:focus-visible,.geo-pv__btn:focus-visible{outline:3px solid var(--pv-focus);outline-offset:2px}
.geo-pv__actions{display:flex;flex-wrap:wrap;gap:calc(var(--pv-gap) / 2);min-width:0}
.geo-pv__btn{display:inline-flex;align-items:center;justify-content:center;gap:0.5rem;min-width:var(--pv-touch);min-height:var(--pv-touch);max-width:100%;box-sizing:border-box;padding:0 var(--pv-gap);font:inherit;color:var(--pv-fg);background:var(--pv-surface);border:2px solid var(--pv-fg);border-radius:var(--pv-radius);cursor:pointer}
.geo-pv__btn--primary{color:#FFFFFF;background:var(--pv-primary);border-color:var(--pv-primary)}
.geo-pv__btn--danger{color:var(--pv-danger);border-color:var(--pv-danger)}
.geo-pv__btn:disabled{opacity:0.6;border-style:dashed;cursor:not-allowed}
.geo-pv__state{margin:0;min-width:0}.geo-pv__state--error{color:var(--pv-danger)}
.geo-pv__skeleton{min-height:calc(var(--pv-touch) * 3);display:grid;place-items:center;background:var(--pv-border);border-radius:var(--pv-radius)}
.geo-pv__spin{width:1rem;height:1rem;border:2px solid currentColor;border-top-color:transparent;border-radius:50%;animation:geo-pv-spin 0.8s linear infinite}
@keyframes geo-pv-spin{to{transform:rotate(360deg)}}
@media (max-width:360px){.geo-pv__actions{flex-direction:column}.geo-pv__btn{width:100%}}
`;
