"use client";

import { useEffect, useId, useRef, useState } from "react";
import { isProjectId } from "../projects/geo_0901_projeto_ativo";
import type { LayerDescriptor } from "../projects/geo_0305_painel_de_camadas";
import type { SelectionOutput } from "./geo_0701_brush_poligono_e_retangulo";

// GEO-0701 (lote 4e2, parte web): painel "Cache da área". Chama a API de cache da AOI por caminho
// relativo (/api/v1/..., via rewrite do Next). Nunca exibe URL, caminho ou IP vindos da API.

export const preloadUrl = (projectId: string): string => `/api/v1/projects/${encodeURIComponent(projectId)}/aoi-cache/preloads`;
export const CLEAR_URL = "/api/v1/aoi-cache";
export const POLL_INTERVAL_MS = 1000;
export const MAX_ZOOM = 22;
export const UNAVAILABLE_TEXT = "Cache indisponível";
export const TERMS_TEXT = "Uso sujeito aos termos da fonte";

export type Bbox = readonly [west: number, south: number, east: number, north: number];

export interface ReadyArea { readonly preload_id?: string; readonly bbox: Bbox; readonly zoom: number }

const MAX_TILES = 1024;
const MAX_MERCATOR_LATITUDE = 85.0511287798066;
const ZOOM_ERROR = "Informe um zoom inteiro de 0 a 22.";
const AREA_ERROR = "Área grande demais para esse zoom (máx. 1024 tiles)";

const ERROR_TEXT: Readonly<Record<number, string>> = {
  400: "Área inválida",
  422: "Área grande demais: diminua a área ou o zoom (máx. 1024 tiles)",
  403: "Esta fonte não permite cache",
  429: "Já existe uma pré-carga em andamento",
  401: "Sem autenticação (use o modo local)",
  503: UNAVAILABLE_TEXT,
};

export function selectionBbox(selection: SelectionOutput): Bbox {
  const points = selection.tipo === "brush" ? selection.pontos : selection.vertices;
  const lngs = points.map(([lng]) => lng);
  const lats = points.map(([, lat]) => lat);
  return [Math.min(...lngs), Math.min(...lats), Math.max(...lngs), Math.max(...lats)];
}

export function clampZoom(zoom: number | undefined): number {
  const value = zoom === undefined || !Number.isFinite(zoom) ? 0 : Math.round(zoom);
  return Math.min(MAX_ZOOM, Math.max(0, value));
}

function estimateTiles([west, south, east, north]: Bbox, zoom: number): number | undefined {
  if (south < -MAX_MERCATOR_LATITUDE || north > MAX_MERCATOR_LATITUDE) return undefined;
  const tilesPerAxis = 2 ** zoom;
  const x = (lon: number) => (lon + 180) / 360;
  const y = (lat: number) => (1 - Math.asinh(Math.tan(lat * (Math.PI / 180))) / Math.PI) / 2;
  const span = (low: number, high: number) => {
    const first = Math.min(tilesPerAxis - 1, Math.max(0, Math.floor(low * tilesPerAxis)));
    // A borda máxima sobre um limite XYZ não inclui o tile seguinte.
    const last = high > low ? Math.ceil(high * tilesPerAxis) - 1 : first;
    return Math.min(tilesPerAxis - 1, Math.max(first, last)) - first + 1;
  };
  return span(x(west), x(east)) * span(y(north), y(south));
}

export function errorText(status: number): string {
  return ERROR_TEXT[status] ?? UNAVAILABLE_TEXT;
}

const ISO_UTC = /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?(Z|\+00:00)$/;
const BRASILIA_DATE = new Intl.DateTimeFormat("pt-BR", {
  timeZone: "America/Sao_Paulo", dateStyle: "short", timeStyle: "medium",
});
const count = (value: unknown): number => (typeof value === "number" && Number.isInteger(value) && value >= 0 ? value : 0);

function formatDate(value: unknown): string | undefined {
  if (typeof value !== "string" || !ISO_UTC.test(value)) return undefined;
  const date = new Date(value);
  if (!Number.isFinite(date.getTime()) || date.toISOString().slice(0, 19) !== value.slice(0, 19)) return undefined;
  return BRASILIA_DATE.format(date);
}

