import { existsSync, readFileSync } from "node:fs";
import { resolve } from "node:path";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { MSG, PreviewBeforeAccept, SLIDER, clampSlider, decideViaApi, type Decide } from "./geo_1604_preview_antes_de_aceitar";

type Manifest = {
  artifact_ids: { base: string; overlay: string };
  slider: { min: number; max: number; step: number; initial: number };
};
const manifestRel = "tests/fixtures/geo/geo-1604/manifest.json";
const manifestPath = [resolve("../..", manifestRel), resolve(manifestRel)].find((path) => existsSync(path));
if (manifestPath === undefined) throw new Error("manifest GEO-1604 não encontrado");
const manifest = JSON.parse(readFileSync(manifestPath, "utf-8")) as Manifest;

// Oráculo: slider vem do manifest GEO_NUMERIC_FIXTURE (sem valor hardcoded); os ids de artefato vinculam o caso.
const base = { revisionId: "rev-1", version: 1, beforeUrl: manifest.artifact_ids.base, afterUrl: manifest.artifact_ids.overlay };
const ok = (status: string, count = 0): Decide => vi.fn(() => Promise.resolve({ status, version: 2, variationCount: count }));

describe("slider antes/depois", () => {
  it("usa os limites do manifest e expõe role/aria sincronizados", () => {
    expect(SLIDER).toMatchObject({ min: manifest.slider.min, max: manifest.slider.max, step: manifest.slider.step, initial: manifest.slider.initial });
    render(<PreviewBeforeAccept {...base} />);
    const slider = screen.getByRole("slider");
    expect(slider).toHaveAttribute("aria-valuenow", String(manifest.slider.initial));
    expect(screen.getByTestId("preview-after").style.clipPath).toBe(`inset(0px 0px 0px ${String(manifest.slider.initial)}%)`);
    fireEvent.change(slider, { target: { value: "20" } });
    expect(slider).toHaveAttribute("aria-valuenow", "20");
    expect(screen.getByTestId("preview-after").style.clipPath).toBe("inset(0px 0px 0px 20%)");
    expect(screen.getByText("Antes")).toBeInTheDocument();
    expect(screen.getByText("Depois")).toBeInTheDocument();
  });
  it("clampSlider limita e normaliza", () => {
    expect([clampSlider(-5), clampSlider(500), clampSlider(Number.NaN), clampSlider(33.4)]).toEqual([0, 100, 50, 33]);
  });
  it("mover o slider não dispara decisão", () => {
    const decide = ok("accepted");
    render(<PreviewBeforeAccept {...base} decide={decide} />);
    fireEvent.change(screen.getByRole("slider"), { target: { value: "80" } });
    expect(decide).not.toHaveBeenCalled();
  });
  it("ordem de tab: slider, aceitar, descartar, gerar variação", () => {
    render(<PreviewBeforeAccept {...base} />);
    const order = screen.getAllByRole("slider").concat(screen.getAllByRole("button"));
    expect(order.map((el) => el.getAttribute("data-testid"))).toEqual(["preview-slider", "preview-accept", "preview-discard", "preview-variation"]);
  });
});

describe("decisões", () => {
  it("aceitar é idempotente: duplo clique envia uma vez e desabilita depois", async () => {
    const decide = ok("accepted");
    render(<PreviewBeforeAccept {...base} decide={decide} />);
    fireEvent.click(screen.getByTestId("preview-accept"));
    fireEvent.click(screen.getByTestId("preview-accept"));
    await waitFor(() => { expect(screen.getByTestId("preview-message")).toHaveTextContent(MSG.accepted); });
    expect(decide).toHaveBeenCalledTimes(1);
    expect(decide).toHaveBeenCalledWith("accept", { revisionId: "rev-1", version: 1, commandId: expect.stringMatching(/[0-9a-f-]{36}/) as string });
    for (const id of ["preview-accept", "preview-discard", "preview-variation"]) expect(screen.getByTestId(id)).toBeDisabled();
  });
  it("descartar mostra confirmação e bloqueia nova ação", async () => {
    render(<PreviewBeforeAccept {...base} decide={ok("discarded")} />);
    fireEvent.click(screen.getByTestId("preview-discard"));
    await waitFor(() => { expect(screen.getByTestId("preview-message")).toHaveTextContent(MSG.discarded); });
    expect(screen.getByTestId("preview-accept")).toBeDisabled();
  });
  it("gerar variação mostra 'nova variação criada' com contagem", async () => {
    render(<PreviewBeforeAccept {...base} decide={ok("variation_generated", 2)} />);
    fireEvent.click(screen.getByTestId("preview-variation"));
    await waitFor(() => { expect(screen.getByTestId("preview-message")).toHaveTextContent(`${MSG.variation} (2)`); });
  });
  it("erro mostra alerta e retry reutiliza o mesmo command_id", async () => {
    const decide = vi.fn<Decide>().mockRejectedValueOnce(new Error("500")).mockResolvedValueOnce({ status: "accepted", version: 2, variationCount: 0 });
    render(<PreviewBeforeAccept {...base} decide={decide} />);
    fireEvent.click(screen.getByTestId("preview-accept"));
    expect(await screen.findByRole("alert")).toHaveTextContent(MSG.error);
    fireEvent.click(screen.getByTestId("preview-retry"));
    await waitFor(() => { expect(screen.getByTestId("preview-message")).toHaveTextContent(MSG.accepted); });
    const [first, second] = decide.mock.calls;
    expect(first?.[1].commandId).toBe(second?.[1].commandId);
  });
  it("tooltips descrevem a consequência", () => {
    render(<PreviewBeforeAccept {...base} />);
    expect(screen.getByTestId("preview-discard")).toHaveAttribute("title", expect.stringContaining("remove o overlay"));
    expect(screen.getByTestId("preview-variation")).toHaveAttribute("title", expect.stringContaining("nova revisão"));
  });
});

describe("estados", () => {
  it("vazio, carregando e cliente da API", async () => {
    const { rerender } = render(<PreviewBeforeAccept {...base} afterUrl={null} />);
    expect(screen.getByTestId("preview-empty")).toHaveTextContent(MSG.empty);
    expect(screen.getByTestId("preview-accept")).toBeDisabled();
    rerender(<PreviewBeforeAccept {...base} loading />);
    expect(screen.getByTestId("preview-loading")).toBeInTheDocument();
    expect(screen.getByTestId("preview-root")).toHaveAttribute("aria-busy", "true");
    const fetchMock = vi.spyOn(globalThis, "fetch").mockResolvedValue(new Response(JSON.stringify({ status: "accepted", version: 2 }), { status: 200 }));
    expect(await decideViaApi("accept", { revisionId: "r/1", version: 1, commandId: "c" })).toEqual({ status: "accepted", version: 2, variationCount: 0 });
    expect(fetchMock.mock.calls[0]?.[0]).toBe("/api/v1/edit-revisions/r%2F1/decisions");
    fetchMock.mockResolvedValueOnce(new Response("{}", { status: 409 }));
    await expect(decideViaApi("discard", { revisionId: "r", version: 1, commandId: "c" })).rejects.toThrow("409");
    fetchMock.mockRestore();
  });
});
