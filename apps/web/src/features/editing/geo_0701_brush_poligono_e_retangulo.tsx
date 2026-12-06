"use client";

import { useId, useRef, useState, type KeyboardEvent, type PointerEvent, type RefObject } from "react";

// GEO-0701 (só frontend): ferramentas de seleção (retângulo, polígono, brush) por eventos de ponteiro.
// Componente autônomo: converte tela→mapa com map.unproject e entrega um objeto serializável.
// Sem rede, sem storage e sem chamada à API (não há rota no plano). Desenhar seleção é só geometria:
// `enabled` (padrão true) não depende de policy VIEW_ONLY nem de aceite; não altera o botão "Editar".
// A rasterização/alinhamento à grade do patch é feita no contexto Editing (Python), não aqui.

export const MIN_POLYGON_VERTICES = 3;
export const MAX_POLYGON_VERTICES = 4096;
export const MAX_BRUSH_POINTS = 10000;
export const MIN_BRUSH_RADIUS = 1;
export const MAX_BRUSH_RADIUS = 256;
const KEY_STEP = 8;

export type SelectionTool = "retangulo" | "poligono" | "brush";
export type LngLat = readonly [number, number];

/** Saída serializável, em coordenadas de mapa EPSG:4326 [lng, lat]. */
export type SelectionOutput =
  | { readonly tipo: "retangulo"; readonly vertices: readonly [LngLat, LngLat] }
  | { readonly tipo: "poligono"; readonly vertices: readonly LngLat[] }
  | { readonly tipo: "brush"; readonly pontos: readonly LngLat[]; readonly raio: number };

export interface SelectionMap {
  unproject(point: [number, number]): { lng: number; lat: number };
  project?(lngLat: [number, number]): { x: number; y: number };
}

/** Limites do patch em coordenadas de mapa; opcional (permite detectar seleção toda fora). */
export interface PatchBounds {
  readonly west: number;
  readonly south: number;
  readonly east: number;
  readonly north: number;
}

export interface SelectionToolsProps {
  readonly map: SelectionMap | undefined;
  /** Padrão true. Independente de policy/aceite. */
  readonly enabled?: boolean;
  readonly onSelectionChange?: (selection: SelectionOutput) => void;
  readonly patch?: PatchBounds;
  /** Pixels de tela por pixel do patch, só para a prévia do raio do brush. */
  readonly screenPxPerPatchPx?: number;
}

type Screen = readonly [number, number];
interface Vertex { readonly screen: Screen; readonly lngLat: LngLat }
type Notice = { readonly kind: "info" | "error"; readonly text: string };
interface Confirmed { readonly tool: SelectionTool; readonly vertices: readonly Vertex[]; readonly radius: number }
type Validation = { ok: true; selection: SelectionOutput } | { ok: false; message: string };

const TOOLS: readonly { id: SelectionTool; label: string; help: string }[] = [
  { id: "retangulo", label: "Retângulo", help: "Arraste e solte. Teclado: Espaço inicia, setas movem o canto, Enter confirma." },
  { id: "poligono", label: "Polígono", help: "Clique por vértice; duplo clique ou Enter fecha. Teclado: Espaço adiciona vértice, setas ajustam o último." },
  { id: "brush", label: "Brush", help: "Arraste para pintar. Teclado: Espaço inicia, setas deslocam o brush, Enter confirma." },
];

// ---------------------------------------------------------------- validação (pura)

const BOUNDS = {
  retangulo: { min: 2, max: 2, unit: "cantos", min_text: "O retângulo precisa de 2 cantos." },
  poligono: { min: MIN_POLYGON_VERTICES, max: MAX_POLYGON_VERTICES, unit: "vértices", min_text: "O polígono precisa de ao menos 3 vértices." },
  brush: { min: 1, max: MAX_BRUSH_POINTS, unit: "pontos", min_text: "O brush precisa de ao menos 1 ponto." },
} as const;

type Check = string | undefined;

