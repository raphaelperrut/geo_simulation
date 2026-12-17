"use client";

import { useCallback, useEffect, useId, useMemo, useRef, useState } from "react";
import type { ReactNode } from "react";
import type { SelectionMap } from "../editing/geo_0701_brush_poligono_e_retangulo";
import type { AddProtocolAction, Map as MapLibreMap, RasterTileSource } from "maplibre-gl";
import {
  SATELLITE_PROTOCOL,
  loadSatelliteTile,
  parseSatelliteUrl,
  parseXyzUrl,
  satelliteTileTemplate,
} from "../catalog/geo_0303_adicionar_google_satellite_como_camada_padrao";
import { CustomTileAccessError, customTileUrl, loadCustomTile, type CustomTileSource } from "../catalog/geo_0304_adicionar_wms_wmts_xyz_customizado";
import {
  OVERLAY_ERROR_TEXT, clampOverlayOpacity, overlayLayer,
  registerRasterTileLayer, useOverlayTiles, type OverlayTileSource,
} from "../raster/geo_0605_renderizar_overlay_no_mapa";
import { GRID_LAYER_ID, SATELLITE_LAYER_ID, XYZ_LAYER_ID, byOrder, createDefaultLayers } from "./geo_0305_painel_de_camadas";
import type { LayerDescriptor } from "./geo_0305_painel_de_camadas";

// --- Pure helpers (mirrored by contexts/projects/application/geo_0302_integrar_mapa.py) ---

export const EARTH_CIRCUMFERENCE_M = 40075016.68557849;
export const TILE_SIZE_PX = 512;
export const MAX_BAR_WIDTH_PX = 100;
export const CRS_LABEL = "EPSG:4326";
export const NO_CURSOR_TEXT = "—";
export const XYZ_ENV_NAME = "NEXT_PUBLIC_GEO_BASE_XYZ_URL";

export interface ScaleBar {
  readonly distanceM: number;
  readonly widthPx: number;
  readonly label: string;
}

export function resolutionMetersPerPixel(zoom: number, latitudeDeg: number): number {
  if (!Number.isFinite(zoom) || !Number.isFinite(latitudeDeg) || Math.abs(latitudeDeg) > 90) {
    throw new RangeError("zoom/latitude inválidos");
  }
  const equator = EARTH_CIRCUMFERENCE_M / (TILE_SIZE_PX * 2 ** zoom);
  return equator * Math.cos((latitudeDeg * Math.PI) / 180);
}

function trimNumber(value: number): string {
  const text = value.toFixed(6).replace(/0+$/, "").replace(/\.$/, "");
  return text === "" ? "0" : text;
}

export function formatDistance(distanceM: number): string {
  return distanceM >= 1000 ? `${trimNumber(distanceM / 1000)} km` : `${trimNumber(distanceM)} m`;
}

export function niceDistanceM(maxDistanceM: number): number {
  if (!Number.isFinite(maxDistanceM) || maxDistanceM <= 0) {
    throw new RangeError("distância máxima inválida");
  }
  const magnitude = 10 ** Math.floor(Math.log10(maxDistanceM));
  const ratio = maxDistanceM / magnitude;
  for (const mantissa of [10, 5, 2, 1]) {
    if (ratio >= mantissa) {
      return mantissa * magnitude;
    }
  }
  return magnitude;
}

export function scaleBar(resolution: number, maxWidthPx: number = MAX_BAR_WIDTH_PX): ScaleBar {
  if (!Number.isFinite(resolution) || resolution <= 0) {
    throw new RangeError("resolução inválida");
  }
  const distanceM = niceDistanceM(resolution * maxWidthPx);
  return { distanceM, widthPx: distanceM / resolution, label: formatDistance(distanceM) };
}

export function wrapLongitude(longitudeDeg: number): number {
  return ((((longitudeDeg + 180) % 360) + 360) % 360) - 180;
}

export function formatCoordinates(longitudeDeg: number, latitudeDeg: number): string {
  return `${wrapLongitude(longitudeDeg).toFixed(5)}, ${latitudeDeg.toFixed(5)}`;
}

export { parseXyzUrl };

/** Hostname only: the full URL may carry tokens and must never be logged or shown. */
export function xyzHostname(url: string): string {
  try {
    return new URL(url.replace(/\{[xyz]\}/g, "0")).hostname;
  } catch {
    return "invalido";
  }
}

export interface GridFeature {
  readonly type: "Feature";
  readonly properties: Record<string, never>;
  readonly geometry: { readonly type: "LineString"; readonly coordinates: readonly (readonly [number, number])[] };
}

