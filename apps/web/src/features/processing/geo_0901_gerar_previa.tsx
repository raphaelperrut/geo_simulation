"use client";

import { useId, useRef, useState } from "react";
import { MAX_ZOOM, type ReadyArea } from "../editing/geo_0701_cache_aoi_painel";
import { MAX_BRUSH_RADIUS, MIN_BRUSH_RADIUS, type LngLat, type SelectionOutput } from "../editing/geo_0701_brush_poligono_e_retangulo";
import { MAX_PLAN_STEPS, MAX_SMOOTH_RADIUS, MIN_SMOOTH_RADIUS, type EditPlan, type EditStep } from "../editing/geo_0703_editor_de_mascara";
import { isProjectId } from "../projects/geo_0901_projeto_ativo";
import { JobProgressPanel, jobUrl, type JobView } from "./geo_0904_progresso_em_tempo_real";

interface PreviewPanelProps {
  readonly projectId?: string | undefined;
  readonly sourceId?: string | undefined;
  readonly area?: ReadyArea | undefined;
  readonly plan: EditPlan;
  /** GEO-1203: ids opacos do prepare_preview concluído (patch -> base, mask -> máscara); undefined ao reiniciar. */
  readonly onInputsReady?: ((inputs: QuickEditInputIds | undefined) => void) | undefined;
}

export interface QuickEditInputIds {
  readonly baseId: string;
  readonly maskId: string;
}

const INVALID_PREVIEW = "Confira a seleção, a área e os passos do plano.";
const GENERIC_FAILURE = "Não foi possível concluir a prévia. Tente novamente.";
const HTTP_ERRORS = new Map([
  [401, "Sua sessão expirou. Entre novamente."],
  [404, "Projeto ou área não encontrado. Prepare a área novamente."],
  [413, "A seleção é grande demais. Reduza a área ou o plano."],
  [422, INVALID_PREVIEW],
  [503, "Serviço de prévia indisponível. Tente novamente em instantes."],
]);
const JOB_ERRORS = new Map([
  ["SOURCE_POLICY_DENIED", "A política da fonte não permite gerar esta prévia."],
  ["AOI_CACHE_INCOMPLETE", "A área está incompleta no cache. Pré-carregue a área novamente."],
  ["AOI_TOO_LARGE", "A área é grande demais. Reduza a área ou o zoom."],
  ["EMPTY_SELECTION_MASK", "O plano deixou a máscara vazia. Revise os passos da seleção."],
  ["CACHE_UNREADABLE", "Não foi possível ler a área em cache. Pré-carregue a área novamente."],
  ["ARTIFACT_STORAGE_FAILED", "Não foi possível salvar os arquivos da prévia. Tente novamente."],
  ["PREVIEW_NOT_CONFIGURED", "A geração de prévias está indisponível neste ambiente."],
  ["INVALID_JOB", "Os dados da prévia são inválidos. Revise a área e o plano."],
]);

function roundedRadius(value: number, min: number, max: number): number {
  const radius = Math.round(value);
  if (!Number.isInteger(radius) || radius < min || radius > max) throw new Error(INVALID_PREVIEW);
  return radius;
}

function point([lng, lat]: LngLat): LngLat {
  if (!Number.isFinite(lng) || !Number.isFinite(lat)) throw new Error(INVALID_PREVIEW);
  return [lng, lat];
}

function serializeSelection(selection: SelectionOutput): SelectionOutput {
  switch (selection.tipo) {
    case "retangulo": {
      const [first, second] = selection.vertices;
      return { tipo: "retangulo", vertices: [point(first), point(second)] };
    }
    case "poligono":
      return { tipo: "poligono", vertices: selection.vertices.map(point) };
    case "brush":
      return {
        tipo: "brush", pontos: selection.pontos.map(point),
        raio: roundedRadius(selection.raio, MIN_BRUSH_RADIUS, MAX_BRUSH_RADIUS),
      };
    default:
      throw new Error(INVALID_PREVIEW);
  }
}

function serializeStep(step: EditStep): EditStep {
  switch (step.operation) {
    case "add_selection":
    case "remove_selection":
      return { operation: step.operation, selection: serializeSelection(step.selection) };
    case "smooth":
      return { operation: "smooth", radius: roundedRadius(step.radius, MIN_SMOOTH_RADIUS, MAX_SMOOTH_RADIUS) };
    case "invert":
    case "clear":
      return { operation: step.operation };
    default:
      throw new Error(INVALID_PREVIEW);
  }
}