type Phase = "idle" | "running" | "complete" | "incomplete" | "error";
interface State {
  readonly phase: Phase;
  readonly obtained: number;
  readonly expected: number;
  readonly fetchedAt?: string | undefined;
  readonly text: string;
}
const IDLE: State = { phase: "idle", obtained: 0, expected: 0, text: "" };
const failure = (text: string): State => ({ ...IDLE, phase: "error", text });

interface Reply { readonly status: number; readonly body: Record<string, unknown> }

/** Nunca lança: falha de rede vira status 0 (→ "Cache indisponível"). */
async function call(url: string, init?: RequestInit): Promise<Reply> {
  try {
    const res = init === undefined ? await fetch(url) : await fetch(url, init);
    const body = (await res.json().catch(() => ({}))) as Record<string, unknown>;
    return { status: res.status, body };
  } catch {
    return { status: 0, body: {} };
  }
}
const isOk = (reply: Reply): boolean => reply.status >= 200 && reply.status < 300;

/** Só lê números, o status e uma data ISO validada: nada textual da API chega à tela. */
function statusState(body: Record<string, unknown>): State {
  const obtained = count(body["obtained"]);
  const expected = count(body["expected"]);
  const at = (body["provenance"] as Record<string, unknown> | null | undefined)?.["fetched_at_utc"];
  const fetchedAt = formatDate(at);
  switch (body["status"]) {
    case "running": return { phase: "running", obtained, expected, text: "Pré-carga em andamento" };
    case "complete": return { phase: "complete", obtained, expected, fetchedAt, text: `Área pronta (${String(obtained)} tiles)` };
    case "incomplete":
      return { phase: "incomplete", obtained, expected, fetchedAt, text: `Faltaram ${String(Math.max(0, expected - obtained))} tiles` };
    default: return failure(UNAVAILABLE_TEXT);
  }
}

export interface CacheAoiPanelProps {
  readonly projectId?: string | undefined;
  readonly onReady?: ((area: ReadyArea | undefined) => void) | undefined;
  readonly selection: SelectionOutput | undefined;
  readonly activeBase: LayerDescriptor | undefined;
  readonly zoom: number | undefined;
}

const CSS = `
.geo-cache{--ck-fg:var(--geo-fg,#14202B);--ck-surface:var(--geo-surface,#FFFFFF);--ck-border:var(--geo-border,#D5DCE4);--ck-muted:var(--geo-muted,#566372);
--ck-accent:var(--geo-accent-text,#2358BD);--ck-error:var(--geo-error,#A11D1D);--ck-focus:var(--geo-focus,#4C8DFF);
--ck-touch:var(--geo-touch,2.75rem);--ck-gap:var(--geo-gap,1rem);--ck-radius:var(--geo-radius,0.5rem);
display:flex;flex-direction:column;gap:var(--ck-gap);min-width:0;color:var(--ck-fg);background:var(--ck-surface);border:1px solid var(--ck-border);border-radius:var(--ck-radius);padding:var(--ck-gap)}
.geo-cache h2{margin:0;font-size:1.1rem}
.geo-cache__row{display:flex;flex-wrap:wrap;align-items:center;gap:calc(var(--ck-gap) / 2);min-width:0}
.geo-cache :is(button,input){min-height:var(--ck-touch);min-width:var(--ck-touch);font:inherit;color:var(--ck-fg);background:var(--ck-surface);border:2px solid var(--ck-muted);border-radius:var(--ck-radius);padding:0 var(--ck-gap);overflow-wrap:anywhere}
.geo-cache button{cursor:pointer}
.geo-cache input{width:5rem;box-sizing:border-box;padding:0 calc(var(--ck-gap) / 2)}
.geo-cache button:disabled{cursor:not-allowed;opacity:0.7;border-style:dashed}
.geo-cache :is(button,input):focus-visible{outline:3px solid var(--ck-focus);outline-offset:2px}
.geo-cache__bar{width:100%;height:var(--ck-gap);border:2px solid var(--ck-muted);border-radius:var(--ck-radius);overflow:hidden;background:var(--ck-surface)}
.geo-cache__bar>span{display:block;height:100%;background:var(--ck-accent)}
.geo-cache__status,.geo-cache__note{margin:0;overflow-wrap:anywhere;color:var(--ck-muted)}
.geo-cache__status{color:var(--ck-fg);font-weight:700}
.geo-cache__note[data-kind="error"]{color:var(--ck-error)}
.geo-cache__status[data-kind="error"]{color:var(--ck-error);border-left:4px solid var(--ck-error);padding-left:calc(var(--ck-gap) / 2)}
`;