export interface GridFeatureCollection {
  readonly type: "FeatureCollection";
  readonly features: readonly GridFeature[];
}

/** Reference grid (lines every 10 degrees) generated in code: no network involved. */
export function buildGridGeoJson(stepDeg = 10): GridFeatureCollection {
  const features: GridFeature[] = [];
  for (let lon = -180; lon <= 180; lon += stepDeg) {
    features.push({ type: "Feature", properties: {}, geometry: { type: "LineString", coordinates: [[lon, -85], [lon, 85]] } });
  }
  for (let lat = -80; lat <= 80; lat += stepDeg) {
    features.push({ type: "Feature", properties: {}, geometry: { type: "LineString", coordinates: [[-180, lat], [180, lat]] } });
  }
  return { type: "FeatureCollection", features };
}

// --- Component ---

const INITIAL_CENTER: [number, number] = [-50, -15];
const INITIAL_ZOOM = 3;

export const WEBGL_ERROR_TEXT =
  "Não foi possível exibir o mapa. Seu navegador ou dispositivo pode não ter suporte a WebGL. Tente atualizar o navegador ou ativar a aceleração por hardware.";
export const TILE_ERROR_TEXT = "Algumas imagens do mapa não puderam ser carregadas.";

const MAP_CSS = `
.geo-mapview{display:flex;flex-direction:column;gap:var(--geo-gap);flex:1;min-width:0}
.geo-mapview__stage{position:relative;flex:1;min-width:0;min-height:20rem;overflow:hidden;background:var(--geo-map-bg);border-radius:var(--geo-radius)}
.geo-mapview__canvas{position:absolute;inset:0}
.geo-mapview__canvas .maplibregl-canvas{position:absolute;left:0;top:0}
.geo-mapview__canvas .maplibregl-canvas:focus-visible{outline:2px solid var(--geo-focus);outline-offset:-4px;box-shadow:none}
.geo-mapview__canvas:has(.maplibregl-canvas:focus-visible)::after{content:"";position:absolute;inset:0;border:2px solid var(--geo-focus-offset);pointer-events:none}
.geo-mapview__overlay{position:absolute;left:var(--geo-gap);right:var(--geo-gap);bottom:var(--geo-gap);display:flex;flex-wrap:wrap;align-items:flex-end;justify-content:space-between;gap:var(--geo-gap);pointer-events:none}
.geo-mapview__overlay>*{pointer-events:auto;min-width:0}
.geo-mapview__info{display:flex;flex-direction:column;gap:0.5rem}
.geo-mapview__chip{background:var(--geo-surface);border:1px solid var(--geo-border);border-radius:var(--geo-radius);padding:0.25rem 0.5rem;font-size:0.875rem;color:var(--geo-fg);overflow-wrap:anywhere}
.geo-scale,.geo-readout__coordinates{font-family:ui-monospace,monospace;font-variant-numeric:tabular-nums}
.geo-scale{display:inline-flex;flex-direction:column;gap:0.25rem;align-self:flex-start}
.geo-scale__bar{height:0.5rem;border:2px solid var(--geo-fg);border-top:none}
.geo-readout{min-width:15rem}
.geo-toolbar{display:flex;flex-wrap:wrap;align-items:center;gap:0.5rem}
.geo-toolbar button,.geo-mapview__error button{min-height:var(--geo-touch);min-width:var(--geo-touch);padding:0 var(--geo-gap);font:inherit;color:var(--geo-fg);background:var(--geo-surface);border:1px solid var(--geo-muted);border-radius:var(--geo-radius);cursor:pointer}
.geo-mapview__error button{margin-top:calc(var(--geo-gap) / 2)}
.geo-mapview__notice:empty{display:none}
.geo-mapview__notice{justify-self:start;margin:0;overflow-wrap:anywhere}
.geo-sr-only{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.geo-mapview__error{margin:0;background:var(--geo-surface);border:1px solid var(--geo-error);border-radius:var(--geo-radius);padding:var(--geo-gap);color:var(--geo-error);overflow-wrap:anywhere}
.geo-mapview__feedback{position:absolute;display:grid;gap:calc(var(--geo-gap) / 2);top:var(--geo-gap);left:var(--geo-gap);right:var(--geo-gap);max-height:50%;overflow:auto;pointer-events:none}
.geo-mapview__feedback>*{pointer-events:auto}
.geo-mapview__custom{justify-self:end;min-width:0;overflow-wrap:anywhere;background:var(--geo-surface);border-radius:var(--geo-radius)}
.geo-mapview__custom:empty{display:none}
.geo-mapview__custom>div{padding:calc(var(--geo-gap) / 2);border:1px solid var(--geo-border)}
.geo-mapview__custom button{min-height:var(--geo-touch);min-width:var(--geo-touch);margin-top:calc(var(--geo-gap) / 2);font:inherit;color:var(--geo-accent-text);background:var(--geo-surface);border:1px solid var(--geo-muted);border-radius:var(--geo-radius);cursor:pointer}
.geo-mapview__selection{position:absolute;inset:0 0 6rem 0;pointer-events:none}
.geo-mapview__selection>*{pointer-events:auto}
@media (max-width:48rem){.geo-readout{min-width:0}}
`;

