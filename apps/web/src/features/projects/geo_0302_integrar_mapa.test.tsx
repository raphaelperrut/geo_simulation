import { existsSync, readFileSync } from "node:fs";
import { resolve } from "node:path";
import { act, cleanup, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";
import type { AddProtocolAction } from "maplibre-gl";

type MapEvent = { lngLat: { lng: number; lat: number } } | { sourceId: string; error: Error };
type Handler = (event: MapEvent) => void;
type MapOptions = { style: { layers: { id: string; paint?: object }[] } };

const state = vi.hoisted(() => ({
  jump: vi.fn(),
  instances: [] as unknown[],
  fail: false,
  options: [] as MapOptions[],
  order: [] as string[],
  setWorkerUrl: vi.fn(),
  protocols: new Map<string, AddProtocolAction>(),
}));

vi.mock("maplibre-gl", () => {
  class FakeMap {
    handlers = new Map<string, Handler[]>();
    visibility = new Map<string, string>();
    paint = new Map<string, unknown>();
    moves: string[] = [];
    zoom = 3;
    removed = false;
    layerIds: string[];
    sources = new Map<string, { tiles: string[]; setTiles: ReturnType<typeof vi.fn> }>();
    constructor(options: MapOptions) {
      state.order.push("map");
      if (state.fail) {
        throw new Error("WebGL indisponível");
      }
      state.options.push(options);
      this.layerIds = options.style.layers.map((layer) => layer.id);
      state.instances.push(this);
    }
    on(name: string, handler: Handler) { this.handlers.set(name, [...(this.handlers.get(name) ?? []), handler]); }
    emit(name: string, event: MapEvent = { lngLat: { lng: 0, lat: 0 } }) {
      for (const handler of this.handlers.get(name) ?? []) handler(event);
    }
    off(name: string, handler: Handler) { this.handlers.set(name, this.handlers.get(name)?.filter((h) => h !== handler) ?? []); }
    getBearing() { return 35; }
    jumpTo(options: { zoom: number }) { state.jump(options); this.zoom = options.zoom; }
    getZoom() { return this.zoom; }
    getCenter() { return { lng: -50, lat: -15 }; }
    zoomIn() { this.zoom += 1; this.emit("move"); this.emit("zoomend"); }
    zoomOut() { this.zoom -= 1; this.emit("move"); this.emit("zoomend"); }
    getLayer(id: string) { return this.layerIds.includes(id) ? { id } : undefined; }
    addLayer({ id }: { id: string }) { this.layerIds.push(id); }
    removeLayer(id: string) { this.layerIds = this.layerIds.filter((layer) => layer !== id); }
    addSource(id: string, { tiles }: { tiles: string[] }) { this.sources.set(id, { tiles, setTiles: vi.fn() }); }
    removeSource(id: string) { this.sources.delete(id); }
    getSource(id: string) { return this.sources.get(id); }
    setLayoutProperty(...args: string[]) { this.visibility.set(args[0] ?? "", args[2] ?? ""); }
    setPaintProperty(...args: unknown[]) { this.paint.set(String(args[0]) + ":" + String(args[1]), args[2]); }
    moveLayer(id: string) { this.moves.push(id); }
    isStyleLoaded() { return true; }
    remove() { this.removed = true; this.emit("remove"); }
  }
  return {
    Map: FakeMap,
    setWorkerUrl: state.setWorkerUrl,
    addProtocol: (protocol: string, loader: AddProtocolAction) => { state.protocols.set(protocol, loader); },
    removeProtocol: (protocol: string) => { state.protocols.delete(protocol); },
  };
});

import {
  MapView,
  buildGridGeoJson,
  formatCoordinates,
  parseXyzUrl,
  resolutionMetersPerPixel,
  scaleBar,
} from "./geo_0302_integrar_mapa";
import { SelectionTools } from "../editing/geo_0701_brush_poligono_e_retangulo";
import { createDefaultLayers, registerLayer, selectBase, setOpacity, setVisible } from "./geo_0305_painel_de_camadas";
import { createCustomTileSource, CustomTileAccessError } from "../catalog/geo_0304_adicionar_wms_wmts_xyz_customizado";
import { ShellStyles } from "../platform/geo_0301_criar_app_web";

interface Manifest {
  relative_tolerance: number;
  resolutions: { zoom: number; latitude: number; meters_per_pixel: number }[];
  scale_bars: { resolution: number; distance_m: number; width_px: number; label: string }[];
  coordinates: { lon: number; lat: number; text: string }[];
}

const MANIFEST_REL = "tests/fixtures/geo/geo-0302/manifest.json";
const manifestPath = [resolve(process.cwd(), "../..", MANIFEST_REL), resolve(process.cwd(), MANIFEST_REL)].find(
  (candidate) => existsSync(candidate),
);
if (manifestPath === undefined) {
  throw new Error("manifest GEO-0302 não encontrado");
}
const manifest = JSON.parse(readFileSync(manifestPath, "utf-8")) as Manifest;

function close(actual: number, expected: number) {
  expect(Math.abs(actual - expected)).toBeLessThanOrEqual(manifest.relative_tolerance * Math.abs(expected));
}

interface Fake {
  emit: (name: string, event?: MapEvent) => void;
  visibility: Map<string, string>;
  paint: Map<string, unknown>;
  moves: string[];
  layerIds: string[];
  removed: boolean;
  sources: Map<string, { tiles: string[]; setTiles: ReturnType<typeof vi.fn> }>;
}
const lastMap = () => state.instances[state.instances.length - 1] as Fake;

beforeEach(() => {
  state.instances.length = 0;
  state.options.length = 0;
  state.order.length = 0;
  state.setWorkerUrl.mockReset();
  state.setWorkerUrl.mockImplementation(() => { state.order.push("worker"); });
  state.fail = false;
});

it("reads theme tokens at startup and repaints the loaded map in place", async () => {
  const root = document.documentElement;
  root.dataset.theme = "light";
  const { unmount } = render(<><ShellStyles /><MapView /></>);
  try {
    await waitFor(() => {
      const layers = state.options[0]?.style.layers;
      expect(layers?.find(({ id }) => id === "geo-background")?.paint).toMatchObject({
        "background-color": "#e8edf2",
        "background-color-transition": { duration: 0, delay: 0 },
      });
      expect(layers?.find(({ id }) => id === "geo-grid")?.paint).toMatchObject({
        "line-color": "#4a5565",
        "line-color-transition": { duration: 0, delay: 0 },
      });
    });
    const map = lastMap();
    act(() => { map.emit("load"); });
    root.dataset.theme = "dark";
    await waitFor(() => {
      expect(map.paint.get("geo-background:background-color")).toBe("#18222C");
      expect(map.paint.get("geo-grid:line-color")).toBe("#9AA6B4");
    });
    expect(state.instances).toHaveLength(1);
  } finally {
    unmount();
    root.removeAttribute("data-theme");
  }
});

it("liga a fonte da sessão ao mapa existente e libera a camada, a fonte e o protocolo", async () => {
  const defaults = createDefaultLayers(false);
  const { rerender, unmount } = render(<MapView layers={defaults} />);
  await waitFor(() => { expect(state.instances).toHaveLength(1); });
  const map = lastMap();
  act(() => { map.emit("load"); });
  expect(state.protocols.size).toBe(0);

  const id = "geo-custom-1";
  const layers = registerLayer(defaults, { id, nome: "Cartografia", tipo: "overlay", visivel: true, ordem: 3, opacidade: 0.4, removivel: true });
  const source = createCustomTileSource({ url: "https://example.com/{z}/{x}/{y}", type: "XYZ" });
  rerender(<MapView layers={layers} customSources={new Map([[id, source]])} />);
  expect(lastMap()).toBe(map);
  const [protocol] = state.protocols.keys();
  const raster = map.sources.get(id);
  const tileTemplate = `${protocol ?? ""}://geo-custom-1/{z}/{y}/{x}`;
  expect(raster?.tiles).toEqual([tileTemplate]);
  expect(map.paint.get(`${id}:raster-opacity`)).toBe(0.4);

  act(() => { map.emit("error", { sourceId: id, error: new CustomTileAccessError("dados internos") }); });
  expect(screen.getByRole("alert")).toHaveTextContent("A fonte recusou o acesso. Confira a autenticação. (https://example.com)");
  await userEvent.click(screen.getByRole("button", { name: "Tentar novamente: Cartografia" }));
  expect(raster?.setTiles).toHaveBeenCalledWith([tileTemplate]);
  expect(screen.getByRole("status")).toHaveTextContent("Carregando imagens");

  rerender(<MapView layers={defaults} customSources={new Map()} />);
  expect(map.layerIds).not.toContain(id);
  expect(map.sources.has(id)).toBe(false);
  const loader = state.protocols.get(protocol ?? "");
  expect(loader).toBeDefined();
  await expect(loader?.({ url: `${protocol ?? ""}://geo-custom-1/1/0/0` }, new AbortController())).rejects.toThrow("Fonte de mapa indisponível");
  unmount();
  expect(state.protocols.size).toBe(0);
});

describe("pure functions vs Python-generated manifest", () => {
  it("matches resolution", () => {
    for (const c of manifest.resolutions) close(resolutionMetersPerPixel(c.zoom, c.latitude), c.meters_per_pixel);
  });
  it("matches scale bars", () => {
    for (const c of manifest.scale_bars) {
      const bar = scaleBar(c.resolution);
      close(bar.distanceM, c.distance_m);
      close(bar.widthPx, c.width_px);
      expect(bar.label).toBe(c.label);
    }
  });
  it("matches coordinate text", () => {
    for (const c of manifest.coordinates) expect(formatCoordinates(c.lon, c.lat)).toBe(c.text);
  });
  it("rejects invalid inputs", () => {
    expect(() => resolutionMetersPerPixel(Number.NaN, 0)).toThrow(RangeError);
    expect(() => scaleBar(0)).toThrow(RangeError);
  });
});

describe("parseXyzUrl", () => {
  it("accepts only absolute https templates", () => {
    expect(parseXyzUrl("https://tiles.example.com/{z}/{x}/{y}.png")).toBe("https://tiles.example.com/{z}/{x}/{y}.png");
    for (const bad of [
      undefined,
      "",
      "http://tiles.example.com/{z}/{x}/{y}.png",
      "//tiles.example.com/{z}/{x}/{y}.png",
      "javascript:alert(1)",
      "data:text/plain,{z}{x}{y}",
      "https://user:pw@tiles.example.com/{z}/{x}/{y}.png",
      "https://tiles.example.com/tile.png",
    ]) {
      expect(parseXyzUrl(bad)).toBeUndefined();
    }
  });
});

describe("buildGridGeoJson", () => {
  it("generates lines every 10 degrees", () => {
    const grid = buildGridGeoJson();
    expect(grid.features).toHaveLength(37 + 17);
  });
});

describe("MapView", () => {
  it("renders controls, scale and persistent CRS label", async () => {
    render(<MapView />);
    await waitFor(() => { expect(state.instances).toHaveLength(1); });
    expect(screen.getByRole("button", { name: "Aproximar" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Afastar" })).toBeInTheDocument();
    expect(screen.getByTestId("scale-bar")).toHaveTextContent(/\d+ (m|km)/);
    expect(screen.getByTestId("cursor-readout")).toHaveTextContent("—");
    expect(screen.getByTestId("cursor-readout")).toHaveTextContent("EPSG:4326");
    expect(state.options[0]).toMatchObject({ attributionControl: false });
  });

  it("zooms with buttons, updates scale and announces zoom politely", async () => {
    render(<MapView />);
    await waitFor(() => { expect(state.instances).toHaveLength(1); });
    const before = screen.getByTestId("scale-bar").textContent;
    await userEvent.click(screen.getByRole("button", { name: "Aproximar" }));
    expect(screen.getByTestId("zoom-live")).toHaveTextContent("Zoom 4.0");
    expect(screen.getByTestId("zoom-live")).toHaveAttribute("aria-live", "polite");
    expect(screen.getByTestId("scale-bar").textContent).not.toBe(before);
    await userEvent.click(screen.getByRole("button", { name: "Afastar" }));
    expect(screen.getByTestId("zoom-live")).toHaveTextContent("Zoom 3.0");
  });

  it("shows cursor coordinates and a dash after leaving", async () => {
    render(<MapView />);
    await waitFor(() => { expect(state.instances).toHaveLength(1); });
    act(() => { lastMap().emit("mousemove", { lngLat: { lng: -46.633309, lat: -23.55052 } }); });
    expect(screen.getByTestId("cursor-readout")).toHaveTextContent("-46.63331, -23.55052");
    act(() => { lastMap().emit("mouseout"); });
    expect(screen.getByTestId("cursor-readout")).toHaveTextContent("—");
  });

  it("has no XYZ layer without env and applies the layer state from props", async () => {
    const layers = createDefaultLayers(false);
    const { rerender } = render(<MapView layers={layers} />);
    await waitFor(() => { expect(state.instances).toHaveLength(1); });
    expect(screen.queryByRole("combobox")).toBeNull();
    expect(lastMap().layerIds).not.toContain("geo-xyz");
    rerender(<MapView layers={setVisible(setOpacity(layers, "geo-grid", 0.4), "geo-grid", true)} />);
    expect(lastMap().visibility.get("geo-grid")).toBe("visible");
    expect(lastMap().paint.get("geo-grid:line-opacity")).toBe(0.4);
  });

});

describe("MapView selectionLayer", () => {
  it("entrega um adaptador estável entre renders", async () => {
    const seen: unknown[] = [];
    const layer = (map: unknown) => { seen.push(map); return null; };
    const { rerender } = render(<MapView selectionLayer={layer} />);
    await waitFor(() => { expect(state.instances).toHaveLength(1); });
    rerender(<MapView selectionLayer={layer} />);
    expect(seen.length).toBeGreaterThan(1);
    expect(new Set(seen).size).toBe(1);
  });

  it("sem ferramenta ativa o SelectionTools não captura eventos do mapa", async () => {
    render(<MapView selectionLayer={(map) => <SelectionTools map={map} />} />);
    await waitFor(() => { expect(state.instances).toHaveLength(1); });
    const root = screen.getByTestId("selection-tools");
    expect(getComputedStyle(root).position).toBe("absolute");
    expect(getComputedStyle(root).pointerEvents).toBe("none");
    expect(getComputedStyle(screen.getByTestId("selection-surface")).pointerEvents).toBe("none");
  });
});

describe("MapView layers and errors", () => {
  it("offers the XYZ layer only for a valid https URL and never prints it", async () => {
    const url = "https://tiles.example.com/{z}/{x}/{y}.png?token=segredo";
    render(<MapView xyzUrl={url} />);
    await waitFor(() => { expect(state.instances).toHaveLength(1); });
    expect(lastMap().layerIds).toContain("geo-xyz");
    expect(document.body.textContent).not.toContain("segredo");
    const layers = selectBase(createDefaultLayers(true), "geo-xyz");
    cleanup();
    render(<MapView xyzUrl={url} layers={layers} />);
    await waitFor(() => { expect(state.instances).toHaveLength(2); });
    act(() => { lastMap().emit("load"); });
    expect(lastMap().visibility.get("geo-xyz")).toBe("visible");
    expect(lastMap().moves).toEqual(["geo-background", "geo-xyz", "geo-grid"]);
  });

  it("ignores an insecure XYZ URL", async () => {
    render(<MapView xyzUrl="http://tiles.example.com/{z}/{x}/{y}.png" />);
    await waitFor(() => { expect(state.instances).toHaveLength(1); });
    expect(lastMap().layerIds).not.toContain("geo-xyz");
  });

  it("shows a friendly alert when WebGL is unavailable and keeps readout/controls", async () => {
    state.fail = true;
    render(<MapView />);
    expect(await screen.findByRole("alert")).toHaveTextContent("WebGL");
    expect(screen.getByTestId("cursor-readout")).toHaveTextContent("EPSG:4326");
  });

  it("shows a generic message on tile errors and removes the map on unmount", async () => {
    const { unmount } = render(<MapView />);
    await waitFor(() => { expect(state.instances).toHaveLength(1); });
    const map = lastMap();
    act(() => { map.emit("error", { sourceId: "geo-xyz", error: new Error("falha") }); });
    expect(screen.getByRole("alert")).toHaveTextContent("não puderam ser carregadas");
    unmount();
    expect(map.removed).toBe(true);
  });
});

describe("Regressões do worker e do banner do mapa", () => {
  it("configura a URL do worker antes de criar o mapa", async () => {
    render(<MapView />);
    await waitFor(() => { expect(state.instances).toHaveLength(1); });
    expect(state.setWorkerUrl).toHaveBeenCalledTimes(1);
    expect(state.setWorkerUrl).toHaveBeenCalledWith(expect.stringMatching(/maplibre-gl-worker\.mjs$/));
    expect(state.order).toEqual(["worker", "map"]);
  });

  it("não mostra o banner para erros sem sourceId", async () => {
    render(<MapView />);
    await waitFor(() => { expect(state.instances).toHaveLength(1); });
    act(() => { lastMap().emit("error"); });
    expect(screen.queryByRole("alert")).toBeNull();
  });

  it("mostra o banner para erro de tile e o limpa ao trocar a camada base", async () => {
    const xyzUrl = "https://tiles.example.com/{z}/{x}/{y}.png";
    const layers = selectBase(createDefaultLayers(true), "geo-xyz");
    const { rerender } = render(<MapView xyzUrl={xyzUrl} layers={layers} />);
    await waitFor(() => { expect(state.instances).toHaveLength(1); });
    act(() => { lastMap().emit("error", { sourceId: "geo-xyz", error: new Error("falha") }); });
    expect(screen.getByRole("alert")).toHaveTextContent("não puderam ser carregadas");
    rerender(<MapView xyzUrl={xyzUrl} layers={selectBase(createDefaultLayers(true), "geo-background")} />);
    expect(screen.queryByRole("alert")).toBeNull();
  });

  it("mantém o erro de tile ao renderizar novamente e ao alterar uma sobreposição", async () => {
    const xyzUrl = "https://tiles.example.com/{z}/{x}/{y}.png";
    const layers = selectBase(createDefaultLayers(true), "geo-xyz");
    const { rerender } = render(<MapView xyzUrl={xyzUrl} layers={layers} />);
    await waitFor(() => { expect(state.instances).toHaveLength(1); });
    const map = lastMap();
    act(() => { map.emit("error", { sourceId: "geo-xyz", error: new Error("falha") }); });
    expect(await screen.findByRole("alert")).toHaveTextContent("não puderam ser carregadas");

    act(() => { rerender(<MapView xyzUrl={xyzUrl} layers={[...layers]} />); });
    expect(await screen.findByRole("alert")).toHaveTextContent("não puderam ser carregadas");

    const withGrid = setVisible(setOpacity(layers, "geo-grid", 0.4), "geo-grid", true);
    act(() => { rerender(<MapView xyzUrl={xyzUrl} layers={withGrid} />); });
    expect(map.paint.get("geo-grid:line-opacity")).toBe(0.4);
    expect(await screen.findByRole("alert")).toHaveTextContent("não puderam ser carregadas");

    const withFlatBase = selectBase(withGrid, "geo-background");
    act(() => { rerender(<MapView xyzUrl={xyzUrl} layers={withFlatBase} />); });
    await waitFor(() => { expect(screen.queryByRole("alert")).toBeNull(); });
  });
});

it("restaura a câmera e expõe centro, zoom e rotação reais", async () => {
  const report = vi.fn();
  render(<MapView initialView={{ center: [-50,-15], zoom: 8.5, rotation: 35 }} onViewChange={report} />);
  await waitFor(() => { expect(state.instances.length).toBeGreaterThan(0); });
  act(() => { lastMap().emit("load"); });
  expect(state.jump).toHaveBeenCalledWith({ center: [-50,-15], zoom: 8.5, bearing: 35 });
  expect(report).toHaveBeenCalledWith({ center: [-50,-15], zoom: 8.5, rotation: 35 });
  await userEvent.click(screen.getByRole("button", { name: "Aproximar" }));
  expect(report).toHaveBeenLastCalledWith({ center: [-50,-15], zoom: 9.5, rotation: 35 });
});