function usePreload(setState: (state: State) => void, onReady: CacheAoiPanelProps["onReady"]) {
  const alive = useRef(true);
  const timer = useRef<ReturnType<typeof setTimeout> | undefined>(undefined);
  const stop = () => {
    clearTimeout(timer.current);
    timer.current = undefined;
  };
  useEffect(() => {
    alive.current = true;
    return () => {
      alive.current = false;
      stop();
    };
  }, []);
  const start = async (projectId: string, area: ReadyArea, sourceId: string) => {
    const url = preloadUrl(projectId);
    const { bbox, zoom } = area;
    const poll = (id: string) => {
      timer.current = setTimeout(() => { void tick(id); }, POLL_INTERVAL_MS);
    };
    const tick = async (id: string) => {
      const reply = await call(`${url}/${encodeURIComponent(id)}`);
      if (!alive.current) return;
      const next = isOk(reply) ? statusState(reply.body) : failure(errorText(reply.status));
      setState(next);
      if (next.phase === "complete") onReady?.({ ...area, preload_id: id });
      if (next.phase === "running") poll(id);
    };

    stop();
    setState({ phase: "running", obtained: 0, expected: 0, text: "Pré-carga iniciada" });
    const reply = await call(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ source_id: sourceId, bbox, zoom }),
    });
    if (!alive.current) return;
    const id = reply.body["preload_id"];
    if (isOk(reply) && typeof id === "string") poll(id);
    else setState(failure(isOk(reply) ? UNAVAILABLE_TEXT : errorText(reply.status)));
  };
  return { start, alive };
}

function usePreloadZoom(bbox: Bbox | undefined, zoom: number | undefined) {
  const [editedZoom, setEditedZoom] = useState<string>();
  const zoomValue = editedZoom ?? String(clampZoom(zoom));
  const numericZoom = Number(zoomValue);
  const validZoom = zoomValue !== "" && Number.isInteger(numericZoom) && numericZoom >= 0 && numericZoom <= MAX_ZOOM;
  const estimate = bbox !== undefined && validZoom ? estimateTiles(bbox, numericZoom) : undefined;
  const areaTooLarge = estimate !== undefined && estimate > MAX_TILES;
  return { zoomValue, setEditedZoom, numericZoom, validZoom, estimate, areaTooLarge };
}

function useCachePanel({ projectId, onReady, selection, activeBase, zoom }: CacheAoiPanelProps) {
  const [state, setState] = useState<State>(IDLE);
  const [confirming, setConfirming] = useState(false);
  const [cleared, setCleared] = useState("");
  const [clearing, setClearing] = useState(false);
  const bbox = selection === undefined ? undefined : selectionBbox(selection);
  const preloadZoom = usePreloadZoom(bbox, zoom);
  const hasProject = isProjectId(projectId);
  const canStart = hasProject && bbox !== undefined && activeBase !== undefined && preloadZoom.validZoom && !preloadZoom.areaTooLarge && !clearing;
  const { start, alive } = usePreload(setState, onReady);
  const preload = async () => {
    if (!canStart || state.phase === "running") return;
    setCleared("");
    setConfirming(false);
    await start(projectId, { bbox, zoom: preloadZoom.numericZoom }, activeBase.id);
  };
  const clear = async () => {
    if (!hasProject || clearing || state.phase === "running") return;
    setConfirming(false);
    setClearing(true);
    const reply = await call(CLEAR_URL, { method: "DELETE" });
    if (!alive.current) return;
    setClearing(false);
    if (isOk(reply)) {
      setState(IDLE);
      onReady?.(undefined);
    }
    setCleared(isOk(reply) ? `${String(count(reply.body["deleted"]))} tiles apagados` : errorText(reply.status));
  };
  return { state, confirming, setConfirming, cleared, clearing, preload, clear, preloadZoom, canStart, hasProject };
}

interface ControlsProps {
  readonly state: State;
  readonly canStart: boolean;
  readonly hasProject: boolean;
  readonly confirming: boolean;
  readonly clearing: boolean;
  readonly onPreload: () => void;
  readonly onAskClear: () => void;
}

function Controls({ state, canStart, hasProject, confirming, clearing, onPreload, onAskClear }: ControlsProps) {
  const running = state.phase === "running";
  return (
    <div className="geo-cache__row">
      <button type="button" disabled={!canStart || running} onClick={onPreload}>
        {state.phase === "incomplete" ? "Tentar de novo" : "Pré-carregar área"}
      </button>
      {!confirming && <button type="button" disabled={!hasProject || running || clearing} onClick={onAskClear}>Limpar cache</button>}
    </div>
  );
}