function serializePreview(sourceId: string, area: ReadyArea, plan: EditPlan): string {
  const { bbox, zoom } = area;
  const [west, south, east, north] = bbox;
  if (sourceId.length > 128 || ![west, south, east, north].every(Number.isFinite) ||
      west >= east || south >= north || !Number.isInteger(zoom) || zoom < 0 || zoom > MAX_ZOOM ||
      plan.steps.length > MAX_PLAN_STEPS) {
    throw new Error(INVALID_PREVIEW);
  }
  return JSON.stringify({
    source_id: sourceId,
    bbox: [west, south, east, north],
    zoom,
    edit_plan: { steps: plan.steps.map(serializeStep) },
  });
}

type Submission = { readonly jobId: string } | { readonly error: string };

async function submitPreview(projectId: string, body: string): Promise<Submission> {
  let response: Response;
  try {
    response = await fetch(`/api/v1/projects/${encodeURIComponent(projectId)}/previews`, {
      method: "POST",
      headers: { "Content-Type": "application/json", "Idempotency-Key": crypto.randomUUID() },
      body,
    });
  } catch {
    console.warn("Falha de conexão ao iniciar a prévia.");
    return { error: "Sem conexão para gerar a prévia. Verifique sua internet." };
  }

  if (response.status !== 202) {
    console.warn("Falha HTTP ao iniciar a prévia.", response.status);
    return { error: HTTP_ERRORS.get(response.status) ?? GENERIC_FAILURE };
  }
  const accepted = (await response.json().catch(() => undefined)) as { readonly job_id?: unknown } | undefined;
  if (!isProjectId(accepted?.job_id)) return { error: GENERIC_FAILURE };
  return { jobId: accepted.job_id };
}

const CSS = `
.geo-preview{display:grid;gap:var(--geo-gap,1rem);min-width:0;padding:var(--geo-gap,1rem);overflow-wrap:anywhere;
color:var(--geo-fg,#14202B);background:var(--geo-surface,#FFFFFF);border:1px solid var(--geo-border,#D5DCE4);border-radius:var(--geo-radius,0.5rem)}
.geo-preview h2,.geo-preview p,.geo-preview figure{margin:0}
.geo-preview h2{font-size:1.1rem}
.geo-preview__controls,.geo-preview__downloads{display:flex;flex-wrap:wrap;align-items:center;gap:calc(var(--geo-gap,1rem) / 2);min-width:0}
.geo-preview__controls button,.geo-preview__downloads a{display:inline-flex;align-items:center;justify-content:center;min-width:var(--geo-touch,2.75rem);
min-height:var(--geo-touch,2.75rem);max-width:100%;box-sizing:border-box;padding:0 calc(var(--geo-gap,1rem) / 2);font:inherit}
.geo-preview__controls button{color:inherit;background:inherit;border:2px solid var(--geo-muted,#566372);border-radius:var(--geo-radius,0.5rem);cursor:pointer}
.geo-preview__controls button[aria-disabled=true]{color:var(--geo-muted,#566372);border-style:dashed;cursor:not-allowed}
.geo-preview__downloads a{color:var(--geo-accent-text,#2358BD)}
.geo-preview__retention{color:var(--geo-muted,#566372)}
.geo-preview :is(button,a):focus-visible{outline:3px solid var(--geo-focus,#4C8DFF);outline-offset:2px}
.geo-preview img{display:block;max-width:100%;height:auto}
.geo-preview__error{color:var(--geo-error,#A11D1D)}
`;

function PreviewArtifacts({ base }: { readonly base: string }) {
  return (
    <>
      <figure>
        <img src={`${base}/overlay`} alt="Prévia da máscara de edição sobre a imagem da área" />
        <figcaption>Sobreposição da máscara na área preparada</figcaption>
      </figure>
      <div className="geo-preview__downloads">
        <a href={`${base}/mask`} download aria-label="Baixar máscara PNG">Máscara PNG</a>
        <a href={`${base}/output`} download aria-label="Baixar GeoTIFF da máscara">GeoTIFF</a>
        <p className="geo-preview__retention">Prévias expiram em 15 dias.</p>
      </div>
    </>
  );
}

interface PreviewRequest {
  readonly projectId: string;
  readonly sourceId: string;
  readonly area: ReadyArea;
  readonly plan: EditPlan;
}

