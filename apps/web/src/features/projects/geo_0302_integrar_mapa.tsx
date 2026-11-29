"use client";

import { useCallback, useEffect, useId, useRef, useState } from "react";
import type { Map as MapLibreMap } from "maplibre-gl";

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

const XYZ_PLACEHOLDERS = ["{z}", "{x}", "{y}"];

function isSafeHttpsUrl(template: string): boolean {
  try {
    const url = new URL(template.replace(/\{[xyz]\}/g, "0"));
    return url.protocol === "https:" && url.hostname !== "" && url.username === "" && url.password === "";
  } catch {
    return false;
  }
}

/** Accepts only an absolute https:// XYZ template without credentials; otherwise undefined. */
export function parseXyzUrl(raw: unknown): string | undefined {
  if (typeof raw !== "string") {
    return undefined;
  }
  const value = raw.trim();
  const hasShape = /^https:\/\//i.test(value) && XYZ_PLACEHOLDERS.every((token) => value.includes(token));
  return hasShape && isSafeHttpsUrl(value) ? value : undefined;
}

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

export type BaseLayerId = "flat" | "grid" | "xyz";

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
.geo-toolbar button,.geo-toolbar select{min-height:var(--geo-touch);min-width:var(--geo-touch);padding:0 var(--geo-gap);font:inherit;color:var(--geo-fg);background:var(--geo-surface);border:1px solid var(--geo-border);border-radius:var(--geo-radius);cursor:pointer}
.geo-toolbar label{display:flex;align-items:center;gap:0.5rem}
.geo-sr-only{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.geo-mapview__error{position:absolute;left:var(--geo-gap);right:var(--geo-gap);top:var(--geo-gap);margin:0;background:var(--geo-surface);border:1px solid var(--geo-error);border-radius:var(--geo-radius);padding:var(--geo-gap);color:var(--geo-error);overflow-wrap:anywhere}
@media (max-width:48rem){.geo-readout{min-width:0}}
`;

export interface MapViewProps {
  /** Optional https XYZ template; defaults to NEXT_PUBLIC_GEO_BASE_XYZ_URL (build-time, public). */
  readonly xyzUrl?: string | undefined;
}

function applyLayer(map: MapLibreMap, layer: BaseLayerId): void {
  const setVisible = (id: string, on: boolean) => {
    if (map.getLayer(id) !== undefined) {
      map.setLayoutProperty(id, "visibility", on ? "visible" : "none");
    }
  };
  setVisible("geo-grid", layer === "grid");
  setVisible("geo-xyz", layer === "xyz");
}

function buildStyle(xyz: string | undefined): never {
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
  return { version: 8, sources, layers } as never;
}

interface MapState {
  zoom: number;
  latitude: number;
  announce: string;
  cursor: string;
  error: string | null;
}

type MapSetter = (patch: Partial<MapState>) => void;

function attachEvents(map: MapLibreMap, layerRef: { current: BaseLayerId }, set: MapSetter): void {
  const sync = () => {
    set({ zoom: map.getZoom(), latitude: map.getCenter().lat });
  };
  map.on("load", () => {
    applyLayer(map, layerRef.current);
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
  // Generic message only: the event may carry the tile URL (token/query).
  map.on("error", () => {
    set({ error: TILE_ERROR_TEXT });
  });
}

const INITIAL_STATE: MapState = {
  zoom: INITIAL_ZOOM,
  latitude: INITIAL_CENTER[1],
  announce: `Zoom ${INITIAL_ZOOM.toFixed(1)}`,
  cursor: NO_CURSOR_TEXT,
  error: null,
};

function useMapLibre(xyz: string | undefined, layerRef: { current: BaseLayerId }) {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const mapRef = useRef<MapLibreMap | null>(null);
  const [state, setState] = useState<MapState>(INITIAL_STATE);
  useEffect(() => {
    let cancelled = false;
    const set: MapSetter = (patch) => {
      setState((previous) => ({ ...previous, ...patch }));
    };
    const start = async () => {
      try {
        const maplibre = await import("maplibre-gl");
        if (cancelled || containerRef.current === null) {
          return;
        }
        const map = new maplibre.Map({
          container: containerRef.current,
          style: buildStyle(xyz),
          center: INITIAL_CENTER,
          zoom: INITIAL_ZOOM,
          attributionControl: false,
        });
        mapRef.current = map;
        attachEvents(map, layerRef, set);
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
  }, [xyz, layerRef]);
  return { containerRef, mapRef, state };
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
  readonly layer: BaseLayerId;
  readonly xyz: string | undefined;
  readonly onZoom: (delta: 1 | -1) => void;
  readonly onLayer: (layer: BaseLayerId) => void;
}

function Toolbar({ layer, xyz, onZoom, onLayer }: ToolbarProps) {
  const selectId = useId();
  return (
    <div className="geo-toolbar" role="toolbar" aria-label="Controles do mapa">
      <button type="button" onClick={() => { onZoom(1); }}>
        Aproximar
      </button>
      <button type="button" onClick={() => { onZoom(-1); }}>
        Afastar
      </button>
      <label className="geo-mapview__chip" htmlFor={selectId}>
        Camada
        <select id={selectId} value={layer} onChange={(event) => { onLayer(event.target.value as BaseLayerId); }}>
          <option value="flat">Fundo plano</option>
          <option value="grid">Grade de referência</option>
          {xyz !== undefined && <option value="xyz">Mapa base XYZ ({xyzHostname(xyz)})</option>}
        </select>
      </label>
    </div>
  );
}

export function MapView({ xyzUrl }: MapViewProps) {
  const xyz = parseXyzUrl(xyzUrl ?? process.env.NEXT_PUBLIC_GEO_BASE_XYZ_URL);
  const layerRef = useRef<BaseLayerId>("flat");
  const [layer, setLayer] = useState<BaseLayerId>("flat");
  const { containerRef, mapRef, state } = useMapLibre(xyz, layerRef);

  const onLayer = useCallback(
    (next: BaseLayerId) => {
      layerRef.current = next;
      setLayer(next);
      if (mapRef.current?.isStyleLoaded() === true) {
        applyLayer(mapRef.current, next);
      }
    },
    [mapRef],
  );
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
      {state.error !== null && (
        <p role="alert" className="geo-mapview__error">
          {state.error}
        </p>
      )}
      <div className="geo-mapview__overlay">
        <InfoPanel state={state} />
        <Toolbar layer={layer} xyz={xyz} onZoom={onZoom} onLayer={onLayer} />
      </div>
      <div className="geo-sr-only" aria-live="polite" data-testid="zoom-live">
        {state.announce}
      </div>
    </div>
  );
}
