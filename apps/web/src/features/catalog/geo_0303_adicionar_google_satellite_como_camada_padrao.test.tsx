import { existsSync, readFileSync } from "node:fs";
import { resolve } from "node:path";
import { act, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import type { AddProtocolAction } from "maplibre-gl";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import HomePage from "../../app/page";
import { createDefaultLayers, SATELLITE_LAYER_ID, selectBase } from "../projects/geo_0305_painel_de_camadas";
import type { LayerDescriptor } from "../projects/geo_0305_painel_de_camadas";
import { loadSatelliteTile, parseSatelliteUrl } from "./geo_0303_adicionar_google_satellite_como_camada_padrao";

type OracleLayer = Omit<LayerDescriptor, "indisponibilidade"> & { indisponibilidade: string | null };

interface Manifest {
  relative_tolerance: number;
  configured: OracleLayer;
  unconfigured: OracleLayer;
  cases: { input: unknown; template: string | null }[];
}

const manifestPath = "tests/fixtures/geo/geo-0303/manifest.json";
const workspaceManifest = resolve(process.cwd(), manifestPath);
const manifest = JSON.parse(readFileSync(
  existsSync(workspaceManifest) ? workspaceManifest : resolve(process.cwd(), "../..", manifestPath), "utf-8",
)) as Manifest;
const template = manifest.cases.find((entry) => entry.template?.includes("?key="))?.template ?? "";

interface MapOptions {
  style: { sources: Record<string, { tiles: string[] }> };
  maxTileCacheSize?: number;
}

const mock = vi.hoisted(() => ({
  options: vi.fn<(options: MapOptions) => void>(),
  addProtocol: vi.fn<(scheme: string, handler: AddProtocolAction) => void>(),
  setWorkerUrl: vi.fn(),
  setTiles: vi.fn(),
  setLayoutProperty: vi.fn(),
  events: new Map<string, (event?: { sourceId: string }) => void>(),
}));

vi.mock("maplibre-gl", () => ({
  addProtocol: mock.addProtocol,
  setWorkerUrl: mock.setWorkerUrl,
  Map: class {
    constructor(options: MapOptions) { mock.options(options); }
    on(name: string, handler: (event?: { sourceId: string }) => void) { mock.events.set(name, handler); }
    getSource() { return { setTiles: mock.setTiles }; }
    getLayer(id: string) { return { id }; }
    setLayoutProperty = mock.setLayoutProperty;
    setPaintProperty() { /* noop */ }
    moveLayer() { /* noop */ }
    remove() { /* noop */ }
  },
}));

beforeEach(() => {
  vi.clearAllMocks();
  mock.events.clear();
  vi.stubEnv("NEXT_PUBLIC_GEO_BASE_XYZ_URL", "");
  vi.stubEnv("NEXT_PUBLIC_GEO_GOOGLE_SATELLITE_URL", "");
});

afterEach(() => {
  vi.unstubAllEnvs();
  vi.restoreAllMocks();
});

describe("paridade com o oráculo Python", () => {
  it.each(manifest.cases)("valida $input", ({ input, template }) => {
    const actual = parseSatelliteUrl(input);
    expect(actual ?? null).toBe(template);
    const layers = createDefaultLayers(false, actual !== undefined);
    const layer = layers.find((item) => item.id === SATELLITE_LAYER_ID);
    if (layer === undefined) throw new Error("Camada satélite ausente do registro");
    const { opacidade, ordem, indisponibilidade, ...descriptor } = actual === undefined ? manifest.unconfigured : manifest.configured;
    expect(layer).toMatchObject(descriptor);
    expect(layer.indisponibilidade ?? null).toBe(indisponibilidade);
    for (const [value, expected] of [[layer.opacidade, opacidade], [layer.ordem, ordem]] as const) {
      expect(Math.abs(value - expected)).toBeLessThanOrEqual(manifest.relative_tolerance * Math.abs(expected));
    }
    expect(layers.filter((item) => item.tipo === "base" && item.visivel)).toHaveLength(1);
  });
});

it.each(["", "http://tiles.example.com/{z}/{x}/{y}.png"])("mantém o fundo plano sem fazer requisições de tiles (%s)", async (url) => {
  vi.stubEnv("NEXT_PUBLIC_GEO_GOOGLE_SATELLITE_URL", url);
  const fetchSpy = vi.spyOn(globalThis, "fetch").mockResolvedValueOnce(Response.json([
    { project_id: "45f58fb1-d22e-41f4-a619-421763d56cf0", name: "Projeto local", archived_at: null },
  ])).mockResolvedValueOnce(new Response(null, { status: 404 })).mockResolvedValueOnce(Response.json({ session_id: crypto.randomUUID(), version: 1, active_revision_id: null, layers: [] }));
  const xhrSpy = vi.spyOn(XMLHttpRequest.prototype, "open");
  render(<HomePage />);
  await waitFor(() => { expect(mock.options).toHaveBeenCalledOnce(); });
  const radio = screen.getByRole("radio", { name: manifest.unconfigured.nome });
  expect(radio).toBeDisabled();
  expect(radio).toHaveAttribute("aria-disabled", "true");
  expect(radio).toHaveAccessibleDescription(manifest.unconfigured.indisponibilidade ?? "");
  await userEvent.click(radio);
  expect(screen.getByRole("radio", { name: "Fundo plano" })).toBeChecked();
  const layers = createDefaultLayers(false);
  expect(selectBase(layers, SATELLITE_LAYER_ID)).toBe(layers);
  expect(screen.queryAllByText(manifest.unconfigured.termos ?? "")).toHaveLength(0);
  expect(screen.queryByText(manifest.unconfigured.atribuicao ?? "")).not.toBeInTheDocument();
  expect(mock.options.mock.calls[0]?.[0].style.sources).not.toHaveProperty(SATELLITE_LAYER_ID);
  expect(mock.addProtocol).not.toHaveBeenCalled();
  expect(fetchSpy.mock.calls.map(([url]) => url)).toEqual([
    "/api/v1/projects", "/api/v1/projects/45f58fb1-d22e-41f4-a619-421763d56cf0/scenario", "/api/v1/projects/45f58fb1-d22e-41f4-a619-421763d56cf0/edit-session",
  ]);
  expect(xhrSpy).not.toHaveBeenCalled();
});

it("ativa a base configurada, atribui imagens e permite tentar novamente após falha", async () => {
  vi.stubEnv("NEXT_PUBLIC_GEO_GOOGLE_SATELLITE_URL", template);
  const { container } = render(<HomePage />);
  await waitFor(() => { expect(mock.options).toHaveBeenCalledOnce(); });
  const mapOptions = mock.options.mock.calls[0]?.[0];
  const tiles = mapOptions?.style.sources[SATELLITE_LAYER_ID]?.tiles;
  expect(tiles).toEqual([template.replace("https://", "geo-satellite://")]);
  expect(mapOptions?.maxTileCacheSize).toBe(0);
  expect(mock.addProtocol).toHaveBeenCalledWith("geo-satellite", loadSatelliteTile);

  const radio = screen.getByRole("radio", { name: manifest.configured.nome });
  expect(radio).toBeChecked();
  expect(screen.getAllByText(manifest.configured.termos ?? "")).toHaveLength(1);
  expect(screen.getByText(manifest.configured.atribuicao ?? "")).toBeVisible();
  expect(screen.getByText("Carregando imagens do mapa…")).toBeVisible();
  act(() => { mock.events.get("error")?.({ sourceId: SATELLITE_LAYER_ID }); });
  act(() => { mock.events.get("idle")?.(); });
  expect(screen.getByRole("alert")).toHaveTextContent("Algumas imagens do mapa não puderam ser carregadas.");
  expect(container).not.toHaveTextContent("key=example");
  for (const node of container.querySelectorAll("*")) {
    expect([...node.attributes].some(({ value }) => value.includes("key=example"))).toBe(false);
  }
  await userEvent.click(screen.getByRole("button", { name: "Tentar novamente" }));
  expect(mock.setTiles).toHaveBeenCalledWith(tiles);
  expect(screen.queryByRole("alert")).not.toBeInTheDocument();
  expect(screen.getByText("Carregando imagens do mapa…")).toBeVisible();
  act(() => { mock.events.get("idle")?.(); });
  expect(screen.queryByText("Carregando imagens do mapa…")).not.toBeInTheDocument();

  await userEvent.click(screen.getByRole("radio", { name: "Fundo plano" }));
  expect(screen.queryByText(manifest.configured.atribuicao ?? "")).not.toBeInTheDocument();
  expect(mock.setLayoutProperty).toHaveBeenCalledWith(SATELLITE_LAYER_ID, "visibility", "none");
  expect(screen.getByTestId("layers-live")).toHaveTextContent("Camada base: Fundo plano");
  await userEvent.click(radio);
  expect(mock.setLayoutProperty).toHaveBeenCalledWith(SATELLITE_LAYER_ID, "visibility", "visible");
  expect(screen.getByTestId("layers-live")).toHaveTextContent(`Camada base: ${manifest.configured.nome}`);
});

it("limpa a falha do satélite ao selecionar o fundo plano e ignora erros tardios", async () => {
  vi.stubEnv("NEXT_PUBLIC_GEO_GOOGLE_SATELLITE_URL", template);
  render(<HomePage />);
  await waitFor(() => { expect(mock.events.has("error")).toBe(true); });
  const satelliteError = () => { mock.events.get("error")?.({ sourceId: SATELLITE_LAYER_ID }); };

  act(satelliteError);
  expect(screen.getByRole("alert")).toHaveTextContent("Algumas imagens do mapa não puderam ser carregadas.");
  await userEvent.click(screen.getByRole("radio", { name: "Fundo plano" }));
  expect(screen.queryByRole("alert")).not.toBeInTheDocument();

  act(satelliteError);
  expect(screen.queryByRole("alert")).not.toBeInTheDocument();
  await userEvent.click(screen.getByRole("radio", { name: manifest.configured.nome }));
  expect(screen.queryByRole("alert")).not.toBeInTheDocument();
  act(satelliteError);
  expect(screen.getByRole("button", { name: "Tentar novamente" })).toBeVisible();
});

it("solicita somente o tile HTTPS e sanitiza erros da rede", async () => {
  const url = template.replace("{z}", "3").replace("{x}", "2").replace("{y}", "4");
  const tile = { url: url.replace("https://", "geo-satellite://") };
  const abort = new AbortController();
  const fetchSpy = vi.spyOn(globalThis, "fetch").mockResolvedValueOnce(new Response(new Uint8Array([1])));
  const response = await loadSatelliteTile(tile, abort);
  expect(new Uint8Array(response.data as ArrayBuffer)).toEqual(new Uint8Array([1]));
  expect(fetchSpy).toHaveBeenCalledExactlyOnceWith(url, {
    cache: "no-store", credentials: "omit", redirect: "error",
    referrerPolicy: "strict-origin-when-cross-origin", signal: abort.signal,
  });

  fetchSpy.mockRejectedValueOnce(new Error(url));
  await expect(loadSatelliteTile(tile, abort)).rejects.toThrow(
    /^Não foi possível carregar a imagem do mapa\.$/,
  );
});
