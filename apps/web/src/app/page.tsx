"use client";

import { useEffect, useRef, useState, type SubmitEvent } from "react";
import { parseSatelliteUrl } from "../features/catalog/geo_0303_adicionar_google_satellite_como_camada_padrao";
import { ResponsibilityEditor } from "../features/catalog/geo_0401_modal_de_responsabilidade";
import { CustomTileForm, type CustomTileSource } from "../features/catalog/geo_0304_adicionar_wms_wmts_xyz_customizado";
import { AppShell } from "../features/platform/geo_0301_criar_app_web";
import { MaskEditor, type EditPlan } from "../features/editing/geo_0703_editor_de_mascara";
import { CacheAoiPanel, type ReadyArea } from "../features/editing/geo_0701_cache_aoi_painel";
import { SelectionTools, type SelectionOutput } from "../features/editing/geo_0701_brush_poligono_e_retangulo";
import { useComparison } from "../features/editing/geo_2201_slider_antes_depois";
import { UndoPanel } from "../features/editing/geo_1702_undo";
import { QuickEditPanel } from "../features/editing/geo_1203_quick_edit";
import { PreviewPanel, type QuickEditInputIds } from "../features/processing/geo_0901_gerar_previa";
import { ClearPreviewsPanel } from "../features/processing/geo_0901_limpar_previas";
import { ScenarioPanel, useScenarios } from "../features/projects/geo_0489_cenarios";
import { MapView, parseXyzUrl, type MapCamera } from "../features/projects/geo_0302_integrar_mapa";
import { LayerPanel, SATELLITE_LAYER_ID, useLayerRegistry, type LayerDescriptor, type LayerKind } from "../features/projects/geo_0305_painel_de_camadas";

import { overlayLayer, publishOverlayTiles, type OverlayTileSource } from "../features/raster/geo_0605_renderizar_overlay_no_mapa";

function useOverlays(registry: ReturnType<typeof useLayerRegistry>) {
  const [historyId, setHistoryId] = useState<string | null>(null);
  const [overlaySources, setOverlaySources] = useState<ReadonlyMap<string, OverlayTileSource>>(() => new Map());
  const onPublished = (source: OverlayTileSource) => {
    const registered = registry.layers.some((layer) => layer.id === source.id);
    if (registered && overlaySources.get(source.id)?.version === source.version) return;
    setOverlaySources((current) => new Map(current).set(source.id, source));
    if (!registered) {
      registry.add({ ...overlayLayer(source, 0), removivel: true });
    }
  };
  const removeOverlay = (id: string) => {
    if (id === historyId) setHistoryId(null);
    setOverlaySources((current) => {
      if (!current.has(id)) return current;
      const remaining = new Map(current);
      remaining.delete(id);
      return remaining;
    });
    registry.remove(id);
  };
  const onOverlay = (source: OverlayTileSource | null) => {
    const previous = historyId;
    if (previous !== null && previous !== source?.id) removeOverlay(previous);
    setHistoryId(source?.id ?? null);
    if (source) onPublished(source);
  };
  return { historyId, overlaySources, onPublished, onOverlay, removeOverlay };
}

function useCustomSources(registry: ReturnType<typeof useLayerRegistry>, removeOverlay: (id: string) => void) {
  const nextSourceId = useRef(0);
  const [customSources, setCustomSources] = useState<ReadonlyMap<string, CustomTileSource>>(() => new Map());
  const addSource = (nome: string, tipo: LayerKind, source: CustomTileSource) => {
    const id = `geo-custom-${String(++nextSourceId.current)}`;
    setCustomSources((current) => new Map(current).set(id, source));
    registry.add({ id, nome, tipo, visivel: true, opacidade: 1, ordem: 0, removivel: true, policy: "VIEW_ONLY" });
  };
  const removeSource = (id: string) => {
    setCustomSources((current) => {
      const remaining = new Map(current);
      remaining.delete(id);
      return remaining;
    });
    removeOverlay(id);
  };
  return { customSources, addSource, removeSource };
}

function useArea(sourceId: string | undefined) {
  const [selection, setSelection] = useState<SelectionOutput>();
  const [prepared, setPrepared] = useState<{
    area: ReadyArea; selection: SelectionOutput | undefined; sourceId: string | undefined;
  }>();
  const area = prepared && prepared.selection === selection && prepared.sourceId === sourceId ? prepared.area : undefined;
  const onReady = (ready: ReadyArea | undefined) => {
    setPrepared(ready && { area: ready, selection, sourceId });
  };
  return { area, selection, setSelection, onReady };
}

export default function HomePage() {
  const library = useScenarios();
  return <Workspace key={library.opened?.snapshot ? `photo-${String(library.generation)}` : library.generation} library={library} />;
}

function unavailableLayers({ opened }: ReturnType<typeof useScenarios>) {
  return new Set(opened?.snapshot?.layers.filter((item) => !item.available).map((item) => item.revision_id));
}