export interface LoadedMap {
  map: MapLibreMap;
  MapClass: typeof import("maplibre-gl").Map;
}

export interface MapCamera {
  center: [number, number];
  zoom: number;
  rotation: number;
}

function useCamera(loaded: LoadedMap | null, initial: MapCamera | undefined, report: MapViewProps["onViewChange"]) {
  useEffect(() => {
    if (!loaded) return;
    const { map } = loaded;
    if (initial) map.jumpTo({ center: initial.center, zoom: initial.zoom, bearing: initial.rotation });
    if (!report) return;
    const sync = () => {
      const { lng, lat } = map.getCenter();
      report({ center: [wrapLongitude(lng), lat], zoom: map.getZoom(), rotation: map.getBearing() });
    };
    sync();
    map.on("move", sync);
    return () => { map.off("move", sync); };
  }, [loaded, initial, report]);
}

export interface MapViewProps {
  readonly initialView?: MapCamera | undefined;
  readonly onViewChange?: (view: MapCamera) => void;
  readonly comparisonLayer?: (loaded: LoadedMap) => ReactNode;
  /** Optional https XYZ template; defaults to NEXT_PUBLIC_GEO_BASE_XYZ_URL (build-time, public). */
  readonly xyzUrl?: string | undefined;
  readonly satelliteUrl?: string | undefined;
  /** Layer state (single source of truth owned by the layer panel); defaults to the initial registry. */
  readonly layers?: readonly LayerDescriptor[] | undefined;
  readonly customSources?: ReadonlyMap<string, CustomTileSource> | undefined;
  readonly overlaySources?: ReadonlyMap<string, OverlayTileSource> | undefined;
  /** GEO-0703: camada de seleção (SelectionTools) montada sobre o mapa; recebe um adaptador do mapa. */
  readonly selectionLayer?: ((map: SelectionMap) => ReactNode) | undefined;
  /** GEO-0701: reporta o zoom atual do mapa a cada mudança. */
  readonly onZoomChange?: ((zoom: number) => void) | undefined;
}


/** Applies visibility, opacity and stacking order from the layer state to the map. */
export function applyLayers(
  map: MapLibreMap,
  layers: readonly LayerDescriptor[],
  overlaySources: MapViewProps["overlaySources"],
  previous?: readonly LayerDescriptor[],
): void {
  if (applyOpacityChanges(map, layers, overlaySources, previous)) return;
  const bases = byOrder(layers.filter((layer) => layer.tipo === "base"));
  const overlays = byOrder(layers.filter((layer) => layer.tipo === "overlay"));
  for (const layer of [...bases, ...overlays]) {
    if (map.getLayer(layer.id) === undefined) {
      continue;
    }
    // The flat background is always visible (it is the canvas base).
    const visible = layer.id === "geo-background" || layer.visivel;
    map.setLayoutProperty(layer.id, "visibility", visible ? "visible" : "none");
    if (layer.id === GRID_LAYER_ID) {
      map.setPaintProperty(layer.id, "line-opacity", layer.opacidade);
    } else {
      applyRasterOpacity(map, layer, overlaySources?.has(layer.id) === true);
    }
    map.moveLayer(layer.id);
  }
}

function applyOpacityChanges(
  map: MapLibreMap, layers: readonly LayerDescriptor[], overlaySources: MapViewProps["overlaySources"],
  previous?: readonly LayerDescriptor[],
) {
  if (previous && layers.length === previous.length && layers.every((layer, index) => {
    const prior = previous[index];
    return prior === layer || (prior?.id === layer.id && prior.ordem === layer.ordem &&
      prior.visivel === layer.visivel && overlaySources?.has(layer.id));
  })) {
    for (const [index, layer] of layers.entries()) {
      if (layer !== previous[index] && map.getLayer(layer.id)) applyRasterOpacity(map, layer, true);
    }
    return true;
  }
  return false;
}

