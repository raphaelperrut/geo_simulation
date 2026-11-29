"use client";

import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import type { Map as MapLibreMap, RasterTileSource } from "maplibre-gl";
import {
  SATELLITE_PROTOCOL,
  loadSatelliteTile,
  parseSatelliteUrl,
  parseXyzUrl,
  satelliteTileTemplate,
} from "../catalog/geo_0303_adicionar_google_satellite_como_camada_padrao";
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
const FLAT_COLOR = "#e8edf2";
const GRID_COLOR = "#4a5565";

export const WEBGL_ERROR_TEXT =
  "Não foi possível exibir o mapa. Seu navegador ou dispositivo pode não ter suporte a WebGL. Tente atualizar o navegador ou ativar a aceleração por hardware.";
export const TILE_ERROR_TEXT = "Algumas imagens do mapa não puderam ser carregadas.";

const MAP_CSS = `
.geo-mapview{position:relative;flex:1;min-width:0;min-height:20rem;overflow:hidden;background:var(--geo-surface);border-radius:var(--geo-radius)}
.geo-mapview__canvas{position:absolute;inset:0}
.geo-mapview__canvas .maplibregl-canvas{position:absolute;left:0;top:0}
.geo-mapview__canvas .maplibregl-canvas:focus-visible{outline:3px solid var(--geo-accent);outline-offset:-3px}
.geo-mapview__overlay{position:absolute;left:var(--geo-gap);right:var(--geo-gap);bottom:var(--geo-gap);display:flex;flex-wrap:wrap;align-items:flex-end;justify-content:space-between;gap:var(--geo-gap);pointer-events:none}
.geo-mapview__overlay>*{pointer-events:auto;min-width:0}
.geo-mapview__info{display:flex;flex-direction:column;gap:0.5rem}
.geo-mapview__chip{background:rgba(255,255,255,0.92);border:1px solid var(--geo-border);border-radius:var(--geo-radius);padding:0.25rem 0.5rem;font-size:0.875rem;color:var(--geo-fg)}
.geo-scale{display:inline-flex;flex-direction:column;gap:0.25rem;align-self:flex-start}
.geo-scale__bar{height:0.5rem;border:2px solid var(--geo-fg);border-top:none}
.geo-readout{font-variant-numeric:tabular-nums;min-width:15rem;overflow-wrap:anywhere}
.geo-toolbar{display:flex;flex-wrap:wrap;align-items:center;gap:0.5rem}
.geo-toolbar button,.geo-mapview__error button{min-height:var(--geo-touch);min-width:var(--geo-touch);padding:0 var(--geo-gap);font:inherit;color:var(--geo-fg);background:var(--geo-surface);border:1px solid var(--geo-border);border-radius:var(--geo-radius);cursor:pointer}
.geo-mapview button:focus-visible{outline:3px solid var(--geo-accent);outline-offset:2px}
.geo-mapview__error button{margin-top:calc(var(--geo-gap) / 2)}
.geo-mapview__notice:empty{display:none}
.geo-mapview__notice{position:absolute;top:var(--geo-gap);left:var(--geo-gap);margin:0;overflow-wrap:anywhere}
.geo-sr-only{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.geo-mapview__error{position:absolute;left:var(--geo-gap);right:var(--geo-gap);top:var(--geo-gap);margin:0;background:var(--geo-surface);border:1px solid var(--geo-error);border-radius:var(--geo-radius);padding:var(--geo-gap);color:var(--geo-error);overflow-wrap:anywhere}
@media (max-width:48rem){.geo-readout{min-width:0}}
`;

export interface MapViewProps {
  /** Optional https XYZ template; defaults to NEXT_PUBLIC_GEO_BASE_XYZ_URL (build-time, public). */
  readonly xyzUrl?: string | undefined;
  readonly satelliteUrl?: string | undefined;
  /** Layer state (single source of truth owned by the layer panel); defaults to the initial registry. */
  readonly layers?: readonly LayerDescriptor[] | undefined;
}


/** Applies visibility, opacity and stacking order from the layer state to the map. */
function applyLayers(map: MapLibreMap, layers: readonly LayerDescriptor[]): void {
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
    } else if (layer.id === XYZ_LAYER_ID || layer.id === SATELLITE_LAYER_ID) {
      map.setPaintProperty(layer.id, "raster-opacity", layer.opacidade);
    }
    map.moveLayer(layer.id);
  }
}

