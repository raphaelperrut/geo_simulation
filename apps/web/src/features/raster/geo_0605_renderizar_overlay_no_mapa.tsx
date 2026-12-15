import { useCallback, useEffect, useId, useRef, useState } from "react";
import type { AddProtocolAction, Map as MapLibreMap, RasterTileSource } from "maplibre-gl";
import { clampOpacity, type LayerDescriptor } from "../projects/geo_0305_painel_de_camadas";

const UUID = "[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}";
const PREFIX = "(?:/[a-zA-Z0-9_-]+)*";
const canonicalId = new RegExp(`^${UUID}$`);
const apiPrefix = new RegExp(`^${PREFIX}$`);
const apiTemplate = new RegExp(
  `^${PREFIX}/projects/${UUID}/overlays/(${UUID})/tiles/\\{z\\}/\\{x\\}/\\{y\\}\\.png$`,
);

export const OVERLAY_ERROR_TEXT = "Não foi possível carregar o overlay.";

class OverlayTileLoadError extends Error {}

export interface OverlayTileSource {
  readonly id: string;
  readonly nome: string;
  readonly template: string;
  readonly version?: string;
  readonly maxZoom?: number;
  /** Supplied by the app's API client when authentication is available. */
  readonly authorization?: (() => string | undefined) | undefined;
  readonly fetchTile?: typeof fetch | undefined;
}

export function overlayTileTemplate(projectId: string, overlayId: string, prefix = "/v1"): string {
  if (!canonicalId.test(projectId)) throw new TypeError("project_id deve ser um UUID canônico");
  if (!canonicalId.test(overlayId)) throw new TypeError("overlay_id deve ser um UUID canônico");
  if (!apiPrefix.test(prefix)) throw new TypeError("prefixo da API inválido");
  return `${prefix}/projects/${projectId}/overlays/${overlayId}/tiles/{z}/{x}/{y}.png`;
}

export function clampOverlayOpacity(value: number): number {
  if (!Number.isFinite(value)) throw new RangeError("opacidade deve ser finita");
  return clampOpacity(value);
}

export function overlayLayer(source: OverlayTileSource, ordem: number): LayerDescriptor {
  return { id: source.id, nome: source.nome, tipo: "overlay", visivel: true, opacidade: 1, ordem };
}

export function registerRasterTileLayer(map: MapLibreMap, layer: LayerDescriptor, template: string, maxZoom?: number): void {
  const { id, visivel, opacidade } = layer;
  // GEO-0601: XYZ, 256 px, Web Mercator. addLayer appends above the base.
  map.addSource(id, { type: "raster", tiles: [template], tileSize: 256, ...(maxZoom === undefined ? {} : { maxzoom: maxZoom }) });
  map.addLayer({
    id, type: "raster", source: id,
    layout: { visibility: visivel ? "visible" : "none" },
    paint: { "raster-opacity": opacidade },
  });
}

function sameTiles(a: OverlayTileSource | undefined, b: OverlayTileSource | undefined): boolean {
  return a?.template === b?.template && a?.version === b?.version && a?.maxZoom === b?.maxZoom;
}

function versionQuery(version: string | undefined): string {
  return version === undefined ? "" : `?version=${version}`;
}

function replaceTiles(
  map: MapLibreMap, layer: LayerDescriptor, source: OverlayTileSource,
  previous: OverlayTileSource | undefined, protocol: string,
): void {
  const tileUrl = `${protocol}://${layer.id}/{z}/{x}/{y}${versionQuery(source.version)}`;
  if (previous !== undefined && previous.maxZoom === source.maxZoom) {
    map.getSource<RasterTileSource>(layer.id)?.setTiles([tileUrl]);
    return;
  }
  if (previous !== undefined) {
    map.removeLayer(layer.id);
    map.removeSource(layer.id);
  }
  registerRasterTileLayer(map, { ...layer, opacidade: clampOverlayOpacity(layer.opacidade) }, tileUrl, source.maxZoom);
}

function syncOverlaySources(
  map: MapLibreMap,
  registered: Map<string, OverlayTileSource>,
  sources: ReadonlyMap<string, OverlayTileSource> | undefined,
  layers: readonly LayerDescriptor[],
  protocol: string,
): void {
  const overlays = layers.filter(({ id, tipo }) => tipo === "overlay" && sources?.has(id) && canonicalId.test(id));
  for (const id of registered.keys()) {
    if (overlays.some((layer) => layer.id === id)) continue;
    map.removeLayer(id);
    map.removeSource(id);
    registered.delete(id);
  }
  for (const layer of overlays) {
    const source = sources?.get(layer.id);
    if (source === undefined) continue;
    const previous = registered.get(layer.id);
    if (sameTiles(previous, source)) continue;
    replaceTiles(map, layer, source, previous, protocol);
    registered.set(layer.id, source);
  }
}

function overlayTileRequest(url: string, protocol: string): { id: string; coordinates: string; version: string | undefined } {
  const prefix = `${protocol}://`;
  const [path = "", query] = url.slice(prefix.length).split("?");
  const [id = "", ...xyz] = path.split("/");
  const coordinates = xyz.join("/");
  if (!url.startsWith(prefix) || !canonicalId.test(id) || !/^\d+\/\d+\/\d+$/.test(coordinates)) {
    throw new Error(OVERLAY_ERROR_TEXT);
  }
  const version = /^version=([a-f0-9]{64})$/.exec(query ?? "")?.[1];
  return { id, coordinates, version };
}

