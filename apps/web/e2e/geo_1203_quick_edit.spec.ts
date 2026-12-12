import { resolve } from "node:path";
import { expect, test, type Page, type Route } from "@playwright/test";

// NOT_EXECUTED no sandbox (navegador indisponível); o CI do PR é a evidência. Spec ATIVO, sem fixme/skip.
// Monta o QuickEditPanel real numa entrada exclusiva do navegador; o backend é um stub por page.route que
// reflete a decisão do servidor (202/403/404/409/422/502, recusa tipada, licença 201/409/404).
const entry = "virtual:geo-1203-e2e";
const PNG = Buffer.from("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR4nGP4z8DwHwAFAAH/iZk9HQAAAABJRU5ErkJggg==", "base64");

async function createHarness() {
  const { createViteServer } = await import("vitest/node");
  return createViteServer({
    root: resolve(__dirname, ".."),
    configFile: false,
    appType: "custom",
    server: { host: "127.0.0.1", port: 0, ws: false },
    plugins: [{
      name: "geo-1203-e2e",
      resolveId: (id) => id === entry ? "\0" + entry : undefined,
      load: (id) => id === "\0" + entry ? `
        import { createElement as h } from "react";
        import { createRoot } from "react-dom/client";
        import { QuickEditPanel } from "/src/features/editing/geo_1203_quick_edit.tsx";
        const google = new URLSearchParams(location.search).has("google");
        createRoot(document.getElementById("root")).render(h(QuickEditPanel, {
          projectId: "proj-1", sourceId: google ? "geo-google-satellite" : "src-1",
          baseId: "patch-artifact", maskId: "mask-artifact", requiresLicense: google,
        }));
      ` : undefined,
    }],
  });
}

async function open(page: Page, query = ""): Promise<Awaited<ReturnType<typeof createHarness>>> {
  const server = await createHarness();
  await server.listen();
  const address = server.httpServer?.address();
  if (address === null || address === undefined || typeof address === "string") throw new Error("Servidor de teste indisponível.");
  const origin = `http://127.0.0.1:${String(address.port)}`;
  await page.route(`${origin}/`, (route) => route.fulfill({
    contentType: "text/html",
    body: `<!doctype html><html lang="pt-BR"><div id="root"></div><script type="module" src="/@id/__x00__${entry}"></script>`,
  }));
  await page.goto(`${origin}/${query}`);
  return server;
}

const frame = (lifecycle: string, extra: Record<string, unknown> = {}) =>
  `event: progress\nid: 1\ndata: ${JSON.stringify({ job_id: "job-1", state: "RUNNING", progress_phase: null, lifecycle, message: "m", attempts: 1, error_code: null, artifacts: [], updated_at: "2026-01-01T00:00:00Z", ...extra })}\n\n`;
const problem = (route: Route, status: number, body: Record<string, unknown> = {}) =>
  route.fulfill({ status, contentType: "application/problem+json", body: JSON.stringify({ code: "X", detail: "DETALHE-INTERNO", ...body }) });

interface Stub { submits: Record<string, unknown>[]; choices: number[]; rollbacks: number }

async function stubApi(page: Page, options: { submit?: (route: Route) => Promise<void>; events?: string } = {}): Promise<Stub> {
  const seen: Stub = { submits: [], choices: [], rollbacks: 0 };
  await page.route("**/api/v1/projects/proj-1/quick-edits", async (route) => {
    seen.submits.push(route.request().postDataJSON() as Record<string, unknown>);
    if (options.submit) return options.submit(route);
    return route.fulfill({ status: 202, json: { session_id: "sess-1", job_id: "job-1" } });
  });
  await page.route("**/api/v1/projects/proj-1/jobs/job-1/events", (route) =>
    route.fulfill({ status: 200, contentType: "text/event-stream", body: options.events ?? frame("running") + frame("completed") }));
  await page.route("**/api/v1/quick-edits/sess-1/variations/*/image", (route) =>
    route.fulfill({ status: 200, contentType: "image/png", headers: { "Cache-Control": "private, no-store" }, body: PNG }));
  await page.route("**/api/v1/quick-edits/sess-1/choice", (route) => {
    seen.choices.push((route.request().postDataJSON() as { index: number }).index);
    return route.fulfill({ status: 200, json: { session_id: "sess-1", state: "CHOSEN", overlay_active: true } });
  });
  await page.route("**/api/v1/quick-edits/sess-1/rollback", (route) => {
    seen.rollbacks += 1;
    return route.fulfill({ status: 200, json: { session_id: "sess-1", state: "ROLLED_BACK", overlay_active: false } });
  });
  return seen;
}