function Workspace({ library }: { library: ReturnType<typeof useScenarios> }) {
  const { opened } = library;
  const projectId = opened?.id;
  const snapshot = opened?.snapshot;
  const unavailable = unavailableLayers(library);
  const [view, setView] = useState<MapCamera>();
  const [zoom, setZoom] = useState<number>();
  const xyzUrl = parseXyzUrl(process.env.NEXT_PUBLIC_GEO_BASE_XYZ_URL);
  const satelliteUrl = parseSatelliteUrl(process.env.NEXT_PUBLIC_GEO_GOOGLE_SATELLITE_URL);
  const registry = useLayerRegistry(xyzUrl !== undefined, [], satelliteUrl !== undefined);
  useEffect(() => {
    if (snapshot) registry.selectBase(snapshot.base_ref.base_layer);
  }, [snapshot]);
  const { historyId, overlaySources, onPublished, onOverlay, removeOverlay } = useOverlays(registry);
  const comparison = useComparison(registry, historyId);
  const { customSources, addSource, removeSource } = useCustomSources(registry, removeOverlay);
  const activeBase = registry.layers.find((layer) => layer.tipo === "base" && layer.visivel);
  const sourceId = activeBase?.id;
  const { area, selection, setSelection, onReady } = useArea(sourceId);
  return (
    <AppShell panel={<>
      <ScenarioPanel library={library} area={area} base={sourceId} baseName={activeBase?.nome} view={view} />
      <LayerPanel registry={registry} onRemove={removeSource} />
      {activeBase !== undefined && (
        <>
          <ResponsibilityEditor source={{ id: activeBase.id, nome: activeBase.nome, ...(activeBase.policy === undefined ? {} : { policy: activeBase.policy }) }} />
          <p>Desenhar a área não habilita a edição.</p>
        </>
      )}
      <PreviewWorkflow projectId={projectId} area={area} onReady={onReady} selection={selection} activeBase={activeBase} zoom={zoom} />
      {projectId !== undefined && <UndoPanel key={projectId} projectId={projectId} onOverlay={onOverlay} unavailable={unavailable} />}
      {projectId !== undefined && <>{comparison.controls}<OverlayPublisher projectId={projectId} onPublished={onPublished} /></>}
      <CustomTileForm onAdd={addSource} />
    </>}>
      <MapView initialView={snapshot?.view} onViewChange={setView} comparisonLayer={comparison.render} xyzUrl={xyzUrl} satelliteUrl={satelliteUrl} layers={registry.layers} customSources={customSources} overlaySources={overlaySources} onZoomChange={setZoom}
        selectionLayer={(map) => <SelectionTools map={map} onSelectionChange={setSelection} />} />
    </AppShell>
  );
}

interface PreviewWorkflowProps {
  readonly projectId: string | undefined;
  readonly area: ReadyArea | undefined;
  readonly onReady: (ready: ReadyArea | undefined) => void;
  readonly selection: SelectionOutput | undefined;
  readonly activeBase: LayerDescriptor | undefined;
  readonly zoom: number | undefined;
}

function PreviewWorkflow({ projectId, area, onReady, selection, activeBase, zoom }: PreviewWorkflowProps) {
  const [plan, setPlan] = useState<EditPlan>({ steps: [] });
  const [previewVersion, setPreviewVersion] = useState(0);
  const [quickInputs, setQuickInputs] = useState<QuickEditInputIds>();
  const sourceId = activeBase?.id;
  return (
    <>
      <MaskEditor selection={selection} onPlanChange={setPlan} />
      <CacheAoiPanel projectId={projectId} selection={selection} activeBase={activeBase} zoom={zoom} onReady={onReady} />
      <PreviewPanel key={`${projectId ?? ""}:${String(previewVersion)}`} projectId={projectId} sourceId={sourceId} area={area} plan={plan} onInputsReady={setQuickInputs} />
      <QuickEditSlot projectId={projectId} sourceId={sourceId} ready={area !== undefined} inputs={quickInputs} />
      <ClearPreviewsPanel projectId={projectId} onCleared={() => { setPreviewVersion((version) => version + 1); setQuickInputs(undefined); }} />
    </>
  );
}

interface QuickEditSlotProps {
  readonly projectId: string | undefined;
  readonly sourceId: string | undefined;
  readonly ready: boolean;
  readonly inputs: QuickEditInputIds | undefined;
}

/** base_id/mask_id vêm só do prepare_preview concluído (patch/mask); a licença do dono vale para a fonte Google. */
function QuickEditSlot({ projectId, sourceId, ready, inputs }: QuickEditSlotProps) {
  const current = ready ? inputs : undefined;
  return (
    <QuickEditPanel key={`${projectId ?? ""}:${sourceId ?? ""}:${current?.baseId ?? ""}:${current?.maskId ?? ""}`}
      projectId={projectId} sourceId={sourceId} baseId={current?.baseId} maskId={current?.maskId}
      requiresLicense={sourceId === SATELLITE_LAYER_ID} />
  );
}

const PUBLISHER_STYLES = `
.geo-overlay-publisher, .geo-overlay-publisher label {
  display: grid;
  min-width: 0;
  gap: calc(var(--geo-gap) / 2);
}
.geo-overlay-publisher :is(input, button) {
  min-width: 0;
  min-height: var(--geo-touch);
  padding-inline: calc(var(--geo-gap) / 2);
  font: inherit;
  color: var(--geo-fg);
  background: var(--geo-surface);
  border: 1px solid var(--geo-muted);
  border-radius: var(--geo-radius);
  overflow-wrap: anywhere;
}
.geo-overlay-publisher p { margin: 0; overflow-wrap: anywhere; }
`;

function OverlayPublisher({ projectId, onPublished }: {
  readonly projectId: string;
  readonly onPublished: (source: OverlayTileSource) => void;
}) {
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("");

  async function submit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault();
    const input = new FormData(event.currentTarget).get("overlay");
    if (typeof input !== "string" || busy) return;
    setBusy(true);
    setMessage("");
    try {
      onPublished(await publishOverlayTiles(projectId, input));
      setMessage("Overlay publicado.");
    } catch {
      setMessage("Não foi possível publicar o overlay. Confira o ID e tente novamente.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <form className="geo-overlay-publisher" onSubmit={(event) => { void submit(event); }}>
      <label>ID do overlay <input name="overlay" required maxLength={36} disabled={busy} /></label>
      <button type="submit" disabled={busy}>{busy ? "Publicando…" : "Publicar overlay"}</button>
      <p role="status">{message}</p>
      <style>{PUBLISHER_STYLES}</style>
    </form>
  );
}
