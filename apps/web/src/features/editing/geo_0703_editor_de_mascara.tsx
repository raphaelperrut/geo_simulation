"use client";

import { useEffect, useId, useRef, useState } from "react";
import type { LngLat, PatchBounds, SelectionOutput } from "./geo_0701_brush_poligono_e_retangulo";

// GEO-0703 (parte web): editor de máscara. Monta uma lista ordenada de passos (EditPlan serializável)
// a partir das seleções do SelectionTools (0701). Sem rede e sem API: a máscara oficial é a do Python.
// A prévia em canvas 2D é APROXIMADA; "Suavizar" nunca é desenhado (é aplicado só no servidor).
// Limitação: sem patch real, a prévia usa o patch padrão (256×256 px) ajustado à caixa dos passos.

export const MAX_PLAN_STEPS = 256;
export const MIN_SMOOTH_RADIUS = 1;
export const MAX_SMOOTH_RADIUS = 32;
export const DEFAULT_PATCH_SIZE_PX = 256;
export const RADIUS_HINT = "Raio de 1 a 32 pixels";

export type EditStep =
  | { readonly operation: "add_selection"; readonly selection: SelectionOutput }
  | { readonly operation: "remove_selection"; readonly selection: SelectionOutput }
  | { readonly operation: "smooth"; readonly radius: number }
  | { readonly operation: "invert" }
  | { readonly operation: "clear" };

/** Plano serializável (JSON puro), na ordem de execução. */
export interface EditPlan { readonly steps: readonly EditStep[] }
export type MaskMode = "add" | "remove";

export interface MaskEditorProps {
  /** Última seleção confirmada no SelectionTools; cada novo objeto vira um passo conforme o modo. */
  readonly selection?: SelectionOutput | undefined;
  /** Limites do patch para a prévia; sem ele, ajusta à caixa dos passos. */
  readonly patch?: PatchBounds | undefined;
  readonly onPlanChange?: ((plan: EditPlan) => void) | undefined;
}

interface Item { readonly key: number; readonly step: EditStep }
interface Message { readonly kind: "info" | "warning"; readonly text: string }

export function parseSmoothRadius(raw: string): number | undefined {
  if (!/^\d+$/.test(raw.trim())) return undefined;
  const value = Number(raw);
  return value >= MIN_SMOOTH_RADIUS && value <= MAX_SMOOTH_RADIUS ? value : undefined;
}

const SHAPE_NAME = { retangulo: "retângulo", poligono: "polígono", brush: "brush" } as const;

function selectionText(selection: SelectionOutput): string {
  const size = selection.tipo === "brush" ? `${String(selection.pontos.length)} ponto(s), raio ${String(selection.raio)}` : `${String(selection.vertices.length)} vértice(s)`;
  return `${SHAPE_NAME[selection.tipo]} (${size})`;
}

export function stepLabel(step: EditStep): string {
  switch (step.operation) {
    case "add_selection": return `⊕ Adicionar ${selectionText(step.selection)}`;
    case "remove_selection": return `⊖ Remover ${selectionText(step.selection)}`;
    case "smooth": return `Suavizar raio ${String(step.radius)} — aplicado no servidor`;
    case "invert": return "Inverter";
    case "clear": return "Limpar";
  }
}

// ---------------------------------------------------------------- prévia (canvas 2D, aproximada)

const GREEN = "#1A7F37";
const RED = "#B42318";
type Paint = string | CanvasPattern;
interface Frame { readonly west: number; readonly north: number; readonly scale: number; readonly dx: number; readonly dy: number }

function pointsOf(selection: SelectionOutput): readonly LngLat[] {
  return selection.tipo === "brush" ? selection.pontos : selection.vertices;
}

function pointsBox(items: readonly Item[]): PatchBounds | undefined {
  let box: { west: number; east: number; south: number; north: number } | undefined;
  for (const { step } of items) {
    if (step.operation !== "add_selection" && step.operation !== "remove_selection") continue;
    for (const [lng, lat] of pointsOf(step.selection)) {
      box ??= { west: lng, east: lng, south: lat, north: lat };
      box.west = lng < box.west ? lng : box.west;
      box.east = lng > box.east ? lng : box.east;
      box.south = lat < box.south ? lat : box.south;
      box.north = lat > box.north ? lat : box.north;
    }
  }
  return box;
}