function cardinalityError(tool: SelectionTool, count: number): Check {
  const bounds = BOUNDS[tool];
  if (count > bounds.max) return `Limite de ${String(bounds.max)} ${bounds.unit} excedido.`;
  return count < bounds.min || (tool === "retangulo" && count !== 2) ? bounds.min_text : undefined;
}

function coordinateError([lng, lat]: LngLat): Check {
  if (!Number.isFinite(lng) || !Number.isFinite(lat)) return "Coordenada inválida (não finita).";
  if (lng < -180 || lng > 180) return "Longitude fora de [-180, 180].";
  if (lat <= -90 || lat >= 90) return "Latitude fora de (-90, 90): polos não são suportados.";
  return undefined;
}

function coordinatesError(lngLats: readonly LngLat[]): Check {
  for (const point of lngLats) {
    const error = coordinateError(point);
    if (error !== undefined) return error;
  }
  const lngs = lngLats.map(([lng]) => lng);
  return Math.max(...lngs) - Math.min(...lngs) > 180 ? "A seleção não pode cruzar o antimeridiano." : undefined;
}

function radiusError(radius: number): Check {
  const valid = Number.isInteger(radius) && radius >= MIN_BRUSH_RADIUS && radius <= MAX_BRUSH_RADIUS;
  return valid ? undefined : `O raio deve ser inteiro entre ${String(MIN_BRUSH_RADIUS)} e ${String(MAX_BRUSH_RADIUS)} px.`;
}

function outsidePatch(lngLats: readonly LngLat[], patch: PatchBounds): boolean {
  const lngs = lngLats.map(([lng]) => lng);
  const lats = lngLats.map(([, lat]) => lat);
  return Math.max(...lngs) < patch.west || Math.min(...lngs) > patch.east ||
    Math.max(...lats) < patch.south || Math.min(...lats) > patch.north;
}

function shapeError(tool: SelectionTool, lngLats: readonly LngLat[], patch?: PatchBounds): Check {
  const [first, second] = lngLats;
  if (tool === "retangulo" && first !== undefined && second !== undefined &&
      (first[0] === second[0] || first[1] === second[1])) return "O retângulo precisa ter largura e altura.";
  if (new Set(lngLats.map(([lng, lat]) => `${String(lng)},${String(lat)}`)).size !== lngLats.length) {
    return "Vértices repetidos.";
  }
  return patch !== undefined && outsidePatch(lngLats, patch) ? "A seleção está toda fora do patch." : undefined;
}

function buildSelection(tool: SelectionTool, lngLats: readonly LngLat[], radius: number): SelectionOutput {
  if (tool === "brush") return { tipo: "brush", pontos: lngLats, raio: radius };
  if (tool === "retangulo") return { tipo: "retangulo", vertices: [lngLats[0] as LngLat, lngLats[1] as LngLat] };
  return { tipo: "poligono", vertices: lngLats };
}

export function validateSelection(
  tool: SelectionTool,
  lngLats: readonly LngLat[],
  radius: number,
  patch?: PatchBounds,
): Validation {
  // Cardinalidade e tipos antes de qualquer cálculo sobre as coordenadas.
  const message = cardinalityError(tool, lngLats.length) ?? coordinatesError(lngLats) ??
    (tool === "brush" ? radiusError(radius) : shapeError(tool, lngLats, patch));
  return message === undefined ? { ok: true, selection: buildSelection(tool, lngLats, radius) } : { ok: false, message };
}