async function send(page: Page, variations: string) {
  await page.getByTestId("quick-edit-instruction").fill("remover o carro");
  await page.getByTestId("quick-edit-variations").selectOption(variations);
  await page.getByTestId("quick-edit-submit").click();
}

test("1 variação: candidata não aplica nada; escolha -> overlay -> rollback", async ({ page }) => {
  const seen = await stubApi(page);
  const server = await open(page);
  try {
    await send(page, "1");
    await expect(page.getByTestId("quick-edit-candidates").getByRole("img")).toHaveCount(1);
    await expect(page.getByTestId("quick-edit-overlay")).toHaveCount(0);
    expect(seen.submits[0]).toEqual({ instruction: "remover o carro", source_id: "src-1", base_id: "patch-artifact", mask_id: "mask-artifact", variations: 1 });
    await page.getByTestId("quick-edit-choose-0").click();
    await expect(page.getByTestId("quick-edit-overlay")).toBeVisible();
    expect(seen.choices).toEqual([0]);
    await page.getByTestId("quick-edit-rollback").click();
    await expect(page.getByTestId("quick-edit-overlay")).toHaveCount(0);
    expect(seen.rollbacks).toBe(1);
  } finally {
    await server.close();
  }
});

test("3 variações lado a lado; só a escolhida vira overlay e as outras somem", async ({ page }) => {
  const seen = await stubApi(page);
  const server = await open(page);
  try {
    await send(page, "3");
    const candidates = page.getByTestId("quick-edit-candidates");
    await expect(candidates.getByRole("img")).toHaveCount(3);
    const boxes = await Promise.all([0, 1, 2].map((i) => page.getByTestId(`quick-edit-variation-${String(i)}`).boundingBox()));
    expect(boxes.every((box) => box !== null)).toBe(true);
    await page.getByTestId("quick-edit-choose-2").focus();
    await page.keyboard.press("Enter");
    await expect(page.getByTestId("quick-edit-overlay")).toBeVisible();
    await expect(candidates).toHaveCount(0);
    expect(seen.choices).toEqual([2]);
    expect(seen.submits[0]?.["variations"]).toBe(3);
  } finally {
    await server.close();
  }
});

test("recusa tipada do roteador mostra 'Edição por IA indisponível neste ambiente'", async ({ page }) => {
  await stubApi(page, { events: frame("running") + frame("failed", { state: "FAILED", error_code: "EDIT_REFUSED" }) });
  const server = await open(page);
  try {
    await send(page, "1");
    const refused = page.getByTestId("quick-edit-refused");
    await expect(refused).toHaveText("Edição por IA indisponível neste ambiente");
    await expect(page.getByTestId("quick-edit-candidates")).toHaveCount(0);
    await expect(page.locator("body")).not.toContainText("EDIT_REFUSED");
  } finally {
    await server.close();
  }
});

test("422 com recusa tipada no submit e 502 com 'Tentar novamente' sem vazar o corpo", async ({ page }) => {
  let attempt = 0;
  await stubApi(page, {
    submit: (route) => {
      attempt += 1;
      if (attempt === 1) return problem(route, 502);
      if (attempt === 2) return problem(route, 422, { reason_codes: ["MODEL_NOT_ENABLED"], audit_id: "aud-1" });
      return route.fulfill({ status: 202, json: { session_id: "sess-1", job_id: "job-1" } });
    },
  });
  const server = await open(page);
  try {
    await send(page, "1");
    await expect(page.getByTestId("quick-edit-error")).toContainText("serviço de edição falhou");
    await expect(page.locator("body")).not.toContainText("DETALHE-INTERNO");
    await page.getByTestId("quick-edit-retry").click();
    await expect(page.getByTestId("quick-edit-refused")).toBeVisible();
    await expect(page.locator("body")).not.toContainText("MODEL_NOT_ENABLED");
  } finally {
    await server.close();
  }
});