function applyRasterOpacity(map: MapLibreMap, layer: LayerDescriptor, overlay: boolean): void {
  if (overlay || layer.id === XYZ_LAYER_ID || layer.id === SATELLITE_LAYER_ID || layer.removivel) {
    const opacity = overlay ? clampOverlayOpacity(layer.opacidade) : layer.opacidade;
    map.setPaintProperty(layer.id, "raster-opacity", opacity);
  }
}

function syncCustomSources(
  map: MapLibreMap,
  registered: Set<string>,
  sources: ReadonlyMap<string, CustomTileSource> | undefined,
  layers: readonly LayerDescriptor[],
  protocol: string,
): void {
  for (const id of registered) {
    if (sources?.has(id)) continue;
    map.removeLayer(id);
    map.removeSource(id);
    registered.delete(id);
  }
  if (sources === undefined) return;
  for (const layer of layers) {
    const source = sources.get(layer.id);
    if (source === undefined || registered.has(layer.id)) continue;
    const id = layer.id;
    registered.add(id);
    registerRasterTileLayer(map, layer, customTileUrl(protocol, id, source));
  }
}

function buildStyle(xyz: string | undefined, satellite: string | undefined, layersState: readonly LayerDescriptor[]): never {
  const colors = mapThemeColors();
  const themeTransition = { duration: 0, delay: 0 };
  const sources: Record<string, object> = { "geo-grid": { type: "geojson", data: buildGridGeoJson() } };
  const layers: object[] = [
    {
      id: "geo-background",
      type: "background",
      paint: { "background-color": colors.background, "background-color-transition": themeTransition },
    },
    {
      id: "geo-grid",
      type: "line",
      source: "geo-grid",
      layout: { visibility: "none" },
      paint: { "line-color": colors.grid, "line-color-transition": themeTransition, "line-width": 1 },
    },
  ];
  if (xyz !== undefined) {
    sources["geo-xyz"] = { type: "raster", tiles: [xyz], tileSize: 256 };
    layers.push({ id: "geo-xyz", type: "raster", source: "geo-xyz", layout: { visibility: "none" } });
  }
  if (satellite !== undefined) {
    sources[SATELLITE_LAYER_ID] = { type: "raster", tiles: [satellite], tileSize: 256 };
    layers.push({
      id: SATELLITE_LAYER_ID,
      type: "raster",
      source: SATELLITE_LAYER_ID,
      layout: { visibility: isSatelliteActive(layersState) ? "visible" : "none" },
    });
  }
  return { version: 8, sources, layers } as never;
}

function mapThemeColors() {
  const tokens = getComputedStyle(document.documentElement);
  return {
    background: tokens.getPropertyValue("--geo-map-bg").trim() || "#18222C",
    grid: tokens.getPropertyValue("--geo-map-grid").trim() || "#9AA6B4",
  };
}

function connectMapTheme(map: MapLibreMap): void {
  const update = () => {
    const { background, grid } = mapThemeColors();
    map.setPaintProperty("geo-background", "background-color", background);
    map.setPaintProperty(GRID_LAYER_ID, "line-color", grid);
  };
  const observer = new MutationObserver(update);
  map.on("load", () => {
    update();
    observer.observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });
  });
  map.on("remove", () => { observer.disconnect(); });
}

interface MapState {
  zoom: number;
  latitude: number;
  announce: string;
  cursor: string;
  error: string | null;
  satelliteError: boolean;
  satelliteLoading: boolean;
}

type MapSetter = (patch: Partial<MapState>) => void;

function isSatelliteActive(layers: readonly LayerDescriptor[]): boolean {
  return layers.some((layer) => layer.id === SATELLITE_LAYER_ID && layer.visivel);
}