const CSS = `
.geo-selection{--sel-fg:var(--geo-fg,#14202B);--sel-surface:var(--geo-surface,#FFFFFF);--sel-border:var(--geo-border,#D5DCE4);
--sel-muted:var(--geo-muted,#566372);--sel-allowed:var(--geo-accent-text,#2358BD);--sel-allowed-soft:var(--geo-accent-soft,rgba(47,111,235,0.14));
--sel-error:var(--geo-error,#A11D1D);--sel-focus:var(--geo-focus,#4C8DFF);--sel-touch:var(--geo-touch,2.75rem);--sel-gap:var(--geo-gap,1rem);--sel-radius:var(--geo-radius,0.5rem);
position:absolute;inset:0;display:flex;flex-direction:column;pointer-events:none;min-width:0;color:var(--sel-fg)}
.geo-selection__bar{pointer-events:auto;display:flex;flex-wrap:wrap;align-items:center;gap:calc(var(--sel-gap) / 2);padding:calc(var(--sel-gap) / 2);
background:var(--sel-surface);border:1px solid var(--sel-border);border-radius:var(--sel-radius);margin:calc(var(--sel-gap) / 2);align-self:flex-start;max-width:calc(100% - var(--sel-gap));min-width:0}
.geo-selection__tool{min-height:var(--sel-touch);min-width:var(--sel-touch);padding:0 var(--sel-gap);font:inherit;color:var(--sel-fg);background:var(--sel-surface);
border:2px solid var(--sel-muted);border-radius:var(--sel-radius);cursor:pointer;overflow-wrap:anywhere}
.geo-selection__tool[aria-pressed="true"]{background:var(--sel-allowed-soft);border-color:var(--sel-allowed);color:var(--sel-allowed);font-weight:700;text-decoration:underline}
.geo-selection[data-state="blocked"] .geo-selection__tool,.geo-selection[data-state="blocked"] .geo-selection__radius input{cursor:not-allowed;opacity:0.6;border-style:dashed}
.geo-selection__radius{display:flex;align-items:center;gap:calc(var(--sel-gap) / 2);min-width:0}
.geo-selection__radius input{min-height:var(--sel-touch);width:5rem;font:inherit;color:var(--sel-fg);background:var(--sel-surface);border:2px solid var(--sel-muted);border-radius:var(--sel-radius);padding:0 calc(var(--sel-gap) / 2)}
.geo-selection__surface{pointer-events:none;position:relative;flex:1;min-height:0;overflow:hidden;touch-action:none;outline-offset:-4px}
.geo-selection__surface[data-active="true"]{pointer-events:auto;cursor:crosshair}
.geo-selection[data-state="blocked"] .geo-selection__surface{pointer-events:none;cursor:not-allowed}
.geo-selection__surface:focus-visible{outline:3px solid var(--sel-focus);box-shadow:inset 0 0 0 5px var(--sel-surface)}
.geo-selection__tool:focus-visible,.geo-selection__radius input:focus-visible{outline:3px solid var(--sel-focus);outline-offset:2px}
.geo-selection__svg{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}
.geo-selection__legend{pointer-events:auto;margin:calc(var(--sel-gap) / 2);padding:calc(var(--sel-gap) / 2);background:var(--sel-surface);border:1px solid var(--sel-border);
border-radius:var(--sel-radius);overflow-wrap:anywhere;min-width:0;align-self:flex-start;max-width:calc(100% - var(--sel-gap))}
.geo-selection__legend p{margin:0}
.geo-selection__error{color:var(--sel-error);font-weight:700;border-left:4px solid var(--sel-error);padding-left:calc(var(--sel-gap) / 2)}
`;

function describe(tool: SelectionTool, count: number, radius: number): string {
  const n = String(count);
  if (tool === "brush") return `Brush: ${n} ponto(s), raio ${String(radius)} px.`;
  return `${tool === "retangulo" ? "Retângulo" : "Polígono"}: ${n} vértice(s).`;
}

// ---------------------------------------------------------------- estado

interface Ctx {
  readonly map: SelectionMap | undefined;
  readonly blocked: boolean;
  readonly patch: PatchBounds | undefined;
  readonly scale: number;
  readonly onChange: ((selection: SelectionOutput) => void) | undefined;
  readonly surface: RefObject<HTMLDivElement | null>;
  readonly capturedPointer: RefObject<number | null>;
  readonly dragging: RefObject<boolean>;
  readonly tool: SelectionTool | null;
  readonly setTool: (tool: SelectionTool | null) => void;
  readonly radius: number;
  readonly setRadius: (radius: number) => void;
  readonly draft: readonly Vertex[];
  readonly setDraft: (draft: readonly Vertex[]) => void;
  readonly hover: Vertex | null;
  readonly setHover: (vertex: Vertex | null) => void;
  readonly confirmed: Confirmed | null;
  readonly setConfirmed: (confirmed: Confirmed) => void;
  readonly notice: Notice;
  readonly setNotice: (notice: Notice) => void;
  readonly cursor: Screen | null;
  readonly setCursor: (cursor: Screen) => void;
}

