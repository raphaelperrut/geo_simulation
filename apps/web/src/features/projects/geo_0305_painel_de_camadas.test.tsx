import { fireEvent, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

import {
  LayerPanel,
  clampOpacity,
  createDefaultLayers,
  isLayerDescriptor,
  moveOverlay,
  registerLayer,
  selectBase,
  setOpacity,
  setVisible,
  useLayerRegistry,
} from "./geo_0305_painel_de_camadas";
import type { LayerDescriptor } from "./geo_0305_painel_de_camadas";

const extra: LayerDescriptor = { id: "geo-extra", nome: "Camada extra", tipo: "overlay", visivel: true, opacidade: 1, ordem: 3 };

function Harness({ xyz = false, withExtra = false, satellite = false }: {
  xyz?: boolean; withExtra?: boolean; satellite?: boolean;
}) {
  const registry = useLayerRegistry(xyz, withExtra ? [extra] : [], satellite);
  return <LayerPanel registry={registry} />;
}

describe("modelo e registro", () => {
  it("valida o tipo e clampa a opacidade", () => {
    expect(isLayerDescriptor(extra)).toBe(true);
    expect(isLayerDescriptor({ ...extra, tipo: "outro" })).toBe(false);
    expect(isLayerDescriptor({ ...extra, opacidade: 1.5 })).toBe(false);
    expect(isLayerDescriptor(null)).toBe(false);
    expect(clampOpacity(-1)).toBe(0);
    expect(clampOpacity(2)).toBe(1);
    expect(clampOpacity(Number.NaN)).toBe(1);
    expect(setOpacity(createDefaultLayers(false), "geo-grid", 9).find((l) => l.id === "geo-grid")?.opacidade).toBe(1);
  });

  it("classifica as camadas existentes; XYZ só quando configurada", () => {
    const sem = createDefaultLayers(false);
    expect(sem.map((l) => [l.nome, l.tipo])).toEqual([["Fundo plano", "base"], ["Google Satellite", "base"], ["Grade de referência", "overlay"]]);
    const com = createDefaultLayers(true);
    expect(com.map((l) => l.id)).toEqual(["geo-background", "geo-xyz", "geo-google-satellite", "geo-grid"]);
  });

  it("rejeita id duplicado e camada inválida", () => {
    const layers = createDefaultLayers(false);
    expect(() => registerLayer(layers, layers[0] as LayerDescriptor)).toThrow();
    expect(() => registerLayer(layers, { ...extra, nome: "" })).toThrow();
  });

  it("mantém sempre uma base ativa e ignora ids inválidos", () => {
    const layers = createDefaultLayers(true);
    const xyz = selectBase(layers, "geo-xyz");
    expect(xyz.filter((l) => l.tipo === "base" && l.visivel).map((l) => l.id)).toEqual(["geo-xyz"]);
    expect(selectBase(xyz, "geo-grid")).toBe(xyz);
    expect(selectBase(xyz, "nao-existe")).toBe(xyz);
  });

  it("reordena sobreposições e não move nas pontas", () => {
    const layers = registerLayer(createDefaultLayers(false), extra);
    const up = moveOverlay(layers, "geo-grid", "up");
    expect(up.find((l) => l.id === "geo-grid")?.ordem).toBe(3);
    expect(up.find((l) => l.id === "geo-extra")?.ordem).toBe(2);
    expect(moveOverlay(up, "geo-grid", "up")).toBe(up);
    expect(moveOverlay(layers, "geo-grid", "down")).toBe(layers);
    expect(setVisible(layers, "geo-grid", true).find((l) => l.id === "geo-grid")?.visivel).toBe(true);
  });
});

describe("LayerPanel (bases e overlays)", () => {
  it("exibe os termos uma única vez quando o satélite está configurado", () => {
    render(<Harness satellite />);
    const terms = screen.getAllByText("Uso sujeito aos termos do provedor");
    expect(terms).toHaveLength(1);
    expect(terms[0]?.tagName).toBe("P");
    expect(terms[0]?.closest('[aria-hidden="true"]')).toBeNull();
  });

  it("omite os termos quando o satélite não está configurado", () => {
    render(<Harness />);
    expect(screen.queryByText("Uso sujeito aos termos do provedor")).toBeNull();
  });

  it("lista base e overlay com radio exclusivo e sem XYZ por padrão", () => {
    render(<Harness />);
    expect(screen.getByRole("group", { name: "Camadas base" })).toBeInTheDocument();
    expect(screen.getAllByRole("radio")).toHaveLength(2);
    expect(screen.getByRole("radio", { name: "Fundo plano" })).toBeChecked();
    expect(screen.queryByRole("radio", { name: /XYZ/ })).toBeNull();
  });

  it("troca a base quando há XYZ", async () => {
    render(<Harness xyz />);
    await userEvent.click(screen.getByRole("radio", { name: "Mapa base XYZ" }));
    expect(screen.getByRole("radio", { name: "Mapa base XYZ" })).toBeChecked();
    expect(screen.getByRole("radio", { name: "Fundo plano" })).not.toBeChecked();
    expect(screen.getByTestId("layers-live")).toHaveTextContent("Camada base: Mapa base XYZ");
  });

  it("liga/desliga overlay e anuncia com aria-live", async () => {
    render(<Harness />);
    const toggle = screen.getByRole("switch", { name: "Grade de referência" });
    expect(toggle).not.toBeChecked();
    await userEvent.click(toggle);
    expect(toggle).toBeChecked();
    await userEvent.click(toggle);
    expect(screen.getByTestId("layers-live")).toHaveAttribute("aria-live", "polite");
    expect(screen.getByTestId("layers-live")).toHaveTextContent("Grade de referência desativada");
  });

});

describe("LayerPanel (opacidade, ordem e isolamento)", () => {
  it("opacidade com rótulo dinâmico, anunciada ao fim da interação", () => {
    render(<Harness />);
    const slider = screen.getByRole("slider", { name: /Opacidade 100%/ });
    fireEvent.change(slider, { target: { value: "0.7" } });
    expect(screen.getByText("Opacidade 70%")).toBeInTheDocument();
    expect(screen.getByTestId("layers-live")).toBeEmptyDOMElement();
    fireEvent.keyUp(slider, { key: "ArrowLeft" });
    expect(screen.getByTestId("layers-live")).toHaveTextContent("opacidade 70%");
    expect(slider).toHaveAttribute("min", "0");
    expect(slider).toHaveAttribute("max", "1");
  });

  it("botões Subir/Descer desabilitados nas pontas e foco preservado ao reordenar", async () => {
    render(<Harness withExtra />);
    const items = screen.getAllByRole("listitem");
    expect(items.map((li) => li.textContent)).toEqual([expect.stringContaining("Camada extra"), expect.stringContaining("Grade de referência")]);
    const subirExtra = screen.getAllByRole("button", { name: "Subir" })[0] as HTMLElement;
    expect(subirExtra).toBeDisabled();
    const subirGrade = screen.getAllByRole("button", { name: "Subir" })[1] as HTMLElement;
    subirGrade.focus();
    await userEvent.keyboard("{Enter}");
    expect(screen.getByTestId("layers-live")).toHaveTextContent("Ordem alterada");
    const first = screen.getAllByRole("listitem")[0] as HTMLElement;
    expect(first).toHaveTextContent("Grade de referência");
    const subirAgora = screen.getAllByRole("button", { name: "Subir" })[0] as HTMLElement;
    expect(subirAgora).toBeDisabled();
    expect(document.activeElement).toBe(screen.getAllByRole("button", { name: "Descer" })[0]);
    expect(screen.getAllByRole("button", { name: "Descer" })[1]).toBeDisabled();
  });

  it("não faz requisições externas (sem fetch) e não usa localStorage", async () => {
    const fetchSpy = vi.spyOn(globalThis, "fetch").mockRejectedValue(new Error("bloqueado"));
    try {
      render(<Harness />);
      await userEvent.click(screen.getByRole("switch", { name: "Grade de referência" }));
      expect(fetchSpy).not.toHaveBeenCalled();
      expect(window.localStorage.length).toBe(0);
    } finally {
      fetchSpy.mockRestore();
    }
  });
});