function Progress({ state }: { readonly state: State }) {
  if (state.phase === "idle" || state.phase === "error") return null;
  const percent = state.expected > 0 ? Math.min(100, Math.round((state.obtained / state.expected) * 100)) : 0;
  return (
    <div className="geo-cache__bar" role="progressbar" aria-label="Progresso da pré-carga" aria-valuemin={0}
      aria-valuemax={state.expected} aria-valuenow={state.obtained}
      aria-valuetext={`${String(state.obtained)} de ${String(state.expected)} tiles`}>
      <span style={{ width: `${String(percent)}%` }} />
    </div>
  );
}

function termsText(base: LayerDescriptor | undefined): string {
  if (base === undefined) return TERMS_TEXT;
  return `${TERMS_TEXT}: ${base.nome}${base.atribuicao === undefined ? "" : ` — ${base.atribuicao}`}`;
}

interface ConfirmProps { readonly busy: boolean; readonly onConfirm: () => void; readonly onCancel: () => void }

function ConfirmClear({ busy, onConfirm, onCancel }: ConfirmProps) {
  return (
    <div className="geo-cache__row" role="group" aria-label="Confirmar limpeza do cache">
      <span>Apagar todo o cache?</span>
      <button type="button" disabled={busy} onClick={onConfirm}>Confirmar limpeza</button>
      <button type="button" onClick={onCancel}>Cancelar</button>
    </div>
  );
}

function PreloadZoom({ zoomValue, setEditedZoom, validZoom, estimate, areaTooLarge }: ReturnType<typeof usePreloadZoom>) {
  const zoomErrorId = useId();
  return (
    <>
      <label className="geo-cache__row">
        <span>Zoom da pré-carga</span>
        <input type="number" min={0} max={MAX_ZOOM} step={1} value={zoomValue}
          aria-invalid={!validZoom} aria-describedby={validZoom ? undefined : zoomErrorId}
          onChange={(event) => { setEditedZoom(event.target.value); }} />
      </label>
      {!validZoom && <p id={zoomErrorId} className="geo-cache__note" data-kind="error">{ZOOM_ERROR}</p>}
      {estimate !== undefined && <p className="geo-cache__note">Estimativa: {estimate} tiles</p>}
      {areaTooLarge && <p className="geo-cache__note" data-kind="error">{AREA_ERROR}</p>}
    </>
  );
}

export function CacheAoiPanel(props: CacheAoiPanelProps) {
  return <CacheAoiPanelContent key={props.projectId} {...props} />;
}

function CacheAoiPanelContent(props: CacheAoiPanelProps) {
  const { selection, activeBase } = props;
  const { state, confirming, setConfirming, cleared, clearing, preload, clear, preloadZoom, canStart, hasProject } = useCachePanel(props);
  return (
    <section className="geo-cache" aria-labelledby="geo-cache-title" data-testid="cache-aoi-panel">
      <style>{CSS}</style>
      <h2 id="geo-cache-title">Cache da área</h2>
      <p className="geo-cache__note">{termsText(activeBase)}</p>
      <PreloadZoom {...preloadZoom} />
      {!hasProject && <p className="geo-cache__note">Cache indisponível sem projeto ativo.</p>}
      <Controls state={state} canStart={canStart} hasProject={hasProject} confirming={confirming} clearing={clearing}
        onPreload={() => { void preload(); }} onAskClear={() => { setConfirming(true); }} />
      {selection === undefined && <p className="geo-cache__note">Desenhe uma área para pré-carregar.</p>}
      {confirming && <ConfirmClear busy={state.phase === "running"} onConfirm={() => { void clear(); }} onCancel={() => { setConfirming(false); }} />}
      <Progress state={state} />
      <p className="geo-cache__status" role="status" aria-live="polite" data-kind={state.phase === "error" ? "error" : "info"}>
        {state.phase === "error" ? `Falha: ${state.text}` : state.text}
      </p>
      {state.fetchedAt !== undefined && activeBase !== undefined && (
        <p className="geo-cache__note">Fonte: {activeBase.nome} — baixado em {state.fetchedAt}</p>
      )}
      <p className="geo-cache__note" aria-live="polite">{cleared}</p>
    </section>
  );
}