function attachEvents(
  map: MapLibreMap,
  layersRef: { current: readonly LayerDescriptor[] },
  set: MapSetter,
  sourceFailure: (id: string, error: unknown) => boolean,
  apply: (layers: readonly LayerDescriptor[]) => void,
): void {
  const sync = () => {
    set({ zoom: map.getZoom(), latitude: map.getCenter().lat });
  };
  map.on("load", () => {
    apply(layersRef.current);
    sync();
  });
  map.on("move", sync);
  map.on("zoomend", () => {
    set({ announce: `Zoom ${map.getZoom().toFixed(1)}` });
  });
  map.on("mousemove", (event) => {
    set({ cursor: formatCoordinates(event.lngLat.lng, event.lngLat.lat) });
  });
  map.on("mouseout", () => {
    set({ cursor: NO_CURSOR_TEXT });
  });
  map.on("sourcedataloading", (event) => {
    if (event.sourceId === SATELLITE_LAYER_ID && isSatelliteActive(layersRef.current)) {
      set({ satelliteLoading: true });
    }
  });
  map.on("idle", () => {
    set({ satelliteLoading: false });
  });
  // MapLibre source errors bubble with a sourceId and may carry the tile URL.
  map.on("error", (event) => {
    if ("sourceId" in event && typeof event.sourceId === "string" && sourceFailure(event.sourceId, event.error)) return;
    if ("sourceId" in event && event.sourceId === SATELLITE_LAYER_ID) {
      if (isSatelliteActive(layersRef.current)) set({ satelliteError: true, satelliteLoading: false });
      return;
    }
    if ("sourceId" in event) set({ error: TILE_ERROR_TEXT });
  });
}

const INITIAL_STATE: MapState = {
  zoom: INITIAL_ZOOM,
  latitude: INITIAL_CENTER[1],
  announce: `Zoom ${INITIAL_ZOOM.toFixed(1)}`,
  cursor: NO_CURSOR_TEXT,
  error: null,
  satelliteError: false,
  satelliteLoading: true,
};

function createMap(
  maplibre: typeof import("maplibre-gl"),
  container: HTMLDivElement,
  xyz: string | undefined,
  satellite: string | undefined,
  layers: readonly LayerDescriptor[],
): MapLibreMap {
  if (satellite !== undefined) {
    maplibre.addProtocol(SATELLITE_PROTOCOL, loadSatelliteTile);
  }
  const map = new maplibre.Map({
    container,
    style: buildStyle(xyz, satellite, layers),
    center: INITIAL_CENTER,
    zoom: INITIAL_ZOOM,
    maxZoom: 30,
    attributionControl: false,
    ...(satellite === undefined ? {} : { maxTileCacheSize: 0 }),
  });
  connectMapTheme(map);
  return map;
}

function useMapLayers(
  layers: readonly LayerDescriptor[],
  set: MapSetter,
  apply: (layers: readonly LayerDescriptor[]) => void,
) {
  const layersRef = useRef(layers);
  useEffect(() => {
    const previous = layersRef.current;
    const wasSatelliteActive = isSatelliteActive(previous);
    const previousBase = previous.find((layer) => layer.tipo === "base" && layer.visivel)?.id;
    layersRef.current = layers;
    if (wasSatelliteActive && !isSatelliteActive(layers)) {
      set({ satelliteError: false, satelliteLoading: false });
    }
    if (layers.find((layer) => layer.tipo === "base" && layer.visivel)?.id !== previousBase) {
      set({ error: null });
    }
    apply(layers);
  }, [layers, set, apply]);
  return layersRef;
}

type TileFeedback = "loading" | "failed" | "denied";
type ReportTile = (id: string, status?: TileFeedback, retry?: boolean) => void;
type CustomSourcesRef = { current: MapViewProps["customSources"] };

function customProtocolLoader(protocol: string, sources: CustomSourcesRef): AddProtocolAction {
  return async ({ url }, { signal }) => {
    const prefix = `${protocol}://`;
    const [id = "", ...parts] = url.slice(prefix.length).split("/");
    const source = sources.current?.get(id);
    if (!url.startsWith(prefix) || source === undefined) throw new Error("Fonte de mapa indisponível.");
    return loadCustomTile(source, parts.join("/"), signal);
  };
}

function connectCustomTiles(
  maplibre: typeof import("maplibre-gl"),
  map: MapLibreMap,
  protocol: string,
  sources: CustomSourcesRef,
  report: ReportTile,
) {
  const registered = new Set<string>();
  let ready = false;
  let hasProtocol = false;
  map.on("load", () => { ready = true; });
  map.on("sourcedataloading", ({ sourceId }) => {
    if (registered.has(sourceId)) report(sourceId, "loading");
  });
  map.on("sourcedata", ({ sourceId, isSourceLoaded }) => {
    if (isSourceLoaded && registered.has(sourceId)) report(sourceId);
  });
  return {
    sync: (layers: readonly LayerDescriptor[]) => {
      if (!ready) return;
      if (!hasProtocol && sources.current?.size) {
        maplibre.addProtocol(protocol, customProtocolLoader(protocol, sources));
        hasProtocol = true;
      }
      syncCustomSources(map, registered, sources.current, layers, protocol);
    },
    failure: (id: string, error: unknown) => {
      if (!registered.has(id)) return false;
      report(id, error instanceof CustomTileAccessError ? "denied" : "failed");
      return true;
    },
    retry: (id: string) => {
      const tileSource = map.getSource<RasterTileSource>(id);
      const source = sources.current?.get(id);
      if (tileSource === undefined || source === undefined) return;
      report(id, "loading", true);
      tileSource.setTiles([customTileUrl(protocol, id, source)]);
    },
    dispose: () => {
      if (hasProtocol) maplibre.removeProtocol(protocol);
    },
  };
}