test("instrução vazia mostra mensagem própria sem chamar a API", async ({ page }) => {
  const seen = await stubApi(page);
  const server = await open(page);
  try {
    await page.getByTestId("quick-edit-submit").click();
    await expect(page.getByTestId("quick-edit-validation")).toHaveText("Escreva a instrução de edição.");
    expect(seen.submits).toHaveLength(0);
  } finally {
    await server.close();
  }
});

test("Google: Editar só habilita após o aceite; 409 pede novo aceite; 404 sem termos", async ({ page }) => {
  const seen = await stubApi(page);
  const accepted: string[] = [];
  let reads = 0;
  await page.route("**/api/v1/projects/proj-1/sources/geo-google-satellite/license-terms", (route) => {
    reads += 1;
    return route.fulfill({ status: 200, json: { license_text: reads === 1 ? "Termos v1 <b>x</b>" : "Termos v2", license_text_hash: "a".repeat(64) } });
  });
  await page.route("**/api/v1/projects/proj-1/sources/geo-google-satellite/license-acceptance", (route) => {
    accepted.push((route.request().postDataJSON() as { license_text_hash: string }).license_text_hash);
    // O servidor só conhece o texto v2: o hash do v1 é rejeitado com 409.
    return accepted.length === 1 ? problem(route, 409) : route.fulfill({ status: 201, json: { attestation_id: "att-1" } });
  });
  const server = await open(page, "?google");
  try {
    await expect(page.getByTestId("quick-edit-submit")).toBeDisabled();
    await page.getByTestId("quick-edit-license-open").click();
    await expect(page.getByTestId("quick-edit-license-text")).toHaveText("Termos v1 <b>x</b>");
    await page.getByRole("checkbox").check();
    await page.getByRole("button", { name: "Aceitar licença" }).click();
    await expect(page.getByTestId("quick-edit-license-notice")).toContainText("mudou");
    await expect(page.getByTestId("quick-edit-license-text")).toHaveText("Termos v2");
    await expect(page.getByTestId("quick-edit-submit")).toBeDisabled();
    await page.getByRole("checkbox").check();
    await page.getByRole("button", { name: "Aceitar licença" }).click();
    await expect(page.getByTestId("quick-edit-submit")).toBeEnabled();
    expect(accepted).toHaveLength(2);
    expect(accepted[0]).toMatch(/^[0-9a-f]{64}$/);
    expect(accepted[0]).not.toBe(accepted[1]);
    await send(page, "1");
    await expect(page.getByTestId("quick-edit-candidates")).toBeVisible();
    expect(seen.submits[0]?.["source_id"]).toBe("geo-google-satellite");
  } finally {
    await server.close();
  }
});

test("Google: termos não cadastrados (404) mostram mensagem clara", async ({ page }) => {
  await stubApi(page);
  await page.route("**/api/v1/projects/proj-1/sources/geo-google-satellite/license-terms", (route) => problem(route, 404));
  const server = await open(page, "?google");
  try {
    await page.getByTestId("quick-edit-license-open").click();
    await expect(page.getByTestId("quick-edit-license-error")).toContainText("não estão cadastrados");
    await expect(page.getByRole("button", { name: "Aceitar licença" })).toBeDisabled();
    await expect(page.getByTestId("quick-edit-submit")).toBeDisabled();
  } finally {
    await server.close();
  }
});

test("Google: 403 do servidor no envio mostra a mensagem de licença", async ({ page }) => {
  await stubApi(page, { submit: (route) => problem(route, 403) });
  await page.route("**/api/v1/projects/proj-1/sources/geo-google-satellite/license-terms", (route) =>
    route.fulfill({ status: 200, json: { license_text: "Termos", license_text_hash: "a".repeat(64) } }));
  await page.route("**/api/v1/projects/proj-1/sources/geo-google-satellite/license-acceptance", (route) =>
    route.fulfill({ status: 201, json: { attestation_id: "att-1" } }));
  const server = await open(page, "?google");
  try {
    await page.getByTestId("quick-edit-license-open").click();
    await page.getByRole("checkbox").check();
    await page.getByRole("button", { name: "Aceitar licença" }).click();
    await send(page, "1");
    await expect(page.getByTestId("quick-edit-error")).toContainText("licença");
  } finally {
    await server.close();
  }
});
