import { runInNewContext } from "node:vm";
import { act, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { hydrateRoot } from "react-dom/client";
import { renderToStaticMarkup, renderToString } from "react-dom/server";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import RootLayout from "../../app/layout";
import { AppShell, ShellStyles, ThemeToggle } from "./geo_0301_criar_app_web";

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

beforeEach(() => {
  localStorage.clear();
  document.documentElement.removeAttribute("data-theme");
});

afterEach(() => {
  vi.restoreAllMocks();
  vi.unstubAllGlobals();
  localStorage.clear();
  document.documentElement.removeAttribute("data-theme");
});

function runThemeBootstrap() {
  const markup = renderToStaticMarkup(<RootLayout>{null}</RootLayout>);
  const page = new DOMParser().parseFromString(markup, "text/html");
  const source = page.head.querySelector("script")?.textContent;
  expect(source).toBeTruthy();
  runInNewContext(source ?? "", { window, document });
}

function expectTheme(theme: "dark" | "light") {
  expect(document.documentElement).toHaveAttribute("data-theme", theme);
  expect(document.body).not.toHaveAttribute("data-theme");
  const button = screen.getByRole("button", { name: "Tema escuro" });
  expect(button).toHaveTextContent("Tema escuro");
  expect(button).not.toHaveAttribute("aria-label");
  expect(button).toHaveAttribute("aria-pressed", String(theme === "dark"));
}

it.each([undefined, () => ({ matches: false })])("uses dark by default without a light match (%s)", (matchMedia) => {
  vi.stubGlobal("matchMedia", matchMedia);
  runThemeBootstrap();
  render(<ThemeToggle />);
  expectTheme("dark");
});

it("uses the system preference only as an initial choice without a saved theme", () => {
  const matchMedia = vi.fn(() => ({ matches: true }));
  vi.stubGlobal("matchMedia", matchMedia);
  runThemeBootstrap();
  render(<ThemeToggle />);
  expectTheme("light");
  expect(matchMedia).toHaveBeenCalledWith("(prefers-color-scheme: light)");
  expect(localStorage.getItem("geo-theme")).toBeNull();
});

it("toggles both ways and restores the stored theme on a fresh mount", async () => {
  runThemeBootstrap();
  const first = render(<ThemeToggle />);
  await userEvent.click(screen.getByRole("button", { name: "Tema escuro" }));
  expectTheme("light");
  expect(localStorage.getItem("geo-theme")).toBe("light");
  first.unmount();
  document.documentElement.removeAttribute("data-theme");
  vi.stubGlobal("matchMedia", () => ({ matches: false }));
  runThemeBootstrap();
  render(<ThemeToggle />);
  expectTheme("light");
  await userEvent.click(screen.getByRole("button", { name: "Tema escuro" }));
  expectTheme("dark");
  expect(localStorage.getItem("geo-theme")).toBe("dark");

  vi.stubGlobal("matchMedia", () => ({ matches: true }));
  runThemeBootstrap();
  expectTheme("dark");
});

it("falls back to dark when reading storage fails", () => {
  vi.stubGlobal("matchMedia", () => ({ matches: true }));
  vi.spyOn(Storage.prototype, "getItem").mockImplementation(() => { throw new Error("storage unavailable"); });
  runThemeBootstrap();
  render(<ThemeToggle />);
  expectTheme("dark");
});

it("falls back to dark when writing storage fails", async () => {
  vi.spyOn(Storage.prototype, "setItem").mockImplementation(() => { throw new Error("storage unavailable"); });
  runThemeBootstrap();
  render(<ThemeToggle />);
  await userEvent.click(screen.getByRole("button", { name: "Tema escuro" }));
  expectTheme("dark");
  expect(localStorage.getItem("geo-theme")).toBeNull();
});

it("keeps the toggle visible and reflects the bootstrapped light theme after hydration", async () => {
  localStorage.setItem("geo-theme", "light");
  runThemeBootstrap();
  render(<ShellStyles />);
  const container = document.createElement("div");
  container.innerHTML = renderToString(<ThemeToggle />);
  document.body.append(container);

  const serverButton = container.querySelector("button");
  expect(serverButton).toBeVisible();
  expect(serverButton).toHaveAttribute("aria-pressed", "true");
  expect(document.documentElement).toHaveAttribute("data-theme", "light");
  const onRecoverableError = vi.fn();
  const root = hydrateRoot(container, <ThemeToggle />, { onRecoverableError });
  try {
    await act(async () => {});
    expectTheme("light");
    expect(serverButton).toBeVisible();
    expect(onRecoverableError).not.toHaveBeenCalled();
  } finally {
    act(() => { root.unmount(); });
    container.remove();
  }
});

it("disables transitions, animations and smooth scrolling globally when reduced motion is requested", () => {
  const { container } = render(<ShellStyles />);
  const rules = Array.from(container.querySelector("style")?.sheet?.cssRules ?? []);
  const reducedMotion = rules.find(
    (rule): rule is CSSMediaRule => rule instanceof CSSMediaRule && rule.conditionText === "(prefers-reduced-motion: reduce)",
  );
  const rule = reducedMotion?.cssRules[0] as CSSStyleRule | undefined;
  expect(rule?.selectorText).toMatch(/^\*,\s*\*?::before,\s*\*?::after$/);
  for (const [property, value] of Object.entries({ transition: "none", animation: "none", "scroll-behavior": "auto" })) {
    expect(rule?.style.getPropertyValue(property)).toBe(value);
    expect(rule?.style.getPropertyPriority(property)).toBe("important");
  }
});

function luminance(hex: string): number {
  const channels = [1, 3, 5].map((start) => {
    const channel = Number.parseInt(hex.slice(start, start + 2), 16) / 255;
    return channel <= 0.04045 ? channel / 12.92 : ((channel + 0.055) / 1.055) ** 2.4;
  });
  return channels.reduce((value, channel, index) => value + channel * ([0.2126, 0.7152, 0.0722][index] ?? 0), 0);
}

function contrast(first: string, second: string): number {
  const colors = [luminance(first), luminance(second)];
  return (Math.max(...colors) + 0.05) / (Math.min(...colors) + 0.05);
}

it.each([
  { theme: "dark", map: "#18222C", grid: "#9AA6B4", error: "#FF7B72" },
  { theme: "light", map: "#e8edf2", grid: "#4a5565", error: "#A11D1D" },
])("loads the $theme tokens with AA contrast for text and controls", ({ theme, map, grid, error }) => {
  render(<ShellStyles />);
  document.documentElement.dataset.theme = theme;
  const css = getComputedStyle(document.documentElement);
  const token = (name: string) => css.getPropertyValue(`--geo-${name}`).trim();
  expect(token("map-bg")).toBe(map);
  expect(token("map-grid")).toBe(grid);
  expect(token("error")).toBe(error);
  expect(token("focus")).toBe("#4C8DFF");
  expect(token("accent")).toBe("#2F6FEB");
  expect(token("touch")).toBe("2.75rem");
  expect(token("accent-soft")).toBeTruthy();
  for (const background of [token("bg"), token("surface")]) {
    for (const text of ["fg", "muted", "accent-text", "warn", "error"]) {
      expect(contrast(token(text), background)).toBeGreaterThanOrEqual(4.5);
    }
    expect(contrast(token("accent"), background)).toBeGreaterThanOrEqual(3);
    expect(Math.max(contrast(token("focus"), background), contrast(token("focus-offset"), background))).toBeGreaterThanOrEqual(3);
  }
  expect(contrast(token("on-accent"), token("accent"))).toBeGreaterThanOrEqual(4.5);
  expect(contrast(grid, map)).toBeGreaterThanOrEqual(3);
});
