import { existsSync, readFileSync } from "node:fs";
import { resolve } from "node:path";
import { act, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";

type Handler = (event: { lngLat: { lng: number; lat: number } }) => void;

const state = vi.hoisted(() => ({
  instances: [] as unknown[],
  fail: false,
  options: [] as Record<string, unknown>[],
}));

vi.mock("maplibre-gl", () => {
  class FakeMap {
    handlers = new Map<string, Handler[]>();
    visibility = new Map<string, string>();
    zoom = 3;
    removed = false;
    layerIds: string[];
    constructor(options: { style: { layers: { id: string }[] } } & Record<string, unknown>) {
      if (state.fail) {
        throw new Error("WebGL indisponível");
      }
      state.options.push(options);
      this.layerIds = options.style.layers.map((layer) => layer.id);
      state.instances.push(this);
    }
    on(name: string, handler: Handler) {
      this.handlers.set(name, [...(this.handlers.get(name) ?? []), handler]);
    }
    emit(name: string, event: { lngLat: { lng: number; lat: number } } = { lngLat: { lng: 0, lat: 0 } }) {
      for (const handler of this.handlers.get(name) ?? []) handler(event);
    }
    getZoom() { return this.zoom; }
    getCenter() { return { lng: -50, lat: -15 }; }
    zoomIn() { this.zoom += 1; this.emit("move"); this.emit("zoomend"); }
    zoomOut() { this.zoom -= 1; this.emit("move"); this.emit("zoomend"); }
    getLayer(id: string) { return this.layerIds.includes(id) ? { id } : undefined; }
    setLayoutProperty(...args: string[]) { this.visibility.set(args[0] ?? "", args[2] ?? ""); }
    isStyleLoaded() { return true; }
    remove() { this.removed = true; }
  }
  return { Map: FakeMap };
});

import {
  MapView,
  buildGridGeoJson,
  formatCoordinates,
  parseXyzUrl,
  resolutionMetersPerPixel,
  scaleBar,
} from "./geo_0302_integrar_mapa";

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
  emit: (name: string, event?: { lngLat: { lng: number; lat: number } }) => void;
  visibility: Map<string, string>;
  layerIds: string[];
  removed: boolean;
}
const lastMap = () => state.instances[state.instances.length - 1] as Fake;

beforeEach(() => {
  state.instances.length = 0;
  state.options.length = 0;
  state.fail = false;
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

  it("switches offline layers and has no XYZ layer without env", async () => {
    render(<MapView />);
    await waitFor(() => { expect(state.instances).toHaveLength(1); });
    const select = screen.getByRole("combobox", { name: "Camada" });
    expect([...select.querySelectorAll("option")].map((o) => o.textContent)).toEqual(["Fundo plano", "Grade de referência"]);
    expect(lastMap().layerIds).not.toContain("geo-xyz");
    await userEvent.selectOptions(select, "grid");
    expect(lastMap().visibility.get("geo-grid")).toBe("visible");
    await userEvent.selectOptions(select, "flat");
    expect(lastMap().visibility.get("geo-grid")).toBe("none");
  });

});

describe("MapView layers and errors", () => {
  it("offers the XYZ layer only for a valid https URL and never prints it", async () => {
    const url = "https://tiles.example.com/{z}/{x}/{y}.png?token=segredo";
    render(<MapView xyzUrl={url} />);
    await waitFor(() => { expect(state.instances).toHaveLength(1); });
    expect(lastMap().layerIds).toContain("geo-xyz");
    const select = screen.getByRole("combobox", { name: "Camada" });
    expect(select).toHaveTextContent("tiles.example.com");
    expect(document.body.textContent).not.toContain("segredo");
    await userEvent.selectOptions(select, "xyz");
    expect(lastMap().visibility.get("geo-xyz")).toBe("visible");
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
    expect(screen.getByRole("combobox", { name: "Camada" })).toBeInTheDocument();
  });

  it("shows a generic message on tile errors and removes the map on unmount", async () => {
    const { unmount } = render(<MapView />);
    await waitFor(() => { expect(state.instances).toHaveLength(1); });
    const map = lastMap();
    act(() => { map.emit("error"); });
    expect(screen.getByRole("alert")).toHaveTextContent("não puderam ser carregadas");
    unmount();
    expect(map.removed).toBe(true);
  });
});
