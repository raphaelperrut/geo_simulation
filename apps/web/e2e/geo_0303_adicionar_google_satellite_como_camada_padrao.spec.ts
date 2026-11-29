import { expect, test } from "@playwright/test";

const ORIGIN = "http://127.0.0.1:3100";
const TEMPLATE = "https://tiles.example.com/{z}/{x}/{y}.png?key=example";
const TILE = /^https:\/\/tiles\.example\.com\/\d+\/\d+\/\d+\.png\?key=example$/;
const CONFIG = process.env.NEXT_PUBLIC_GEO_GOOGLE_SATELLITE_URL ?? "";
const TERMS = "Uso sujeito aos termos do provedor";

function isExternal(url: string): boolean {
  return !url.startsWith(`${ORIGIN}/`) && !url.startsWith("blob:") && !url.startsWith("data:");
}

test("sem configuração, a base satélite é desabilitada e o mapa fica offline", async ({ page }) => {
  test.skip(CONFIG !== "", "Execute com NEXT_PUBLIC_GEO_GOOGLE_SATELLITE_URL vazia.");
  const external: string[] = [];
  page.on("request", (request) => {
    if (isExternal(request.url())) external.push(new URL(request.url()).origin);
  });
  await page.goto("/");
  const satellite = page.getByRole("radio", { name: "Google Satellite" });
  await expect(satellite).toBeDisabled();
  await expect(satellite).toHaveAccessibleDescription("Não configurada: defina NEXT_PUBLIC_GEO_GOOGLE_SATELLITE_URL");
  await expect(page.getByRole("radio", { name: "Fundo plano" })).toBeChecked();
  const badges = page.getByText(TERMS, { exact: true });
  await expect(badges).toHaveCount(2);
  await expect(badges.last()).toHaveAttribute("aria-hidden", "true");
  await expect(page.getByText("Imagens © Google")).toHaveCount(0);
  await expect(page.locator("canvas").or(page.getByRole("alert"))).toBeVisible();
  await expect(page.getByRole("button", { name: "Aproximar" })).toBeVisible();
  expect(external).toEqual([]);
});

test("com configuração, solicita somente tiles e mantém falha visível até nova tentativa", async ({ page }) => {
  test.skip(CONFIG !== TEMPLATE, "Inicie um servidor novo com o template reservado documentado no plano.");
  const unexpected: string[] = [];
  let requests = 0;
  let fail = true;
  // PNG válido de 1×1 px; nenhuma imagem é obtida de um provedor.
  const png = Buffer.from("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR4nGMwj6r4DwAD3gIJkP7DzAAAAABJRU5ErkJggg==", "base64");
  await page.route("**/*", async (route) => {
    const url = route.request().url();
    if (!isExternal(url)) {
      await route.continue();
    } else if (TILE.test(url)) {
      requests += 1;
      await route.fulfill(fail ? { status: 503 } : { status: 200, headers: { "access-control-allow-origin": ORIGIN }, contentType: "image/png", body: png });
    } else {
      unexpected.push(new URL(url).origin);
      await route.abort();
    }
  });

  await page.goto("/");
  await expect(page.getByRole("radio", { name: "Google Satellite" })).toBeChecked();
  await expect(page.getByText("Imagens © Google")).toBeVisible();
  const alert = page.getByRole("alert");
  await expect(alert).toHaveText("Algumas imagens do mapa não puderam ser carregadas.");
  expect(requests).toBeGreaterThan(0);
  await expect(page.locator("body")).not.toContainText("key=example");

  const before = requests;
  fail = false;
  await page.getByRole("button", { name: "Tentar novamente" }).click();
  await expect.poll(() => requests).toBeGreaterThan(before);
  await expect(alert).toHaveCount(0);
  await expect(page.getByText("Carregando imagens do mapa…")).toHaveCount(0);

  fail = true;
  await page.reload();
  await expect(alert).toHaveText("Algumas imagens do mapa não puderam ser carregadas.");
  await page.getByRole("radio", { name: "Fundo plano" }).check();
  await expect(alert).toHaveCount(0);
  await expect(page.getByRole("button", { name: "Tentar novamente" })).toHaveCount(0);
  await expect(page.getByText("Imagens © Google")).toHaveCount(0);
  expect(unexpected).toEqual([]);
});