function useCtx(props: SelectionToolsProps): Ctx {
  const [tool, setTool] = useState<SelectionTool | null>(null);
  const [radius, setRadius] = useState(8);
  const [draft, setDraft] = useState<readonly Vertex[]>([]);
  const [hover, setHover] = useState<Vertex | null>(null);
  const [confirmed, setConfirmed] = useState<Confirmed | null>(null);
  const [notice, setNotice] = useState<Notice>({ kind: "info", text: "" });
  const [cursor, setCursor] = useState<Screen | null>(null);
  const surface = useRef<HTMLDivElement>(null);
  const capturedPointer = useRef<number | null>(null);
  const dragging = useRef(false);
  return {
    map: props.map, blocked: props.enabled === false, patch: props.patch, scale: props.screenPxPerPatchPx ?? 1,
    onChange: props.onSelectionChange, surface, capturedPointer, dragging,
    tool, setTool, radius, setRadius, draft, setDraft, hover, setHover, confirmed, setConfirmed,
    notice, setNotice, cursor, setCursor,
  };
}

function vertexAt(ctx: Ctx, x: number, y: number): Vertex {
  const point = ctx.map?.unproject([x, y]);
  return { screen: [x, y], lngLat: [point?.lng ?? Number.NaN, point?.lat ?? Number.NaN] };
}

function surfaceBox(ctx: Ctx): { left: number; top: number; width: number; height: number } {
  const rect = ctx.surface.current?.getBoundingClientRect();
  return { left: rect?.left ?? 0, top: rect?.top ?? 0, width: rect?.width ?? 0, height: rect?.height ?? 0 };
}

function localVertex(ctx: Ctx, event: PointerEvent): Vertex {
  const { left, top } = surfaceBox(ctx);
  return vertexAt(ctx, event.clientX - left, event.clientY - top);
}

function cancel(ctx: Ctx, text = "Seleção cancelada."): void {
  releasePointer(ctx);
  ctx.dragging.current = false;
  ctx.setDraft([]);
  ctx.setHover(null);
  ctx.setNotice({ kind: "info", text });
}

function commit(ctx: Ctx, tool: SelectionTool, vertices: readonly Vertex[]): void {
  ctx.dragging.current = false;
  ctx.setDraft([]);
  ctx.setHover(null);
  const result = validateSelection(tool, vertices.map((v) => v.lngLat), ctx.radius, ctx.patch);
  if (!result.ok) {
    // Erro explícito: nunca silêncio e nunca onSelectionChange.
    ctx.setNotice({ kind: "error", text: result.message });
    return;
  }
  releasePointer(ctx);
  ctx.setTool(null);
  ctx.setConfirmed({ tool, vertices, radius: ctx.radius });
  ctx.setNotice({ kind: "info", text: `Seleção confirmada. ${describe(tool, vertices.length, ctx.radius)}` });
  ctx.onChange?.(result.selection);
}

function append(ctx: Ctx, tool: SelectionTool, vertex: Vertex): void {
  const bounds = BOUNDS[tool];
  if (ctx.draft.length >= bounds.max) {
    ctx.setNotice({ kind: "error", text: `Limite de ${String(bounds.max)} ${bounds.unit} excedido.` });
    ctx.dragging.current = false;
    return;
  }
  ctx.setDraft([...ctx.draft, vertex]);
}

function sameScreen(a: Vertex | undefined, b: Vertex): boolean {
  return a !== undefined && a.screen[0] === b.screen[0] && a.screen[1] === b.screen[1];
}

