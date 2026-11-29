import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";
import { AppShell, ShellStyles } from "./geo_0301_criar_app_web";

describe("AppShell", () => {
  it("renders side panel and identified map area (no map content without children)", () => {
    const { container } = render(<AppShell />);
    expect(screen.getByRole("complementary", { name: "Painel lateral" })).toBeInTheDocument();
    expect(screen.getByRole("main")).toBeInTheDocument();
    const map = screen.getByRole("region", { name: "Area do mapa" });
    expect(map).toBe(screen.getByTestId("map-area"));
    expect(map).toHaveTextContent("Nenhum mapa carregado");
    expect(container.querySelector("canvas")).toBeNull();
    expect(screen.getByText("Nenhuma camada")).toBeInTheDocument();
  });

  it("covers loading and error states without presenting data", () => {
    const { rerender } = render(<AppShell layersStatus="loading" />);
    expect(screen.getByRole("status", { name: "Carregando camadas" })).toBeInTheDocument();
    rerender(<AppShell layersStatus="error" />);
    expect(screen.getByRole("alert")).toHaveTextContent("Não foi possível");
  });

  it("lists layers and accepts children", () => {
    render(<AppShell layers={["A", "B"]}><p>filho</p></AppShell>);
    expect(screen.getAllByRole("listitem")).toHaveLength(2);
    expect(screen.getByText("filho")).toBeInTheDocument();
  });

  it("toggles the drawer with aria-expanded and aria-controls", async () => {
    render(<AppShell />);
    const button = screen.getByRole("button", { name: "Abrir painel" });
    expect(button).toHaveAttribute("aria-controls", "painel-lateral");
    expect(button).toHaveAttribute("aria-expanded", "false");
    await userEvent.click(button);
    expect(screen.getByRole("button", { name: "Fechar painel" })).toHaveAttribute("aria-expanded", "true");
  });

  it("declares visible focus styles", () => {
    const { container } = render(<ShellStyles />);
    expect(container.querySelector("style")?.textContent).toContain(":focus-visible");
  });
});