function frameFor(items: readonly Item[], patch: PatchBounds | undefined, size: number): Frame {
  const box = patch ?? pointsBox(items) ?? { west: 0, east: 1, south: 0, north: 1 };
  const spanX = Math.max(box.east - box.west, 1e-6);
  const spanY = Math.max(box.north - box.south, 1e-6);
  const scale = (patch === undefined ? 0.8 : 1) * size / Math.max(spanX, spanY);
  return { west: box.west, north: box.north, scale, dx: (size - spanX * scale) / 2, dy: (size - spanY * scale) / 2 };
}

function trace(ctx: CanvasRenderingContext2D, selection: SelectionOutput, frame: Frame): void {
  const mapped = pointsOf(selection).map(([lng, lat]) => [frame.dx + (lng - frame.west) * frame.scale, frame.dy + (frame.north - lat) * frame.scale] as const);
  ctx.beginPath();
  if (selection.tipo === "retangulo") {
    const [a, b] = mapped;
    if (a !== undefined && b !== undefined) ctx.rect(Math.min(a[0], b[0]), Math.min(a[1], b[1]), Math.abs(a[0] - b[0]), Math.abs(a[1] - b[1]));
    return;
  }
  mapped.forEach(([x, y], index) => { if (index === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y); });
  if (selection.tipo === "poligono") ctx.closePath();
}

function paint(ctx: CanvasRenderingContext2D, selection: SelectionOutput, frame: Frame, style: Paint): void {
  trace(ctx, selection, frame);
  if (selection.tipo === "brush") {
    ctx.lineWidth = 2 * selection.raio;
    ctx.lineCap = "round";
    ctx.lineJoin = "round";
    ctx.strokeStyle = style;
    ctx.stroke();
  } else {
    ctx.fillStyle = style;
    ctx.fill();
  }
}

function hatch(ctx: CanvasRenderingContext2D): Paint {
  const tile = document.createElement("canvas");
  tile.width = 8;
  tile.height = 8;
  const tileCtx = tile.getContext("2d");
  if (tileCtx === null) return RED;
  tileCtx.strokeStyle = RED;
  tileCtx.lineWidth = 2;
  tileCtx.beginPath();
  tileCtx.moveTo(0, 8);
  tileCtx.lineTo(8, 0);
  tileCtx.stroke();
  return ctx.createPattern(tile, "repeat") ?? RED;
}

/** Desenha a prévia aproximada. Passos "smooth" são ignorados de propósito. */
export function drawPreview(ctx: CanvasRenderingContext2D, items: readonly Item[], patch: PatchBounds | undefined, size: number): void {
  const frame = frameFor(items, patch, size);
  ctx.clearRect(0, 0, size, size);
  for (const { step } of items) {
    ctx.globalCompositeOperation = "source-over";
    if (step.operation === "add_selection") {
      paint(ctx, step.selection, frame, GREEN);
    } else if (step.operation === "remove_selection") {
      ctx.globalCompositeOperation = "destination-out";
      paint(ctx, step.selection, frame, "#000000");
      ctx.globalCompositeOperation = "source-over";
      paint(ctx, step.selection, frame, hatch(ctx));
    } else if (step.operation === "invert") {
      ctx.globalCompositeOperation = "xor";
      ctx.fillStyle = GREEN;
      ctx.fillRect(0, 0, size, size);
    } else if (step.operation === "clear") {
      ctx.clearRect(0, 0, size, size);
    }
  }
  ctx.globalCompositeOperation = "source-over";
}