function closePolygon(ctx: Ctx): void {
  // O duplo clique deixa vértices duplicados no mesmo ponto: consolida.
  commit(ctx, "poligono", ctx.draft.filter((v, i) => i === 0 || !sameScreen(ctx.draft[i - 1], v)));
}

// ---------------------------------------------------------------- ponteiro

function releasePointer(ctx: Ctx): void {
  const id = ctx.capturedPointer.current;
  const surface = ctx.surface.current;
  if (id !== null && surface?.hasPointerCapture(id)) surface.releasePointerCapture(id);
  ctx.capturedPointer.current = null;
}

function pointerDown(ctx: Ctx, event: PointerEvent<HTMLDivElement>): void {
  const { tool } = ctx;
  if (ctx.blocked || tool === null || event.button > 0) return;
  const vertex = localVertex(ctx, event);
  ctx.setCursor(vertex.screen);
  if (typeof event.currentTarget.setPointerCapture === "function") {
    event.currentTarget.setPointerCapture(event.pointerId);
    ctx.capturedPointer.current = event.pointerId;
  }
  ctx.setNotice({ kind: "info", text: "" });
  if (tool === "poligono") {
    append(ctx, tool, vertex);
    return;
  }
  ctx.setDraft(tool === "retangulo" ? [vertex, vertex] : [vertex]);
  ctx.dragging.current = true;
}

function pointerMove(ctx: Ctx, event: PointerEvent<HTMLDivElement>): void {
  const { tool, draft } = ctx;
  if (ctx.blocked || tool === null) return;
  const vertex = localVertex(ctx, event);
  if (tool === "poligono") {
    if (draft.length > 0) ctx.setHover(vertex);
  } else if (ctx.dragging.current && draft[0] !== undefined) {
    if (tool === "retangulo") ctx.setDraft([draft[0], vertex]);
    else if (!sameScreen(draft[draft.length - 1], vertex)) append(ctx, tool, vertex);
  }
}

function pointerUp(ctx: Ctx, event: PointerEvent<HTMLDivElement>): void {
  releasePointer(ctx);
  const { tool, draft } = ctx;
  if (ctx.blocked || tool === null || tool === "poligono" || !ctx.dragging.current) return;
  const first = draft[0];
  if (tool === "retangulo" && first !== undefined) commit(ctx, tool, [first, localVertex(ctx, event)]);
  else if (tool === "brush") commit(ctx, tool, draft);
}

// ---------------------------------------------------------------- teclado

function moveLast(ctx: Ctx, tool: SelectionTool, dx: number, dy: number): void {
  const last = ctx.draft[ctx.draft.length - 1];
  const [bx, by] = last?.screen ?? ctx.cursor ?? [surfaceBox(ctx).width / 2, surfaceBox(ctx).height / 2];
  const vertex = vertexAt(ctx, bx + dx, by + dy);
  ctx.setCursor(vertex.screen);
  if (last === undefined) return;
  if (tool === "brush") append(ctx, tool, vertex);
  else ctx.setDraft([...ctx.draft.slice(0, -1), vertex]);
}

function confirmKey(ctx: Ctx, tool: SelectionTool, key: string): void {
  const [cx, cy] = ctx.cursor ?? [surfaceBox(ctx).width / 2, surfaceBox(ctx).height / 2];
  const here = vertexAt(ctx, cx, cy);
  ctx.setCursor(here.screen);
  if (tool === "poligono") {
    if (key === " ") append(ctx, tool, here);
    else if (ctx.draft.length > 0) closePolygon(ctx);
  } else if (ctx.draft.length === 0) {
    ctx.setDraft(tool === "retangulo" ? [here, here] : [here]);
  } else {
    commit(ctx, tool, ctx.draft);
  }
}

function arrowDelta(key: string, step: number): readonly [number, number] | undefined {
  const deltas: Record<string, readonly [number, number]> = {
    ArrowLeft: [-step, 0], ArrowRight: [step, 0], ArrowUp: [0, -step], ArrowDown: [0, step],
  };
  return deltas[key];
}

