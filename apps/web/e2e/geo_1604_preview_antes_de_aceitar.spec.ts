import { resolve } from "node:path";
import { expect, test, type Page } from "@playwright/test";

// NOT_EXECUTED no sandbox (navegador indisponível); o CI do PR é a evidência. Spec ATIVO, sem fixme/skip.
// O overlay publicado da GEO-1603 é isolado: as duas imagens são data URIs e o backend de decisão é um
// stub por page.route que apenas reflete a resposta do servidor Editing.
const entry = "virtual:geo-1604-e2e";
const PIXEL = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR4nGP4z8DwHwAFAAH/iZk9HQAAAABJRU5ErkJggg==";

async function open(page: Page) {
  const { createViteServer } = await import("vitest/node");
  const server = await createViteServer({
    root: resolve(__dirname, ".."),
    configFile: false,
    appType: "custom",
    server: { host: "127.0.0.1", port: 0, ws: false },
    plugins: [{
      name: "geo-1604-e2e",
      resolveId: (id) => id === entry ? "\0" + entry : undefined,
      load: (id) => id === "\0" + entry ? `
        import { createElement as h } from "react";
        import { createRoot } from "react-dom/client";
        import { PreviewBeforeAccept } from "/src/features/editing/geo_1604_preview_antes_de_aceitar.tsx";
        createRoot(document.getElementById("root")).render(h(PreviewBeforeAccept, {
          revisionId: "rev-1", version: 1, beforeUrl: "${PIXEL}", afterUrl: "${PIXEL}",
        }));
      ` : undefined,
    }],
  });
  await server.listen();
  const address = server.httpServer?.address();
  if (address === null || address === undefined || typeof address === "string") throw new Error("Servidor de teste indisponível.");
  const origin = `http://127.0.0.1:${String(address.port)}`;
  await page.route(`${origin}/`, (route) => route.fulfill({
    contentType: "text/html",
    body: `<!doctype html><html lang="pt-BR"><div id="root"></div><script type="module" src="/@id/__x00__${entry}"></script>`,
  }));
  await page.goto(`${origin}/`);
  return server;
}

async function stub(page: Page, status: string, count = 0) {
  const seen: { keys: string[]; bodies: Record<string, unknown>[] } = { keys: [], bodies: [] };
  await page.route("**/api/v1/edit-revisions/rev-1/decisions", (route) => {
    seen.keys.push(route.request().headers()["idempotency-key"] ?? "");
    seen.bodies.push(route.request().postDataJSON() as Record<string, unknown>);
    return route.fulfill({ status: 200, json: { status, version: 2, variation_count: count } });
  });
  return seen;
}

test("slider acessível, teclado e clip-path sem mudar estado", async ({ page }) => {
  const seen = await stub(page, "accepted");
  const server = await open(page);
  try {
    const slider = page.getByRole("slider");
    await expect(slider).toHaveAttribute("aria-valuenow", "50");
    await slider.focus();
    await page.keyboard.press("ArrowRight");
    await expect(slider).toHaveAttribute("aria-valuenow", "55");
    await expect(page.getByTestId("preview-after")).toHaveCSS("clip-path", /inset/);
    await expect(slider).toHaveCSS("cursor", "col-resize");
    expect((await slider.boundingBox())?.height).toBeGreaterThanOrEqual(40);
    expect(seen.keys).toHaveLength(0);
  } finally {
    await server.close();
  }
});

test("aceitar envia uma única decisão com Idempotency-Key", async ({ page }) => {
  const seen = await stub(page, "accepted");
  const server = await open(page);
  try {
    await page.keyboard.press("Tab");
    await page.getByTestId("preview-accept").dblclick();
    await expect(page.getByTestId("preview-message")).toHaveText("Edição aceita.");
    expect(seen.bodies).toEqual([{ action: "accept", expected_version: 1 }]);
    expect(seen.keys[0]).toMatch(/^[0-9a-f-]{36}$/);
    await expect(page.getByTestId("preview-discard")).toBeDisabled();
  } finally {
    await server.close();
  }
});

test("gerar variação mostra confirmação com contagem", async ({ page }) => {
  await stub(page, "variation_generated", 1);
  const server = await open(page);
  try {
    await page.getByTestId("preview-variation").click();
    await expect(page.getByTestId("preview-message")).toContainText("Nova variação criada (1)");
  } finally {
    await server.close();
  }
});