function buildStyle(xyz: string | undefined, satellite: string | undefined, layersState: readonly LayerDescriptor[]): never {
  const sources: Record<string, object> = { "geo-grid": { type: "geojson", data: buildGridGeoJson() } };
  const layers: object[] = [
    { id: "geo-background", type: "background", paint: { "background-color": FLAT_COLOR } },
    {
      id: "geo-grid",
      type: "line",
      source: "geo-grid",
      layout: { visibility: "none" },
      paint: { "line-color": GRID_COLOR, "line-width": 1 },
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

function attachEvents(map: MapLibreMap, layersRef: { current: readonly LayerDescriptor[] }, set: MapSetter): void {
  const sync = () => {
    set({ zoom: map.getZoom(), latitude: map.getCenter().lat });
  };
  map.on("load", () => {
    applyLayers(map, layersRef.current);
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
    if ("sourceId" in event && event.sourceId === SATELLITE_LAYER_ID) {
      if (isSatelliteActive(layersRef.current)) set({ satelliteError: true, satelliteLoading: false });
      return;
    }
    set({ error: TILE_ERROR_TEXT });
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
  return new maplibre.Map({
    container,
    style: buildStyle(xyz, satellite, layers),
    center: INITIAL_CENTER,
    zoom: INITIAL_ZOOM,
    attributionControl: false,
    ...(satellite === undefined ? {} : { maxTileCacheSize: 0 }),
  });
}

function useMapLayers(
  mapRef: { current: MapLibreMap | null },
  layers: readonly LayerDescriptor[],
  set: MapSetter,
) {
  const layersRef = useRef(layers);
  useEffect(() => {
    const wasSatelliteActive = isSatelliteActive(layersRef.current);
    layersRef.current = layers;
    if (wasSatelliteActive && !isSatelliteActive(layers)) {
      set({ satelliteError: false, satelliteLoading: false });
    }
    if (mapRef.current !== null) {
      applyLayers(mapRef.current, layers);
    }
  }, [layers, mapRef, set]);
  return layersRef;
}

function useMapLibre(xyz: string | undefined, satellite: string | undefined, layers: readonly LayerDescriptor[]) {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const mapRef = useRef<MapLibreMap | null>(null);
  const [state, setState] = useState<MapState>(INITIAL_STATE);
  const set = useCallback<MapSetter>((patch) => {
    setState((previous) => ({ ...previous, ...patch }));
  }, []);
  const layersRef = useMapLayers(mapRef, layers, set);
  useEffect(() => {
    let cancelled = false;
    const start = async () => {
      try {
        const maplibre = await import("maplibre-gl");
        if (cancelled || containerRef.current === null) {
          return;
        }
        const map = createMap(maplibre, containerRef.current, xyz, satellite, layersRef.current);
        mapRef.current = map;
        attachEvents(map, layersRef, set);
      } catch {
        set({ error: WEBGL_ERROR_TEXT });
      }
    };
    void start();
    return () => {
      cancelled = true;
      mapRef.current?.remove();
      mapRef.current = null;
    };
  }, [xyz, satellite, layersRef, set]);

  const retryTiles = () => {
    const source = mapRef.current?.getSource<RasterTileSource>(SATELLITE_LAYER_ID);
    if (source !== undefined && satellite !== undefined) {
      set({ satelliteError: false, satelliteLoading: true });
      source.setTiles([satellite]);
    }
  };
  return { containerRef, mapRef, state, retryTiles };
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
        <span>{state.cursor}</span> <span>{CRS_LABEL}</span>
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

export function MapView({ xyzUrl, satelliteUrl, layers }: MapViewProps) {
  const xyz = parseXyzUrl(xyzUrl ?? process.env.NEXT_PUBLIC_GEO_BASE_XYZ_URL);
  const template = parseSatelliteUrl(satelliteUrl);
  const satellite = template === undefined ? undefined : satelliteTileTemplate(template);
  const defaults = useMemo(() => createDefaultLayers(xyz !== undefined, satellite !== undefined), [xyz, satellite]);
  const current = layers ?? defaults;
  const activeSatellite = satellite === undefined
    ? undefined
    : current.find((layer) => layer.id === SATELLITE_LAYER_ID && layer.visivel);
  const { containerRef, mapRef, state, retryTiles } = useMapLibre(xyz, satellite, current);
  const onZoom = useCallback(
    (delta: 1 | -1) => {
      if (delta === 1) {
        mapRef.current?.zoomIn();
      } else {
        mapRef.current?.zoomOut();
      }
    },
    [mapRef],
  );

  return (
    <div className="geo-mapview" data-testid="map-view">
      <style>{MAP_CSS}</style>
      <div ref={containerRef} className="geo-mapview__canvas" data-testid="map-canvas" />
      <MapFeedback state={state} satelliteActive={activeSatellite !== undefined} retryTiles={retryTiles} />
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
  );
}
