"use client";

import { useRef, useState } from "react";
import { parseSatelliteUrl } from "../features/catalog/geo_0303_adicionar_google_satellite_como_camada_padrao";
import { ResponsibilityEditor } from "../features/catalog/geo_0401_modal_de_responsabilidade";
import { CustomTileForm, type CustomTileSource } from "../features/catalog/geo_0304_adicionar_wms_wmts_xyz_customizado";
import { AppShell } from "../features/platform/geo_0301_criar_app_web";
import { MaskEditor } from "../features/editing/geo_0703_editor_de_mascara";
import { CacheAoiPanel } from "../features/editing/geo_0701_cache_aoi_painel";
import { SelectionTools, type SelectionOutput } from "../features/editing/geo_0701_brush_poligono_e_retangulo";
import { MapView, parseXyzUrl } from "../features/projects/geo_0302_integrar_mapa";
import { LayerPanel, useLayerRegistry, type LayerKind } from "../features/projects/geo_0305_painel_de_camadas";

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
      <MaskEditor selection={selection} />
      <CacheAoiPanel selection={selection} activeBase={activeBase} zoom={zoom} />
      <CustomTileForm onAdd={addSource} />
    </>}>
      <MapView xyzUrl={xyzUrl} satelliteUrl={satelliteUrl} layers={registry.layers} customSources={customSources} onZoomChange={setZoom}
        selectionLayer={(map) => <SelectionTools map={map} onSelectionChange={setSelection} />} />
    </AppShell>
  );
}
