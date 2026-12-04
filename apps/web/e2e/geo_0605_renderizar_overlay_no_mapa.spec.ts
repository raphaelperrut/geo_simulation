import { resolve } from "node:path";
import { expect, test, type Page } from "@playwright/test";

const entry = "virtual:geo-0605-e2e";
const png = Buffer.from(
  "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR4nGP4z8DwHwAFAAH/iZk9HQAAAABJRU5ErkJggg==",
  "base64",
);

// The existing home page has no published overlay input. Mount the actual map and panel
// from a browser-only test entry and intercept the GEO-0604 and storage requests.
async function createHarness() {
  const { createViteServer } = await import("vitest/node");
  return createViteServer({
    root: resolve(__dirname, ".."),
    configFile: false,
    appType: "custom",
    server: { host: "127.0.0.1", port: 0, ws: false },
    define: { "process.env.NEXT_PUBLIC_GEO_BASE_XYZ_URL": "undefined" },
    plugins: [{
      name: "geo-0605-e2e",
      resolveId: (id) => id === entry ? "\0" + entry : undefined,
      load: (id) => id === "\0" + entry ? `
        import { createElement as h } from "react";
        import { createRoot } from "react-dom/client";
        import { MapView } from "/src/features/projects/geo_0302_integrar_mapa.tsx";
        import { LayerPanel, useLayerRegistry } from "/src/features/projects/geo_0305_painel_de_camadas.tsx";
        import { AppShell, ShellStyles } from "/src/features/platform/geo_0301_criar_app_web.tsx";
        import { overlayLayer, overlayTileTemplate } from "/src/features/raster/geo_0605_renderizar_overlay_no_mapa.tsx";
        const id = "01900000-0000-7000-8000-000000000003";
        const source = {
          id, nome: "Overlay da edição",
          template: overlayTileTemplate("01900000-0000-7000-8000-000000000002", id),
          authorization: () => "Bearer exemplo",
        };
        const layers = [overlayLayer(source, 3)];
        const overlaySources = new Map([[id, source]]);
        function App() {
          const registry = useLayerRegistry(false, layers);
          return h(AppShell, { panel: h(LayerPanel, { registry }) },
            h(ShellStyles), h(MapView, { layers: registry.layers, overlaySources }));
        }
        createRoot(document.getElementById("root")).render(h(App));
      ` : undefined,
    }],
  });

}

async function checkControls(page: Page) {
  const map = page.getByTestId("map-view");
  const panel = page.getByTestId("layer-panel");
  const toggle = panel.getByRole("switch", { name: "Overlay da edição" });
  await expect(map.getByTestId("map-canvas").locator("canvas")).toBeVisible();
  await expect(map.getByRole("alert")).toHaveCount(0);
  await expect(panel.getByRole("radio", { name: "Fundo plano" })).toBeChecked();
  await toggle.press("Space");
  await expect(toggle).not.toBeChecked();
  await toggle.press("Space");
  await expect(toggle).toBeChecked();
  const item = toggle.locator("xpath=ancestor::li");
  await item.getByRole("slider").press("Home");
  await expect(item.getByText("Opacidade 0%")).toBeVisible();
  await expect(toggle).toBeChecked();
  await item.getByRole("slider").press("End");
  await item.getByRole("button", { name: "Descer" }).click();
  return { map, panel };
}

test("overlay XYZ can be moved, dimmed and toggled while the base stays visible", async ({ page }) => {
  const server = await createHarness();
  try {
    server.middlewares.use("/signed-tile.png", (request, response, next) => {
      if (request.method !== "GET") {
        next();
        return;
      }
      response.writeHead(200, { "content-type": "image/png", "access-control-allow-origin": "*" });
      response.end(png);
    });
    await server.listen();
    const address = server.httpServer?.address();
    if (address === null || address === undefined || typeof address === "string") {
      throw new Error("Servidor de teste indisponível.");
    }
    const origin = `http://127.0.0.1:${String(address.port)}`;
    const storage = `http://localhost:${String(address.port)}/signed-tile.png`;
    await page.route(`${origin}/`, (route) => route.fulfill({
      contentType: "text/html",
      body: `<!doctype html><html lang="pt-BR"><div id="root"></div><script type="module" src="/@id/__x00__${entry}"></script>`,
    }));
    let status = 404;
    await page.route(`${origin}/v1/projects/**/tiles/**`, async (route) => {
      expect(await route.request().headerValue("authorization")).toBe("Bearer exemplo");
      return status === 307
        ? route.fulfill({ status, headers: { location: storage, "cache-control": "private, no-store" } })
        : route.fulfill({ status });
    });

    const omitted = page.waitForResponse((response) => response.url().includes("/tiles/") && response.status() === 404);
    await page.goto(origin);
    await omitted;
    const { map, panel } = await checkControls(page);

    status = 503;
    await map.getByRole("button", { name: "Aproximar" }).click();
    await expect(map.getByRole("alert")).toHaveText("Não foi possível carregar o overlay.");
    await expect(panel.getByRole("radio", { name: "Fundo plano" })).toBeChecked();

    status = 307;
    const redirected = page.waitForRequest(storage);
    await map.getByRole("button", { name: "Aproximar" }).click();
    expect(await (await redirected).headerValue("authorization")).toBeNull();
    await expect(map.getByRole("alert")).toHaveCount(0);
  } finally {
    await server.close();
  }
});