async function fetchOverlayTile(
  source: OverlayTileSource,
  id: string,
  coordinates: string,
  signal: AbortSignal,
): Promise<ArrayBuffer | undefined> {
  if (source.id !== id || apiTemplate.exec(source.template)?.[1] !== id) throw new Error();
  const tileUrl = source.template.replace("{z}/{x}/{y}", coordinates) + versionQuery(source.version);
  const authorization = source.authorization?.();
  const response = await (source.fetchTile ?? fetch)(tileUrl, {
    // Fetch strips Authorization when following a cross-origin redirect.
    ...(authorization === undefined ? {} : { headers: new Headers({ Authorization: authorization }) }),
    credentials: "omit",
    cache: "no-store",
    redirect: "follow",
    referrerPolicy: "no-referrer",
    signal,
  });
  if (response.status === 404 && !response.redirected) return undefined;
  if (!response.ok) throw new Error();
  return response.arrayBuffer();
}

function overlayProtocolLoader(
  protocol: string,
  getSource: (id: string) => OverlayTileSource | undefined,
  report: (id: string, failed: boolean) => void,
): AddProtocolAction {
  return async ({ url }, { signal }) => {
    const { id, coordinates, version } = overlayTileRequest(url, protocol);
    const source = getSource(id);
    const cancelled = () => signal.aborted || !sameTiles(getSource(id), source);
    if (source === undefined || version !== source.version) throw new DOMException("Requisição cancelada.", "AbortError");
    try {
      const data = await fetchOverlayTile(source, id, coordinates, signal);
      if (cancelled()) throw new DOMException("Requisição cancelada.", "AbortError");
      if (data !== undefined) report(id, false);
      // MapLibre renders an empty raster response as transparent.
      return { data: data ?? new ArrayBuffer(0) };
    } catch {
      if (cancelled()) throw new DOMException("Requisição cancelada.", "AbortError");
      report(id, true);
      throw new OverlayTileLoadError(OVERLAY_ERROR_TEXT);
    }
  };
}

function retainTileFailures(
  failures: ReadonlyMap<string, string>,
  previous: ReadonlyMap<string, OverlayTileSource> | undefined,
  current: ReadonlyMap<string, OverlayTileSource> | undefined,
): ReadonlyMap<string, string> {
  const matching = [...failures].filter(([id]) => sameTiles(current?.get(id), previous?.get(id)));
  return matching.length === failures.size ? failures : new Map(matching);
}

export function useOverlayTiles(overlaySources: ReadonlyMap<string, OverlayTileSource> | undefined) {
  const protocol = `geo-overlay-${useId().replace(/[^a-z\d]/gi, "")}`.toLowerCase();
  const sources = useRef(overlaySources);
  const [failures, setFailures] = useState<ReadonlyMap<string, string>>(() => new Map());
  useEffect(() => {
    const previousSources = sources.current;
    sources.current = overlaySources;
    setFailures((previous) => retainTileFailures(previous, previousSources, overlaySources));
  }, [overlaySources]);

  const connect = useCallback((maplibre: typeof import("maplibre-gl"), map: MapLibreMap) => {
    const registered = new Map<string, OverlayTileSource>();
    let hasProtocol = false;
    const report = (id: string, failed: boolean) => {
      setFailures((previous) => {
        const template = sources.current?.get(id)?.template;
        if (template === undefined || previous.get(id) === (failed ? template : undefined)) return previous;
        const next = new Map(previous);
        if (failed) next.set(id, template);
        else next.delete(id);
        return next;
      });
    };
    return {
      sync(layers: readonly LayerDescriptor[]) {
        if (!hasProtocol && sources.current?.size) {
          maplibre.addProtocol(protocol, overlayProtocolLoader(protocol, (id) => sources.current?.get(id), report));
          hasProtocol = true;
        }
        syncOverlaySources(map, registered, sources.current, layers, protocol);
      },
      failure(id: string, error: unknown) {
        if (!registered.has(id)) return false;
        // The loader reports HTTP failures. MapLibre can also fail to decode a tile.
        if (!(error instanceof OverlayTileLoadError) &&
            !(typeof error === "object" && error !== null && "status" in error && error.status === 404)) {
          report(id, true);
        }
        return true;
      },
      dispose() {
        if (hasProtocol) maplibre.removeProtocol(protocol);
      },
    };
  }, [protocol]);
  return { connect, failures };
}

function validVersion(version: unknown): version is string {
  return typeof version === "string" && /^[a-f0-9]{64}$/.test(version);
}

function validMaxZoom(zoom: unknown): zoom is number {
  return typeof zoom === "number" && Number.isInteger(zoom) && zoom >= 0 && zoom <= 24;
}

/** Consume only the display fields of the committed TileSetPublished payload. */
export async function publishOverlayTiles(projectId: string, assetId: string): Promise<OverlayTileSource> {
  const id = assetId.trim().toLowerCase();
  const template = overlayTileTemplate(projectId, id, "/api/v1");
  const response = await fetch(`/api/v1/overlays/${id}/publish`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ project_id: projectId }),
    cache: "no-store",
  });
  if (!response.ok) throw new Error(OVERLAY_ERROR_TEXT);
  const body: unknown = await response.json();
  if (typeof body !== "object" || body === null) throw new Error(OVERLAY_ERROR_TEXT);
  const result = body as Record<string, unknown>;
  if (
    result.asset_id !== id || result.project_id !== projectId || result.url !== template ||
    !validVersion(result.version) || !validMaxZoom(result.max_zoom)
  ) throw new Error(OVERLAY_ERROR_TEXT);
  return { id, nome: "Overlay publicado", template, version: result.version, maxZoom: result.max_zoom };
}