function useCustomTiles(customSources: MapViewProps["customSources"]) {
  const protocol = `geo-custom-${useId().replace(/[^a-z\d]/gi, "")}`.toLowerCase();
  const sources = useRef(customSources);
  const session = useRef<ReturnType<typeof connectCustomTiles> | null>(null);
  const [feedback, setFeedback] = useState<ReadonlyMap<string, TileFeedback>>(() => new Map());
  useEffect(() => {
    sources.current = customSources;
    setFeedback((previous) => [...previous.keys()].every((id) => customSources?.has(id))
      ? previous
      : new Map([...previous].filter(([id]) => customSources?.has(id))));
  }, [customSources]);
  const report = useCallback<ReportTile>((id, status, retry) => {
    setFeedback((previous) => {
      const current = previous.get(id);
      if (current === status) return previous;
      if (!retry && current === "denied") return previous;
      if (!retry && current === "failed" && status !== "denied") return previous;
      const next = new Map(previous);
      if (status === undefined) next.delete(id);
      else next.set(id, status);
      return next;
    });
  }, []);
  const sync = useCallback((layers: readonly LayerDescriptor[]) => { session.current?.sync(layers); }, []);
  const connect = useCallback((maplibre: typeof import("maplibre-gl"), map: MapLibreMap) => {
    const connected = connectCustomTiles(maplibre, map, protocol, sources, report);
    session.current = connected;
    return connected;
  }, [protocol, report]);
  return { feedback, sync, connect, retry: (id: string) => { session.current?.retry(id); } };
}

function useMapLifecycle({ xyz, satellite, layersRef, set, connect, mapRef, containerRef }: {
  xyz: string | undefined;
  satellite: string | undefined;
  layersRef: { current: readonly LayerDescriptor[] };
  set: MapSetter;
  connect: (maplibre: typeof import("maplibre-gl"), map: MapLibreMap) => () => void;
  mapRef: { current: MapLibreMap | null };
  containerRef: { current: HTMLDivElement | null };
}) {
  useEffect(() => {
    let cancelled = false;
    let dispose: (() => void) | undefined;
    const start = async () => {
      try {
        const maplibre = await import("maplibre-gl");
        maplibre.setWorkerUrl(new URL("maplibre-gl/dist/maplibre-gl-worker.mjs", import.meta.url).toString());
        if (cancelled || containerRef.current === null) return;
        const map = createMap(maplibre, containerRef.current, xyz, satellite, layersRef.current);
        mapRef.current = map;
        dispose = connect(maplibre, map);
      } catch {
        set({ error: WEBGL_ERROR_TEXT });
      }
    };
    void start();
    return () => {
      cancelled = true;
      mapRef.current?.remove();
      mapRef.current = null;
      dispose?.();
    };
  }, [xyz, satellite, layersRef, set, connect, mapRef, containerRef]);
}

function useLayerSync(
  mapRef: { current: MapLibreMap | null },
  sync: (current: readonly LayerDescriptor[]) => void,
  overlaySources: MapViewProps["overlaySources"],
) {
  const previous = useRef<{ layers: readonly LayerDescriptor[]; sources: typeof overlaySources } | null>(null);
  const overlaySession = useRef<ReturnType<ReturnType<typeof useOverlayTiles>["connect"]> | null>(null);
  const apply = useCallback((current: readonly LayerDescriptor[]) => {
    const map = mapRef.current;
    if (map === null) return;
    sync(current);
    overlaySession.current?.sync(current);
    const last = previous.current;
    applyLayers(map, current, overlaySources, last && last.sources === overlaySources ? last.layers : undefined);
    previous.current = { layers: current, sources: overlaySources };
  }, [sync, overlaySources]);
  const applyRef = useRef(apply);
  useEffect(() => { applyRef.current = apply; }, [apply]);
  return { previous, overlaySession, apply, applyRef };
}

