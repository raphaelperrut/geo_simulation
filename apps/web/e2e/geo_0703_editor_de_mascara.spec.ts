import { resolve } from "node:path";
import { expect, test, type Page } from "@playwright/test";

// NOT_EXECUTED no sandbox (navegador indisponível); o CI do PR é a evidência.
// Monta SelectionTools (0701) + MaskEditor (0703) reais numa entrada exclusiva do navegador, mapa simulado, sem rede.
const entry = "virtual:geo-0703-e2e";

async function createHarness() {
  const { createViteServer } = await import("vitest/node");
  return createViteServer({
    root: resolve(__dirname, ".."),
    configFile: false,
    appType: "custom",
    server: { host: "127.0.0.1", port: 0, ws: false },
    plugins: [{
      name: "geo-0703-e2e",
      resolveId: (id) => id === entry ? "\0" + entry : undefined,
      load: (id) => id === "\0" + entry ? `
        import { createElement as h, useState } from "react";
        import { createRoot } from "react-dom/client";
        import { SelectionTools } from "/src/features/editing/geo_0701_brush_poligono_e_retangulo.tsx";
        import { MaskEditor } from "/src/features/editing/geo_0703_editor_de_mascara.tsx";
        const map = {
          unproject: ([x, y]) => ({ lng: -46 + x / 1000, lat: -23 - y / 1000 }),
          project: ([lng, lat]) => ({ x: (lng + 46) * 1000, y: (-23 - lat) * 1000 }),
        };
        function App() {
          const [selection, setSelection] = useState(undefined);
          return h("div", { style: { display: "flex", flexWrap: "wrap", gap: 16 } },
            h("div", { style: { position: "relative", width: 320, height: 480 } },
              h(SelectionTools, { map, onSelectionChange: setSelection })),
            h("div", { style: { width: 320 } }, h(MaskEditor, { selection })));
        }
        createRoot(document.getElementById("root")).render(h(App));
      ` : undefined,
    }],
  });
}

async function openPage(server: Awaited<ReturnType<typeof createHarness>>, page: Page): Promise<void> {
  await server.listen();
  const address = server.httpServer?.address();
  if (address === null || address === undefined || typeof address === "string") {
    throw new Error("Servidor de teste indisponível.");
  }
  const origin = `http://127.0.0.1:${String(address.port)}`;
  await page.route(`${origin}/`, (route) => route.fulfill({
    contentType: "text/html",
    body: `<!doctype html><html lang="pt-BR"><div id="root"></div><script type="module" src="/@id/__x00__${entry}"></script>`,
  }));
  await page.goto(origin);
}

async function drawRectangle(page: Page): Promise<void> {
  const surface = page.getByTestId("selection-surface");
  await page.getByRole("button", { name: "Retângulo" }).click();
  const box = await surface.boundingBox();
  if (box === null) throw new Error("Superfície ausente.");
  await page.mouse.move(box.x + 40, box.y + 60);
  await page.mouse.down();
  await page.mouse.move(box.x + 160, box.y + 180);
  await page.mouse.up();
}

test("seleção vira passo, Suavizar não é desenhado e nada se sobrepõe em ~320px", async ({ page }) => {
  await page.setViewportSize({ width: 360, height: 800 });
  const server = await createHarness();
  try {
    await openPage(server, page);
    await drawRectangle(page);
    await expect(page.getByTestId("mask-status")).toContainText("Passo 1 de 256 adicionado");

    await page.getByRole("button", { name: "⊖ Remover" }).click();
    await page.getByRole("button", { name: "Suavizar", exact: true }).click();
    await expect(page.getByTestId("mask-steps")).toContainText("Suavizar raio 2 — aplicado no servidor");

    await page.getByLabel("Raio da suavização (px)").fill("33");
    await expect(page.getByText("Raio de 1 a 32 pixels")).toBeVisible();
    await expect(page.getByRole("button", { name: "Suavizar", exact: true })).toBeDisabled();

    const seal = await page.getByTestId("mask-seal").boundingBox();
    const bar = await page.getByRole("radiogroup", { name: "Ferramentas de seleção" }).boundingBox();
    if (seal === null || bar === null) throw new Error("Elementos ausentes.");
    const overlap = seal.x < bar.x + bar.width && bar.x < seal.x + seal.width && seal.y < bar.y + bar.height && bar.y < seal.y + seal.height;
    expect(overlap).toBe(false);
  } finally {
    await server.close();
  }
});
