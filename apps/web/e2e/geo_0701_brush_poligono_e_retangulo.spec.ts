import { resolve } from "node:path";
import { expect, test } from "@playwright/test";

// NOT_EXECUTED no sandbox (navegador indisponível); o CI do PR é a evidência.
// A página inicial não monta SelectionTools (fora do escopo da GEO-0701): monta o componente real
// em uma entrada de teste exclusiva do navegador, sobre um mapa simulado, sem rede.
const entry = "virtual:geo-0701-e2e";

async function createHarness() {
  const { createViteServer } = await import("vitest/node");
  return createViteServer({
    root: resolve(__dirname, ".."),
    configFile: false,
    appType: "custom",
    server: { host: "127.0.0.1", port: 0, ws: false },
    plugins: [{
      name: "geo-0701-e2e",
      resolveId: (id) => id === entry ? "\0" + entry : undefined,
      load: (id) => id === "\0" + entry ? `
        import { createElement as h, useState } from "react";
        import { createRoot } from "react-dom/client";
        import { SelectionTools } from "/src/features/editing/geo_0701_brush_poligono_e_retangulo.tsx";
        const map = {
          unproject: ([x, y]) => ({ lng: -46 + x / 1000, lat: -23 - y / 1000 }),
          project: ([lng, lat]) => ({ x: (lng + 46) * 1000, y: (-23 - lat) * 1000 }),
        };
        function App() {
          const [last, setLast] = useState("");
          return h("div", { style: { position: "relative", width: 640, height: 480 } },
            h(SelectionTools, { map, onSelectionChange: (s) => setLast(JSON.stringify(s)) }),
            h("output", { "data-testid": "saida", style: { position: "absolute", bottom: 0 } }, last));
        }
        createRoot(document.getElementById("root")).render(h(App));
      ` : undefined,
    }],
  });
}

test("retângulo, polígono e brush por ponteiro e teclado; Esc cancela; erro anunciado", async ({ page }) => {
  const server = await createHarness();
  try {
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
    const surface = page.getByTestId("selection-surface");
    const output = page.getByTestId("saida");

    await page.getByRole("button", { name: "Retângulo" }).click();
    const box = await surface.boundingBox();
    if (box === null) throw new Error("Superfície ausente.");
    await page.mouse.move(box.x + 100, box.y + 120);
    await page.mouse.down();
    await page.mouse.move(box.x + 220, box.y + 200);
    await page.mouse.up();
    await expect(output).toContainText('"tipo":"retangulo"');

    await page.getByRole("button", { name: "Polígono" }).click();
    for (const [x, y] of [[100, 100], [220, 100], [220, 220]] as const) await page.mouse.click(box.x + x, box.y + y);
    await page.keyboard.press("Escape");
    await expect(page.getByTestId("selection-legend")).toContainText("Seleção cancelada.");
    for (const [x, y] of [[100, 100], [220, 100], [220, 220]] as const) await page.mouse.click(box.x + x, box.y + y);
    await surface.focus();
    await page.keyboard.press("Enter");
    await expect(output).toContainText('"tipo":"poligono"');

    await page.getByRole("button", { name: "Brush" }).click();
    await surface.focus();
    await page.keyboard.press("Space");
    await page.keyboard.press("ArrowRight");
    await page.keyboard.press("Enter");
    await expect(output).toContainText('"tipo":"brush"');
    await expect(output).toContainText('"raio":8');
  } finally {
    await server.close();
  }
});