function useMapLibre(
  xyz: string | undefined,
  satellite: string | undefined,
  layers: readonly LayerDescriptor[],
  customSources: MapViewProps["customSources"],
  overlaySources: MapViewProps["overlaySources"],
) {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const mapRef = useRef<MapLibreMap | null>(null);
  const [state, setState] = useState<MapState>(INITIAL_STATE);
  const set = useCallback<MapSetter>((patch) => { setState((previous) => ({ ...previous, ...patch })); }, []);
  const { feedback, sync, connect, retry } = useCustomTiles(customSources);
  const { connect: connectOverlay, failures } = useOverlayTiles(overlaySources);
  const [loaded, setLoaded] = useState<LoadedMap | null>(null);
  const { previous, overlaySession, apply, applyRef } = useLayerSync(mapRef, sync, overlaySources);
  const layersRef = useMapLayers(layers, set, apply);
  const connectSources = useCallback((maplibre: typeof import("maplibre-gl"), map: MapLibreMap) => {
    const custom = connect(maplibre, map);
    const overlay = connectOverlay(maplibre, map);
    map.on("load", () => {
      previous.current = null;
      overlaySession.current = overlay;
      setLoaded({ map, MapClass: maplibre.Map });
    });
    attachEvents(map, layersRef, set,
      (id, error) => overlay.failure(id, error) || custom.failure(id, error),
      (current) => { applyRef.current(current); },
    );
    return () => {
      setLoaded(null);
      overlaySession.current = null;
      overlay.dispose();
      custom.dispose();
    };
  }, [connect, connectOverlay, layersRef, set]);
  useMapLifecycle({ xyz, satellite, layersRef, set, connect: connectSources, mapRef, containerRef });

  const retryTiles = () => {
    const source = mapRef.current?.getSource<RasterTileSource>(SATELLITE_LAYER_ID);
    if (source !== undefined && satellite !== undefined) {
      set({ satelliteError: false, satelliteLoading: true });
      source.setTiles([satellite]);
    }
  };
  return { loaded, containerRef, mapRef, state, retryTiles, customFeedback: feedback, retryCustom: retry, overlayFailures: failures };
}

function InfoPanel({ state }: { state: MapState }) {
  const bar = scaleBar(resolutionMetersPerPixel(state.zoom, state.latitude));
  return (
    <div className="geo-mapview__info">
      <div className="geo-scale geo-mapview__chip" data-testid="scale-bar" aria-label={`Escala: ${bar.label}`}>
        <div className="geo-scale__bar" style={{ width: `${bar.widthPx.toFixed(1)}px` }} />
        <span>{bar.label}</span>
      </div>
      <div className="geo-readout geo-mapview__chip" data-testid="cursor-readout">
        <span className="geo-readout__coordinates">{state.cursor}</span> <span>{CRS_LABEL}</span>
      </div>
    </div>
  );
}

interface ToolbarProps {
  readonly onZoom: (delta: 1 | -1) => void;
}

function Toolbar({ onZoom }: ToolbarProps) {
  return (
    <div className="geo-toolbar" role="toolbar" aria-label="Controles do mapa">
      <button type="button" onClick={() => { onZoom(1); }}>
        Aproximar
      </button>
      <button type="button" onClick={() => { onZoom(-1); }}>
        Afastar
      </button>
    </div>
  );
}

function MapFeedback({
  state,
  satelliteActive,
  retryTiles,
}: {
  state: MapState;
  satelliteActive: boolean;
  retryTiles: () => void;
}) {
  const satelliteFailed = satelliteActive && state.satelliteError;
  const error = satelliteFailed ? TILE_ERROR_TEXT : state.error;
  if (error !== null) {
    return (
      <div className="geo-mapview__error">
        <div role="alert">{error}</div>
        {satelliteFailed && (
          <button type="button" onClick={retryTiles}>Tentar novamente</button>
        )}
      </div>
    );
  }
  return (
    <p className="geo-mapview__notice geo-mapview__chip" role="status">
      {satelliteActive && state.satelliteLoading ? "Carregando imagens do mapa…" : ""}
    </p>
  );
}

