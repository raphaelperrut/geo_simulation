"use client";

import { useRef, useState } from "react";
import { parseSatelliteUrl } from "../features/catalog/geo_0303_adicionar_google_satellite_como_camada_padrao";
import { ResponsibilityEditor } from "../features/catalog/geo_0401_modal_de_responsabilidade";
import { CustomTileForm, type CustomTileSource } from "../features/catalog/geo_0304_adicionar_wms_wmts_xyz_customizado";
import { AppShell } from "../features/platform/geo_0301_criar_app_web";
import { MaskEditor, type EditPlan } from "../features/editing/geo_0703_editor_de_mascara";
import { CacheAoiPanel, type ReadyArea } from "../features/editing/geo_0701_cache_aoi_painel";
import { SelectionTools, type SelectionOutput } from "../features/editing/geo_0701_brush_poligono_e_retangulo";
import { QuickEditPanel } from "../features/editing/geo_1203_quick_edit";
import { PreviewPanel, type QuickEditInputIds } from "../features/processing/geo_0901_gerar_previa";
import { ClearPreviewsPanel } from "../features/processing/geo_0901_limpar_previas";
import { useActiveProject } from "../features/projects/geo_0901_projeto_ativo";
import { MapView, parseXyzUrl } from "../features/projects/geo_0302_integrar_mapa";
import { LayerPanel, SATELLITE_LAYER_ID, useLayerRegistry, type LayerDescriptor, type LayerKind } from "../features/projects/geo_0305_painel_de_camadas";

export default function HomePage() {
  const xyzUrl = parseXyzUrl(process.env.NEXT_PUBLIC_GEO_BASE_XYZ_URL);
  const satelliteUrl = parseSatelliteUrl(process.env.NEXT_PUBLIC_GEO_GOOGLE_SATELLITE_URL);
  const registry = useLayerRegistry(xyzUrl !== undefined, [], satelliteUrl !== undefined);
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
    registry.remove(id);
  };
  const [selection, setSelection] = useState<SelectionOutput | undefined>(undefined);
  const [zoom, setZoom] = useState<number | undefined>(undefined);
  const activeBase = registry.layers.find((layer) => layer.tipo === "base" && layer.visivel);
  return (
    <AppShell panel={<>
      <LayerPanel registry={registry} onRemove={removeSource} />
      {activeBase !== undefined && (
        <>
          <ResponsibilityEditor source={{ id: activeBase.id, nome: activeBase.nome, ...(activeBase.policy === undefined ? {} : { policy: activeBase.policy }) }} />
          <p>Desenhar a área não habilita a edição.</p>
        </>
      )}
      <PreviewWorkflow selection={selection} activeBase={activeBase} zoom={zoom} />
      <CustomTileForm onAdd={addSource} />
    </>}>
      <MapView xyzUrl={xyzUrl} satelliteUrl={satelliteUrl} layers={registry.layers} customSources={customSources} onZoomChange={setZoom}
        selectionLayer={(map) => <SelectionTools map={map} onSelectionChange={setSelection} />} />
    </AppShell>
  );
}

interface PreviewWorkflowProps {
  readonly selection: SelectionOutput | undefined;
  readonly activeBase: LayerDescriptor | undefined;
  readonly zoom: number | undefined;
}

function PreviewWorkflow({ selection, activeBase, zoom }: PreviewWorkflowProps) {
  const project = useActiveProject();
  const [plan, setPlan] = useState<EditPlan>({ steps: [] });
  const [previewVersion, setPreviewVersion] = useState(0);
  const [quickInputs, setQuickInputs] = useState<QuickEditInputIds>();
  const [prepared, setPrepared] = useState<{
    readonly area: ReadyArea;
    readonly selection: SelectionOutput | undefined;
    readonly sourceId: string | undefined;
    readonly projectId: string | undefined;
  }>();
  const { projectId } = project;
  const sourceId = activeBase?.id;
  const area = prepared && prepared.sourceId === sourceId && prepared.projectId === projectId &&
    prepared.selection === selection ? prepared.area : undefined;
  const onReady = (ready: ReadyArea | undefined) => {
    setPrepared(ready === undefined ? undefined : { area: ready, selection, sourceId, projectId });
  };

  return (
    <>
      {project.status === "loading" && <p role="status" aria-busy="true">Carregando projeto…</p>}
      {project.status === "error" && <p role="status">{project.message}</p>}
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
