import { useEffect, useRef } from "react";
import { act, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import { applyLayers, type LoadedMap } from "../projects/geo_0302_integrar_mapa";
import { useLayerRegistry, type LayerDescriptor } from "../projects/geo_0305_painel_de_camadas";
import { clampOverlayOpacity, overlayLayer } from "../raster/geo_0605_renderizar_overlay_no_mapa";
import { useComparison } from "./geo_2201_slider_antes_depois";

const source = { id: "active", nome: "Edição", template: "geo-overlay://active/{z}/{x}/{y}", maxZoom: 17 };
const sources = new Map([[source.id, source]]);
const layer = Object.freeze(overlayLayer(source, 3));

function fakeMap() {
  const events = new Map<string, () => void>();
  const emit = (name: string) => { events.get(name)?.(); };
  return {
    emit, events,
    on: vi.fn((key: string, fn: () => void) => events.set(key, fn)),
    off: vi.fn((key: string, fn: () => void) => { if (events.get(key) === fn) events.delete(key); }),
    getCenter: vi.fn(() => ({ lng: -43, lat: -22 })), getZoom: vi.fn(() => 9), getBearing: vi.fn(() => 13),
    jumpTo: vi.fn(() => { emit("move"); }), resize: vi.fn(() => { emit("resize"); }),
    dragPan: { isEnabled: vi.fn(() => true), enable: vi.fn(), disable: vi.fn() },
    getContainer: () => ({ getBoundingClientRect: () => ({ left: 10, width: 400 }) }),
    addLayer: vi.fn(), addSource: vi.fn(), removeLayer: vi.fn(), removeSource: vi.fn(),
    getLayer: vi.fn(() => true), setLayoutProperty: vi.fn(), moveLayer: vi.fn(),
    setPaintProperty: vi.fn(), remove: vi.fn(),
    setStyle: vi.fn(), getStyle: vi.fn(() => ({
      sources: { active: { tiles: [source.template], maxzoom: source.maxZoom } },
      layers: [{ id: "base" }, { id: source.id }],
    })),
  };
}

function setup() {
  const main = fakeMap();
  const before = fakeMap();
  const MapClass = vi.fn(function () { return before; });
  const loaded = { map: main, MapClass } as unknown as LoadedMap;
  const frames = new Map<number, () => void>();
  let number = 0;
  vi.stubGlobal("requestAnimationFrame", (fn: () => void) => { frames.set(++number, fn); return number; });
  vi.stubGlobal("cancelAnimationFrame", (id: number) => frames.delete(id));
  function Panel({ id }: { id: string | null }) {
    const registry = useLayerRegistry(false, [layer, { ...layer, id: "hidden", visivel: false, ordem: 4 }]);
    const previous = useRef<readonly LayerDescriptor[]>(registry.layers);
    useEffect(() => {
      applyLayers(loaded.map, registry.layers, sources, previous.current);
      previous.current = registry.layers;
    }, [registry.layers]);
    const comparison = useComparison(registry, id);
    return <>{comparison.controls}{comparison.render(loaded)}</>;
  }
  const view = render(<Panel id={source.id} />);
  const select = (id: string | null) => { view.rerender(<Panel id={id} />); };
  return { ...view, main, before, MapClass, frames, select };
}

afterEach(() => { vi.unstubAllGlobals(); });
const toggle = () => { fireEvent.click(screen.getByRole("button")); };
const opacity = () => screen.getByLabelText("Opacidade da edição");
const range = () => screen.getByLabelText("Posição da comparação");
const divider = () => screen.getByLabelText("Divisória antes e depois");

it("agrupa a pintura por frame e limita somente a edição ativa, sem mutação", () => {
  const { main, frames, unmount } = setup();
  expect(opacity()).toHaveValue("100");
  expect(opacity()).toHaveAttribute("step", "5");
  for (const value of ["25", "65", "-1", "105"]) {
    fireEvent.input(opacity(), { target: { value } });
    if (value === "25") continue;
    expect(frames.size).toBe(1);
    act(() => { frames.forEach((fn) => { fn(); }); frames.clear(); });
  }
  expect(main.setPaintProperty.mock.calls).toEqual([0.65, 0, 1].map((v) => ["active", "raster-opacity", v]));
  expect(layer.opacidade).toBe(1);
  for (const n of [NaN, Infinity, -Infinity]) expect(() => clampOverlayOpacity(n)).toThrow(RangeError);
  fireEvent.input(opacity(), { target: { value: "30" } });
  unmount();
  expect(frames.size).toBe(0);
});

it("recorta a base com as mesmas fontes e libera mapas e ouvintes ao desligar e desmontar", () => {
  const { MapClass, before, main, unmount } = setup();
  expect(screen.queryByLabelText("Posição da comparação")).toBeNull();
  toggle();
  expect(MapClass).toHaveBeenCalledWith(expect.objectContaining({
    style: { ...main.getStyle(), layers: [{ id: "base" }] },
  }));
  toggle();
  expect(before.remove).toHaveBeenCalledTimes(1);
  expect(main.events.size + before.events.size).toBe(0);
  toggle();
  unmount();
  expect(before.remove).toHaveBeenCalledTimes(2);
  expect(main.events.size + before.events.size).toBe(0);
});

it("sincroniza as duas câmeras e o resize sem realimentação", () => {
  const { main, before } = setup();
  toggle();
  main.getZoom.mockReturnValue(11);
  main.emit("move");
  expect(before.jumpTo).toHaveBeenCalledWith({ center: main.getCenter(), zoom: 11, bearing: 13 });
  expect(main.jumpTo).not.toHaveBeenCalled();
  before.getBearing.mockReturnValue(50);
  before.emit("move");
  expect(main.jumpTo).toHaveBeenCalledWith({ center: before.getCenter(), zoom: 9, bearing: 50 });
  before.emit("resize");
  expect(main.resize).toHaveBeenCalledOnce();
  expect(before.resize).not.toHaveBeenCalled();
});

it("move a divisória por teclado e mantém a posição e o recorte proporcionais", () => {
  const { container } = setup();
  toggle();
  for (const [key, value] of [["ArrowRight", 55], ["ArrowLeft", 50], ["Home", 0], ["End", 100]] as const) {
    fireEvent.keyDown(range(), { key });
    expect(divider()).toHaveAttribute("aria-valuenow", String(value));
    expect(range()).toHaveAttribute("aria-valuetext", `${String(value)}%`);
    expect(container.querySelector(".geo-before")).toHaveStyle({ clipPath: `inset(0 ${String(100 - value)}% 0 0)` });
  }
});

it("captura o ponteiro e restaura dragPan dos dois mapas", () => {
  const { main, before } = setup();
  toggle();
  const handle = divider();
  handle.setPointerCapture = vi.fn();
  fireEvent.pointerDown(handle, { pointerId: 1, button: 0, pointerType: "touch" });
  fireEvent.pointerMove(handle, { pointerId: 1, clientX: 110 });
  expect(range()).toHaveValue("25");
  fireEvent.pointerUp(handle, { pointerId: 1 });
  for (const map of [main, before]) {
    expect(map.dragPan.disable).toHaveBeenCalledOnce();
    expect(map.dragPan.enable).toHaveBeenCalledOnce();
  }
});

it("desliga e avisa sem camada ativa ou com edição oculta", () => {
  const { select, before } = setup();
  toggle();
  for (const id of [null, "hidden"]) {
    select(id);
    expect(screen.getByRole("alert")).toHaveTextContent("Exiba uma edição ativa.");
    expect(opacity()).toBeDisabled();
    expect(screen.getByRole("button")).toBeDisabled();
  }
  expect(before.remove).toHaveBeenCalledOnce();
});


it("atualiza a base sem recriar o mapa e libera recursos em caso de erro", () => {
  const { main, before, MapClass } = setup();
  toggle();
  act(() => { before.emit("load"); });
  main.getStyle.mockReturnValue({ ...main.getStyle(), layers: [{ id: "xyz" }, { id: source.id }] });
  main.emit("styledata");
  expect(before.setStyle).toHaveBeenCalledWith({ ...main.getStyle(), layers: [{ id: "xyz" }] });
  expect(MapClass).toHaveBeenCalledOnce();
  act(() => { before.emit("error"); });
  expect(before.remove).toHaveBeenCalledOnce();
  expect(screen.getByRole("alert")).toHaveTextContent("Falha na comparação.");
});