function CustomMapFeedback({ layers, sources, feedback, retry }: {
  readonly layers: readonly LayerDescriptor[];
  readonly sources: MapViewProps["customSources"];
  readonly feedback: ReadonlyMap<string, TileFeedback>;
  readonly retry: (id: string) => void;
}) {
  return (
    <div className="geo-mapview__custom">
      {layers.filter((layer) => layer.visivel).map(({ id, nome }) => {
        const origin = sources?.get(id)?.origin;
        const status = feedback.get(id);
        if (origin === undefined || status === undefined) return null;
        if (status === "loading") return <div key={id} role="status">Carregando imagens de {origin}…</div>;
        const message = status === "denied"
          ? "A fonte recusou o acesso. Confira a autenticação."
          : "Não foi possível carregar as imagens da fonte.";
        return <div key={id}>
          <div className="geo-error" role="alert">{message} ({origin})</div>
          <button type="button" aria-label={`Tentar novamente: ${nome}`} onClick={() => { retry(id); }}>
            Tentar novamente
          </button>
        </div>;
      })}
    </div>
  );
}

function useDefaultMapLayers(
  xyz: string | undefined,
  satellite: string | undefined,
  overlaySources: MapViewProps["overlaySources"],
) {
  return useMemo(() => {
    const base = createDefaultLayers(xyz !== undefined, satellite !== undefined);
    const highest = Math.max(...base.map(({ ordem }) => ordem));
    const overlays = [...(overlaySources?.values() ?? [])].map((source, index) => overlayLayer(source, highest + index + 1));
    return [...base, ...overlays];
  }, [xyz, satellite, overlaySources]);
}

/** GEO-0703: adaptador estável (lê o mapa no momento da chamada) para o SelectionTools. */
function selectionAdapter(mapRef: { current: MapLibreMap | null }): SelectionMap {
  return {
    unproject: (point) => mapRef.current?.unproject(point) ?? { lng: Number.NaN, lat: Number.NaN },
    project: (lngLat) => mapRef.current?.project(lngLat) ?? { x: Number.NaN, y: Number.NaN },
  };
}

function activeSatelliteLayer(satellite: string | undefined, current: readonly LayerDescriptor[]) {
  return satellite === undefined
    ? undefined
    : current.find((layer) => layer.id === SATELLITE_LAYER_ID && layer.visivel);
}

export function MapView({ xyzUrl, satelliteUrl, layers, customSources, overlaySources, comparisonLayer, selectionLayer, onZoomChange, initialView, onViewChange }: MapViewProps) {
  const xyz = parseXyzUrl(xyzUrl ?? process.env.NEXT_PUBLIC_GEO_BASE_XYZ_URL);
  const template = parseSatelliteUrl(satelliteUrl);
  const satellite = template === undefined ? undefined : satelliteTileTemplate(template);
  const defaults = useDefaultMapLayers(xyz, satellite, overlaySources);
  const current = layers ?? defaults;
  const activeSatellite = activeSatelliteLayer(satellite, current);
  const { loaded, containerRef, mapRef, state, retryTiles, customFeedback, retryCustom, overlayFailures } = useMapLibre(
    xyz, satellite, current, customSources, overlaySources,
  );
  useCamera(loaded, initialView, onViewChange);
  const overlayFailed = current.some(({ id, visivel }) => {
    const template = overlaySources?.get(id)?.template;
    return visivel && template !== undefined && overlayFailures.get(id) === template;
  });
  useEffect(() => { onZoomChange?.(state.zoom); }, [onZoomChange, state.zoom]);
  const onZoom = (delta: 1 | -1) => {
    if (delta === 1) mapRef.current?.zoomIn();
    else mapRef.current?.zoomOut();
  };

  const selectionMap = useMemo(() => selectionAdapter(mapRef), [mapRef]);

  return (
    <div className="geo-mapview" data-testid="map-view">
      <style>{MAP_CSS}</style>
      {overlayFailed && <p className="geo-mapview__error" role="alert">{OVERLAY_ERROR_TEXT}</p>}
      <div className="geo-mapview__stage">
        <div ref={containerRef} className="geo-mapview__canvas" data-testid="map-canvas" />
        {loaded && comparisonLayer?.(loaded)}
        <div className="geo-mapview__feedback">
          <MapFeedback state={state} satelliteActive={activeSatellite !== undefined} retryTiles={retryTiles} />
          <CustomMapFeedback layers={current} sources={customSources} feedback={customFeedback} retry={retryCustom} />
        </div>
        {selectionLayer !== undefined && <div className="geo-mapview__selection">{selectionLayer(selectionMap)}</div>}
        <div className="geo-mapview__overlay">
          <InfoPanel state={state} />
          {activeSatellite?.atribuicao !== undefined && (
            <span className="geo-mapview__chip">{activeSatellite.atribuicao}</span>
          )}
          <Toolbar onZoom={onZoom} />
        </div>
        <div className="geo-sr-only" aria-live="polite" data-testid="zoom-live">
          {state.announce}
        </div>
      </div>
    </div>
  );
}