const CSS = `
.geo-mask{--mk-fg:var(--geo-fg,#14202B);--mk-surface:var(--geo-surface,#FFFFFF);--mk-border:var(--geo-border,#D5DCE4);--mk-muted:var(--geo-muted,#566372);
--mk-accent:var(--geo-accent-text,#2358BD);--mk-accent-soft:var(--geo-accent-soft,rgba(47,111,235,0.14));--mk-error:var(--geo-error,#A11D1D);--mk-focus:var(--geo-focus,#4C8DFF);
--mk-touch:var(--geo-touch,2.75rem);--mk-gap:var(--geo-gap,1rem);--mk-radius:var(--geo-radius,0.5rem);
display:flex;flex-direction:column;gap:var(--mk-gap);min-width:0;color:var(--mk-fg);background:var(--mk-surface);border:1px solid var(--mk-border);border-radius:var(--mk-radius);padding:var(--mk-gap)}
.geo-mask h2{margin:0;font-size:1.1rem}
.geo-mask__row{display:flex;flex-wrap:wrap;align-items:center;gap:calc(var(--mk-gap) / 2);min-width:0}
.geo-mask button,.geo-mask input{min-height:var(--mk-touch);min-width:var(--mk-touch);font:inherit;color:var(--mk-fg);background:var(--mk-surface);border:2px solid var(--mk-muted);border-radius:var(--mk-radius);padding:0 var(--mk-gap);cursor:pointer;overflow-wrap:anywhere}
.geo-mask button[aria-pressed="true"]{background:var(--mk-accent-soft);border-color:var(--mk-accent);color:var(--mk-accent);font-weight:700;text-decoration:underline}
.geo-mask button:disabled{cursor:not-allowed;opacity:0.7;border-style:dashed}
.geo-mask input{width:5rem;cursor:text}
.geo-mask input[aria-invalid="true"]{border-color:var(--mk-error);border-style:double;border-width:4px}
.geo-mask button:focus-visible,.geo-mask input:focus-visible{outline:3px solid var(--mk-focus);outline-offset:2px}
.geo-mask__field{display:flex;flex-wrap:wrap;align-items:center;gap:calc(var(--mk-gap) / 2);min-width:0}
.geo-mask__error{margin:0;color:var(--mk-error);font-weight:700;border-left:4px solid var(--mk-error);padding-left:calc(var(--mk-gap) / 2);overflow-wrap:anywhere}
.geo-mask__seal{display:inline-block;align-self:flex-start;margin:0;padding:calc(var(--mk-gap) / 4) calc(var(--mk-gap) / 2);border:2px dashed var(--mk-muted);border-radius:var(--mk-radius);font-weight:700}
.geo-mask__note,.geo-mask__status{margin:0;overflow-wrap:anywhere;color:var(--mk-muted)}
.geo-mask__status[data-kind="warning"]{color:var(--mk-error);font-weight:700}
.geo-mask__canvas{width:100%;max-width:16rem;aspect-ratio:1;background:#FFFFFF;border:2px solid var(--mk-muted);border-radius:var(--mk-radius)}
.geo-mask ol{margin:0;padding-left:1.5rem;display:flex;flex-direction:column;gap:calc(var(--mk-gap) / 2);min-width:0}
.geo-mask li{display:flex;flex-wrap:wrap;align-items:center;gap:calc(var(--mk-gap) / 2);min-width:0;overflow-wrap:anywhere}
.geo-mask__empty{margin:0;color:var(--mk-muted)}
`;

// ---------------------------------------------------------------- componente

function usePlanState(selection: SelectionOutput | undefined, mode: MaskMode) {
  const [items, setItems] = useState<readonly Item[]>([]);
  const [message, setMessage] = useState<Message>({ kind: "info", text: "" });
  const push = (step: EditStep): void => {
    if (items.length >= MAX_PLAN_STEPS) {
      setMessage({ kind: "warning", text: `Limite de ${String(MAX_PLAN_STEPS)} passos atingido: passo rejeitado.` });
      return;
    }
    const n = items.length + 1;
    setItems([...items, { key: (items[items.length - 1]?.key ?? 0) + 1, step }]);
    setMessage({ kind: "info", text: `Passo ${String(n)} de ${String(MAX_PLAN_STEPS)} adicionado: ${stepLabel(step)}.` });
  };
  const removeAt = (index: number): void => {
    const next = items.filter((item) => item.key !== items[index]?.key);
    setItems(next);
    setMessage({ kind: "info", text: `Passo ${String(index + 1)} removido. Total: ${String(next.length)} de ${String(MAX_PLAN_STEPS)}.` });
  };
  // Cada novo objeto de seleção vira um passo no modo vigente (padrão "derivar no render", sem effect).
  const [seen, setSeen] = useState<SelectionOutput | undefined>(undefined);
  if (selection !== undefined && selection !== seen) {
    setSeen(selection);
    push({ operation: mode === "add" ? "add_selection" : "remove_selection", selection });
  }
  return { items, message, push, removeAt };
}

