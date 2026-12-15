import { existsSync, readFileSync } from "node:fs";
import { resolve } from "node:path";
import { act, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import type { AddProtocolAction, RasterLayerSpecification, RasterSourceSpecification } from "maplibre-gl";
import { expect, it, vi } from "vitest";
import { MapView, TILE_ERROR_TEXT } from "../projects/geo_0302_integrar_mapa";
import { LayerPanel, selectBase, useLayerRegistry, type LayerDescriptor } from "../projects/geo_0305_painel_de_camadas";
import {
  OVERLAY_ERROR_TEXT, clampOverlayOpacity, overlayLayer, overlayTileTemplate,
  type OverlayTileSource,
} from "./geo_0605_renderizar_overlay_no_mapa";

const state = vi.hoisted(() => ({
  map: undefined as FakeMap | undefined,
  protocols: new Map<string, AddProtocolAction>(),
}));

type EventData = { sourceId: string; error: unknown };

class FakeMap {
  readonly handlers = new Map<string, ((event?: EventData) => void)[]>();
  readonly sources = new Map<string, RasterSourceSpecification>();
  readonly visibility = new Map<string, unknown>();
  readonly opacity = new Map<string, unknown>();
  readonly order: string[];

  constructor({ style }: { style: { layers: { id: string }[] } }) {
    this.order = style.layers.map(({ id }) => id);
    state.map = this;
  }

  on(name: string, handler: (event?: EventData) => void) {
    this.handlers.set(name, [...(this.handlers.get(name) ?? []), handler]);
  }

  emit(name: string, event?: EventData) {
    for (const handler of this.handlers.get(name) ?? []) handler(event);
  }

  getZoom() { return 3; }
  getCenter() { return { lat: 0 }; }
  getLayer(id: string) { return this.order.includes(id) ? { id } : undefined; }
  addSource(id: string, source: RasterSourceSpecification) { this.sources.set(id, source); }
  addLayer(layer: RasterLayerSpecification) {
    this.order.push(layer.id);
    this.visibility.set(layer.id, layer.layout?.visibility);
    this.opacity.set(layer.id, layer.paint?.["raster-opacity"]);
  }

  moveLayer(id: string) { this.order.push(...this.order.splice(this.order.indexOf(id), 1)); }
  setLayoutProperty(id: string, property: string, value: string) {
    if (property === "visibility") this.visibility.set(id, value);
  }
  setPaintProperty(id: string, property: string, value: number) {
    if (property === "raster-opacity") this.opacity.set(id, value);
  }

  readonly setTiles = vi.fn();
  getSource(id: string) {
    return this.sources.has(id) ? { setTiles: this.setTiles } : undefined;
  }

  remove() { this.emit("remove"); }
}

vi.mock("maplibre-gl", () => ({
  Map: FakeMap,
  setWorkerUrl: vi.fn(),
  addProtocol: (id: string, load: AddProtocolAction) => { state.protocols.set(id, load); },
  removeProtocol: (id: string) => { state.protocols.delete(id); },
}));

interface Manifest {
  project_id: string;
  overlay_id: string;
  default_template: string;
  configured_prefix: string;
  configured_template: string;
  tile_size: number;
  tile: { z: number; x: number; y: number };
  tile_url: string;
  invalid_ids: string[];
  invalid_prefixes: string[];
  opacities: [number, number][];
  non_finite_opacities: string[];
  layers: [string, LayerDescriptor["tipo"], number][];
  render_order: string[];
}
const manifest = "tests/fixtures/geo/geo-0605/manifest.json";
const manifestPath = [resolve("../..", manifest), resolve(manifest)].find((path) => existsSync(path));
if (manifestPath === undefined) throw new Error("manifest GEO-0605 não encontrado");
const vectors = JSON.parse(readFileSync(manifestPath, "utf-8")) as Manifest;
const id = vectors.overlay_id;
const overlay = { id, nome: "Overlay da edição", template: overlayTileTemplate(vectors.project_id, id) };
const xyz = "https://base.example.invalid/{z}/{x}/{y}.png";

async function loadedMap() {
  await waitFor(() => { expect(state.map).toBeDefined(); });
  const map = state.map;
  if (map === undefined) throw new Error("Mapa indisponível");
  act(() => { map.emit("load"); });
  return map;
}

it("espelha o template, a validação e o clamp do Raster", () => {
  expect(overlay.template).toBe(vectors.default_template);
  expect(overlayTileTemplate(vectors.project_id, id, vectors.configured_prefix)).toBe(vectors.configured_template);
  for (const invalid of vectors.invalid_ids) {
    expect(() => overlayTileTemplate(invalid, id)).toThrow(TypeError);
    expect(() => overlayTileTemplate(vectors.project_id, invalid)).toThrow(TypeError);
  }
  for (const prefix of vectors.invalid_prefixes) {
    expect(() => overlayTileTemplate(vectors.project_id, id, prefix)).toThrow(TypeError);
  }
  for (const [opacity, expected] of vectors.opacities) expect(clampOverlayOpacity(opacity)).toBe(expected);
  for (const value of vectors.non_finite_opacities) {
    expect(() => clampOverlayOpacity(Number(value))).toThrow(RangeError);
  }
});

function MapWithPanel({ sources }: { sources: ReadonlyMap<string, OverlayTileSource> }) {
  const registry = useLayerRegistry(true, [overlayLayer(overlay, 3)]);
  return <>
    <LayerPanel registry={registry} />
    <MapView xyzUrl={xyz} layers={selectBase(registry.layers, "geo-xyz")} overlaySources={sources} />
  </>;
}


it("reusa o painel e mantém a base embaixo ao alterar ordem, visibilidade e opacidade", async () => {
  state.map = undefined;
  const sources = new Map([[id, overlay]]);
  const layers = vectors.layers.map(([layerId, tipo, ordem]) => ({
    ...overlayLayer(overlay, ordem), id: layerId, tipo, nome: layerId === id ? overlay.nome : layerId,
  }));

  const view = render(<MapView xyzUrl={xyz} layers={layers} overlaySources={sources} />);
  const map = await loadedMap();
  expect(map.order).toEqual(vectors.render_order);
  expect(map.sources.get(id)).toMatchObject({ type: "raster", tileSize: vectors.tile_size });

  view.unmount();
  state.map = undefined;
  render(<MapWithPanel sources={sources} />);
  const interactive = await loadedMap();
  const checkBase = () => {
    expect(interactive.order.indexOf(id)).toBeGreaterThan(interactive.order.indexOf("geo-xyz"));
    expect(interactive.visibility.get("geo-xyz")).toBe("visible");
    expect(interactive.opacity.get("geo-xyz")).toBe(1);
  };
  const toggle = screen.getByRole("switch", { name: overlay.nome });
  const row = toggle.closest("li");
  if (row === null) throw new Error("Camada ausente no painel");
  const item = within(row);
  checkBase();

  fireEvent.click(item.getByRole("button", { name: "Descer" }));
  expect(interactive.order.indexOf(id)).toBeLessThan(interactive.order.indexOf("geo-grid"));
  checkBase();

  fireEvent.change(item.getByRole("slider"), { target: { value: "0.35" } });
  expect(interactive.opacity.get(id)).toBe(0.35);
  fireEvent.change(item.getByRole("slider"), { target: { value: "0" } });
  expect(interactive.opacity.get(id)).toBe(0);
  expect(interactive.visibility.get(id)).toBe("visible");
  checkBase();

  fireEvent.click(toggle);
  expect(interactive.visibility.get(id)).toBe("none");
  checkBase();
  fireEvent.click(toggle);
  expect(interactive.visibility.get(id)).toBe("visible");
  expect(interactive.opacity.get(id)).toBe(0);
  checkBase();
});

it("torna 404 transparente, agrega 503 e limpa o aviso após recuperar o tile", async () => {
  state.map = undefined;
  const fetchTile = vi.fn<typeof fetch>()
    .mockResolvedValueOnce(new Response(null, { status: 404 }))
    .mockResolvedValueOnce(new Response("detalhe privado", { status: 503 }))
    .mockRejectedValueOnce(new Error("https://storage.example.invalid/?signed=private"))
    .mockResolvedValueOnce(new Response(new Uint8Array([1, 2, 3])));
  const source: OverlayTileSource = { ...overlay, fetchTile, authorization: () => "Bearer exemplo" };
  render(<MapView overlaySources={new Map([[id, source]])} />);
  const map = await loadedMap();
  const template = map.sources.get(id)?.tiles?.[0] ?? "";
  const protocol = template.split("://")[0] ?? "";
  const loader = state.protocols.get(protocol);
  if (loader === undefined) throw new Error("Protocolo do overlay indisponível");
  const controller = new AbortController();
  const { z, x, y } = vectors.tile;
  const url = template.replace("{z}", String(z)).replace("{x}", String(x)).replace("{y}", String(y));

  const omitted = await loader({ url }, controller);
  expect(omitted.data).toEqual(new ArrayBuffer(0));
  expect(fetchTile).toHaveBeenCalledWith(vectors.tile_url, {
    cache: "no-store", credentials: "omit", redirect: "follow", referrerPolicy: "no-referrer",
    signal: controller.signal, headers: new Headers({ Authorization: "Bearer exemplo" }),
  });
  expect(screen.queryByRole("alert")).not.toBeInTheDocument();
  expect(screen.queryByText(TILE_ERROR_TEXT)).not.toBeInTheDocument();

  await act(async () => {
    for (const failure of [503, "network"]) {
      await loader({ url }, controller).catch((error: unknown) => {
        expect(error).toEqual(expect.objectContaining({ message: OVERLAY_ERROR_TEXT }));
        map.emit("error", { sourceId: id, error });
      });
      expect(fetchTile).toHaveBeenCalledTimes(failure === 503 ? 2 : 3);
    }
  });
  const alert = screen.getByRole("alert");
  expect(alert).toHaveTextContent(OVERLAY_ERROR_TEXT);
  expect(screen.queryByText(TILE_ERROR_TEXT)).not.toBeInTheDocument();
  expect(map.visibility.get("geo-background")).toBe("visible");
  expect(alert.parentElement?.querySelector(".geo-mapview__stage")).not.toContainElement(alert);

  await act(async () => { await loader({ url }, controller); });
  expect(screen.queryByRole("alert")).not.toBeInTheDocument();
});

it("GEO-1603 recarrega o mapa após publicar e mantém a fonte quando a versão repete", async () => {
  state.map = undefined;
  const first = "1".repeat(64);
  const next = "2".repeat(64);
  const template = overlayTileTemplate(vectors.project_id, id, "/api/v1");
  const publish = (version: string) => new Response(JSON.stringify({
    asset_id: id, project_id: vectors.project_id, url: template, version, max_zoom: 7,
  }));
  const http = vi.fn<typeof fetch>()
    .mockResolvedValueOnce(publish(first))
    .mockResolvedValueOnce(publish(next))
    .mockResolvedValueOnce(publish(next));
  vi.stubGlobal("fetch", http);
  try {
    const { publishOverlayTiles } = await import("./geo_0605_renderizar_overlay_no_mapa");
    const source = await publishOverlayTiles(vectors.project_id, id);
    const layers = [overlayLayer(source, 0)];
    const view = render(<MapView layers={layers} overlaySources={new Map([[id, source]])} />);
    const map = await loadedMap();
    expect(map.sources.get(id)?.tiles?.[0]).toContain(`?version=${first}`);
    const updated = await publishOverlayTiles(vectors.project_id, id);
    view.rerender(<MapView layers={layers} overlaySources={new Map([[id, updated]])} />);
    const setTiles = map.setTiles;
    expect(setTiles).toHaveBeenCalledTimes(1);
    expect(setTiles).toHaveBeenCalledWith([expect.stringContaining(`?version=${next}`)]);
    const repeated = await publishOverlayTiles(vectors.project_id, id);
    view.rerender(<MapView layers={layers} overlaySources={new Map([[id, repeated]])} />);
    expect(setTiles).toHaveBeenCalledTimes(1);
    expect(http).toHaveBeenCalledWith(`/api/v1/overlays/${id}/publish`, expect.objectContaining({
      method: "POST", body: JSON.stringify({ project_id: vectors.project_id }),
    }));
  } finally {
    vi.unstubAllGlobals();
  }
});