function escapeKey(ctx: Ctx, event: KeyboardEvent<HTMLDivElement>): void {
  if (ctx.tool === null) return;
  event.preventDefault();
  cancel(ctx);
  ctx.setTool(null);
}

function keyDown(ctx: Ctx, event: KeyboardEvent<HTMLDivElement>): void {
  if (event.key === "Escape") {
    escapeKey(ctx, event);
    return;
  }
  const { tool } = ctx;
  if (ctx.blocked || tool === null || event.target !== ctx.surface.current) return;
  const arrow = arrowDelta(event.key, event.shiftKey ? 1 : KEY_STEP);
  if (arrow !== undefined) {
    event.preventDefault();
    moveLast(ctx, tool, arrow[0], arrow[1]);
  } else if (event.key === "Enter" || event.key === " ") {
    event.preventDefault();
    confirmKey(ctx, tool, event.key);
  }
}

// ---------------------------------------------------------------- visual

function toScreen(ctx: Ctx, vertex: Vertex): Screen {
  const projected = ctx.map?.project?.([...vertex.lngLat]);
  // Prévia sempre derivada da coordenada de mapa; sem project, usa o ponto de tela original.
  return projected !== undefined && Number.isFinite(projected.x) && Number.isFinite(projected.y)
    ? [projected.x, projected.y] : vertex.screen;
}

function patchBox(ctx: Ctx): { x: number; y: number; width: number; height: number } | null {
  const { patch, map } = ctx;
  if (patch === undefined || map?.project === undefined) return null;
  const a = map.project([patch.west, patch.north]);
  const b = map.project([patch.east, patch.south]);
  return { x: Math.min(a.x, b.x), y: Math.min(a.y, b.y), width: Math.abs(b.x - a.x), height: Math.abs(b.y - a.y) };
}

function Shape({ ctx, kind, vertices, radius, preview }: {
  readonly ctx: Ctx; readonly kind: SelectionTool; readonly vertices: readonly Vertex[];
  readonly radius: number; readonly preview: boolean;
}) {
  if (vertices.length === 0) return null;
  const screens = vertices.map((v) => toScreen(ctx, v));
  const points = screens.map((s) => s.join(",")).join(" ");
  const dash = preview ? "6 4" : undefined;
  if (kind === "brush") {
    return (
      <g data-preview={preview}>
        <polyline points={points} fill="none" stroke="var(--sel-allowed-soft)" strokeWidth={2 * radius * ctx.scale}
          strokeLinecap="round" strokeLinejoin="round" />
        <polyline points={points} fill="none" stroke="var(--sel-allowed)" strokeWidth={2} strokeDasharray={dash} />
      </g>
    );
  }
  const common = { fill: "var(--sel-allowed-soft)", stroke: "var(--sel-allowed)", strokeWidth: preview ? 2 : 4, strokeDasharray: dash };
  const [a, b] = screens;
  if (kind === "retangulo" && a !== undefined && b !== undefined) {
    return <rect data-preview={preview} x={Math.min(a[0], b[0])} y={Math.min(a[1], b[1])}
      width={Math.abs(a[0] - b[0])} height={Math.abs(a[1] - b[1])} {...common} />;
  }
  return <polygon data-preview={preview} points={points} {...common} />;
}

function Preview({ ctx, clipId }: { readonly ctx: Ctx; readonly clipId: string }) {
  const box = patchBox(ctx);
  const { tool, confirmed, draft, hover } = ctx;
  const live = tool === "poligono" && hover !== null ? [...draft, hover] : draft;
  return (
    <svg className="geo-selection__svg" aria-hidden="true" focusable="false">
      {box !== null && <defs><clipPath id={clipId}><rect {...box} /></clipPath></defs>}
      <g clipPath={box !== null ? `url(#${clipId})` : undefined}>
        {confirmed !== null && <Shape ctx={ctx} kind={confirmed.tool} vertices={confirmed.vertices} radius={confirmed.radius} preview={false} />}
        {tool !== null && <Shape ctx={ctx} kind={tool} vertices={live} radius={ctx.radius} preview />}
      </g>
    </svg>
  );
}