function PreviewCanvas({ items, patch }: { readonly items: readonly Item[]; readonly patch: PatchBounds | undefined }) {
  const ref = useRef<HTMLCanvasElement>(null);
  useEffect(() => {
    const ctx = ref.current?.getContext("2d");
    if (ctx !== null && ctx !== undefined) drawPreview(ctx, items, patch, DEFAULT_PATCH_SIZE_PX);
  }, [items, patch]);
  return (
    <canvas ref={ref} className="geo-mask__canvas" width={DEFAULT_PATCH_SIZE_PX} height={DEFAULT_PATCH_SIZE_PX} role="img"
      aria-label={`Prévia aproximada da máscara com ${String(items.length)} passo(s). Suavizar não aparece na prévia.`} data-testid="mask-preview" />
  );
}

function RadiusField({ uid, text, onText, disabled, onSmooth }: {
  readonly uid: string; readonly text: string; readonly onText: (text: string) => void;
  readonly disabled: boolean; readonly onSmooth: () => void;
}) {
  const invalid = parseSmoothRadius(text) === undefined;
  return (
    <>
      <div className="geo-mask__field">
        <label htmlFor={`${uid}-raio`}>Raio da suavização (px)</label>
        <input id={`${uid}-raio`} type="text" inputMode="numeric" value={text} aria-invalid={invalid}
          aria-describedby={invalid ? `${uid}-raio-erro` : undefined} onChange={(event) => { onText(event.target.value); }} />
        <button type="button" disabled={invalid || disabled} onClick={onSmooth}>Suavizar</button>
      </div>
      {invalid && <p id={`${uid}-raio-erro`} role="alert" className="geo-mask__error">{RADIUS_HINT}</p>}
    </>
  );
}

export function MaskEditor({ selection, patch, onPlanChange }: MaskEditorProps) {
  const uid = useId();
  const [mode, setMode] = useState<MaskMode>("add");
  const [radiusText, setRadiusText] = useState("2");
  const { items, message, push, removeAt } = usePlanState(selection, mode);
  const radius = parseSmoothRadius(radiusText);
  const empty = items.length === 0;
  const first = useRef(true);
  useEffect(() => {
    if (first.current) {
      first.current = false;
      return;
    }
    onPlanChange?.({ steps: items.map(({ step }) => step) });
  }, [items, onPlanChange]);
  return (
    <section className="geo-mask" aria-label="Editor de máscara" data-testid="mask-editor">
      <style>{CSS}</style>
      <h2>Editor de máscara</h2>
      <div className="geo-mask__row" role="group" aria-label="Modo da seleção">
        <button type="button" aria-pressed={mode === "add"} onClick={() => { setMode("add"); }}>⊕ Adicionar</button>
        <button type="button" aria-pressed={mode === "remove"} onClick={() => { setMode("remove"); }}>⊖ Remover</button>
      </div>
      <p className="geo-mask__note">Modo atual: {mode === "add" ? "adicionar" : "remover"}. Cada seleção desenhada vira um passo.</p>
      <RadiusField uid={uid} text={radiusText} onText={setRadiusText} disabled={empty}
        onSmooth={() => { if (radius !== undefined) push({ operation: "smooth", radius }); }} />
      <div className="geo-mask__row">
        <button type="button" disabled={empty} onClick={() => { push({ operation: "invert" }); }}>Inverter</button>
        <button type="button" disabled={empty} onClick={() => { push({ operation: "clear" }); }}>Limpar</button>
      </div>
      <p className="geo-mask__status" data-kind={message.kind} role="status" aria-live="polite" data-testid="mask-status">{message.text}</p>
      <p className="geo-mask__seal" data-testid="mask-seal">Prévia aproximada</p>
      <p className="geo-mask__note" data-testid="mask-note">Máscara oficial definida no servidor. Suavizar não é desenhado na prévia.</p>
      <PreviewCanvas items={items} patch={patch} />
      {empty ? <p className="geo-mask__empty">Nenhum passo ainda.</p> : (
        <ol aria-label="Passos do plano de edição" data-testid="mask-steps">
          {items.map(({ key, step }, index) => (
            <li key={key}>
              <span>{stepLabel(step)}</span>
              <button type="button" onClick={() => { removeAt(index); }}>Remover passo {index + 1}</button>
            </li>
          ))}
        </ol>
      )}
    </section>
  );
}