function previewRequest({ projectId, sourceId, area, plan }: PreviewPanelProps): PreviewRequest | { readonly reason: string } {
  if (!isProjectId(projectId) || area === undefined) return { reason: "Prepare a área primeiro" };
  if (!sourceId) return { reason: "Desenhe uma seleção" };
  if (plan.steps.length === 0) return { reason: "Adicione um passo ao plano" };
  return { projectId, sourceId, area, plan };
}

async function createPreview({ projectId, sourceId, area, plan }: PreviewRequest): Promise<Submission> {
  let body: string;
  try {
    body = serializePreview(sourceId, area, plan);
  } catch {
    return { error: INVALID_PREVIEW };
  }
  return submitPreview(projectId, body);
}

interface PreviewRun {
  readonly projectId: string;
  readonly result: Submission;
}

function usePreviewSubmission(request: ReturnType<typeof previewRequest>, onReset?: () => void) {
  const creating = useRef(false);
  const [busy, setBusy] = useState(false);
  const [run, setRun] = useState<PreviewRun>();

  async function generate() {
    if (creating.current || "reason" in request) return;
    creating.current = true;
    setBusy(true);
    setRun(undefined);
    onReset?.();
    try {
      const result = await createPreview(request);
      setRun({ projectId: request.projectId, result });
    } finally {
      creating.current = false;
      setBusy(false);
    }
  }

  return { busy, run, generate };
}

function quickEditInputs(view: JobView): QuickEditInputIds | undefined {
  const idOf = (role: string) => view.artifacts?.find((item) => item.role === role)?.artifact_id;
  const baseId = idOf("patch");
  const maskId = idOf("mask");
  return baseId === undefined || maskId === undefined ? undefined : { baseId, maskId };
}

interface PreviewJobProps {
  readonly projectId: string;
  readonly jobId: string;
  readonly onInputsReady?: PreviewPanelProps["onInputsReady"];
}

function PreviewJob({ projectId, jobId, onInputsReady }: PreviewJobProps) {
  const [view, setView] = useState<JobView>();

  function updateView(next: JobView) {
    if (next.lifecycle === "failed") console.warn("O processamento da prévia falhou.");
    if (next.lifecycle === "completed") onInputsReady?.(quickEditInputs(next));
    setView(next);
  }

  return (
    <>
      <JobProgressPanel projectId={projectId} jobId={jobId} onLifecycleChange={updateView} showServerDetails={false} />
      {view?.lifecycle === "failed" && (
        <p className="geo-preview__error" role="alert">{JOB_ERRORS.get(view.error_code ?? "") ?? GENERIC_FAILURE}</p>
      )}
      {view?.lifecycle === "completed" &&
        <PreviewArtifacts base={`${jobUrl(projectId, jobId)}/artifacts`} />}
    </>
  );
}

function PreviewResult({ projectId, result, onInputsReady }: PreviewRun & Pick<PreviewJobProps, "onInputsReady">) {
  if ("error" in result) return <p className="geo-preview__error" role="alert">{result.error}</p>;
  return <PreviewJob key={result.jobId} projectId={projectId} jobId={result.jobId} onInputsReady={onInputsReady} />;
}

export function PreviewPanel(props: PreviewPanelProps) {
  const id = useId();
  const request = previewRequest(props);
  const { busy, run, generate } = usePreviewSubmission(request, () => { props.onInputsReady?.(undefined); });
  const reason = "reason" in request ? request.reason : undefined;
  const unavailable = busy || reason !== undefined;
  const current = run?.projectId === props.projectId ? run : undefined;

  return (
    <section className="geo-preview" aria-labelledby={`${id}-title`}>
      <style>{CSS}</style>
      <h2 id={`${id}-title`}>Prévia da edição</h2>
      <div className="geo-preview__controls">
        <button type="button" aria-disabled={unavailable} aria-busy={busy}
          aria-describedby={unavailable ? `${id}-status` : undefined}
          onClick={() => { void generate(); }}>
          {busy ? "Gerando…" : "Gerar prévia"}
        </button>
        <p id={`${id}-status`} role="status" aria-live="polite">
          {busy ? "Enviando o plano de edição." : reason}
        </p>
      </div>
      {current && <PreviewResult projectId={current.projectId} result={current.result} onInputsReady={props.onInputsReady} />}
    </section>
  );
}