function Toolbar({ ctx }: { readonly ctx: Ctx }) {
  const { blocked } = ctx;
  const select = (next: SelectionTool) => {
    if (blocked) return;
    cancel(ctx, `Ferramenta ${TOOLS.find((t) => t.id === next)?.label ?? ""} selecionada.`);
    ctx.setTool(ctx.tool === next ? null : next);
  };
  const changeRadius = (raw: string) => {
    const value = Number(raw);
    if (!blocked && Number.isInteger(value)) ctx.setRadius(Math.min(MAX_BRUSH_RADIUS, Math.max(MIN_BRUSH_RADIUS, value)));
  };
  return (
    <div className="geo-selection__bar" role="radiogroup" aria-label="Ferramentas de seleção" aria-disabled={blocked}>
      {TOOLS.map(({ id, label }) => (
        <button key={id} type="button" className="geo-selection__tool" aria-pressed={ctx.tool === id}
          aria-disabled={blocked} onClick={() => { select(id); }}>{label}</button>
      ))}
      <label className="geo-selection__radius">
        <span>Raio do brush (px)</span>
        <input type="number" inputMode="numeric" min={MIN_BRUSH_RADIUS} max={MAX_BRUSH_RADIUS} step={1}
          value={ctx.radius} aria-disabled={blocked} readOnly={blocked}
          onChange={(event) => { changeRadius(event.target.value); }} />
      </label>
    </div>
  );
}

function selectionHelp(tool: SelectionTool | null, confirmed: Confirmed | null): string {
  return TOOLS.find((t) => t.id === tool)?.help ?? (confirmed === null
    ? "Escolha uma ferramenta para desenhar a seleção."
    : "Seleção confirmada. Clique numa ferramenta para desenhar de novo.");
}

function Legend({ ctx, id }: { readonly ctx: Ctx; readonly id: string }) {
  const { notice, blocked, tool, draft, confirmed } = ctx;
  const info = notice.kind === "error" ? "" : notice.text || (blocked ? "Ferramentas de seleção desativadas." : "");
  const count = draft.length > 0 && tool !== null ? describe(tool, draft.length, ctx.radius) : "";
  return (
    <div className="geo-selection__legend">
      <p id={id}>{blocked ? "Ferramentas bloqueadas." : selectionHelp(tool, confirmed)}</p>
      <p aria-live="polite" data-testid="selection-legend">{[info, count].filter(Boolean).join(" ")}</p>
      {notice.kind === "error" && (
        <p role="alert" className="geo-selection__error" data-testid="selection-error">Erro: {notice.text}</p>
      )}
    </div>
  );
}

export function SelectionTools(props: SelectionToolsProps) {
  const uid = useId();
  const ctx = useCtx(props);
  const { blocked, tool } = ctx;
  const active = tool !== null && !blocked;
  const state = blocked ? "blocked" : ctx.notice.kind === "error" ? "error" : "allowed";
  return (
    <div className="geo-selection" data-state={state} data-testid="selection-tools"
      onKeyDown={(event) => { keyDown(ctx, event); }}>
      <style>{CSS}</style>
      <Toolbar ctx={ctx} />
      <div ref={ctx.surface} className="geo-selection__surface" tabIndex={active ? 0 : -1}
        role="group" aria-label="Área de seleção" aria-describedby={`${uid}-help`} aria-disabled={blocked}
        data-active={active} data-testid="selection-surface"
        onPointerDown={(event) => { pointerDown(ctx, event); }} onPointerMove={(event) => { pointerMove(ctx, event); }}
        onPointerUp={(event) => { pointerUp(ctx, event); }} onPointerCancel={() => { cancel(ctx); }}
        onDoubleClick={() => { if (tool === "poligono" && !blocked) closePolygon(ctx); }}>
        <Preview ctx={ctx} clipId={`${uid}-clip`} />
      </div>
      <Legend ctx={ctx} id={`${uid}-help`} />
    </div>
  );
}
