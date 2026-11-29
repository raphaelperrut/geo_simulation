import { expect, test, type Page } from "@playwright/test";

const APP = "http://127.0.0.1:3100";
const ORIGIN = "https://tiles.example.com";
const SECRET = "Bearer exemplo-e2e";
const TILE = /^\/mapa\/\d+\/\d+\/\d+\.png$/;
const PNG = Buffer.from("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR4nGMwj6r4DwAD3gIJkP7DzAAAAABJRU5ErkJggg==", "base64");

async function mockTiles(page: Page) {
  let deny = true;
  const tiles: string[] = [];
  const unexpected: string[] = [];
  await page.route("**/*", async (route) => {
    const request = route.request();
    const url = new URL(request.url());
    if (url.origin === APP && !url.pathname.endsWith("/data-sources")) {
      await route.continue();
      return;
    }
    if (url.origin !== ORIGIN || !TILE.test(url.pathname) || url.search) {
      unexpected.push(url.origin);
      await route.abort();
      return;
    }
    const headers = {
      "access-control-allow-origin": APP,
      "access-control-allow-methods": "GET",
      "access-control-allow-headers": "authorization",
    };
    if (request.method() === "OPTIONS") {
      await route.fulfill({ status: 204, headers });
      return;
    }
    tiles.push(request.headers().authorization ?? "");
    await route.fulfill(deny ? { status: 403, headers } : { status: 200, headers, contentType: "image/png", body: PNG });
  });

  return { tiles, unexpected, allow: () => { deny = false; } };
}

test("fonte local carrega tiles, permite nova tentativa e some ao remover ou recarregar", async ({ page }) => {
  const { tiles, unexpected, allow } = await mockTiles(page);
  await page.goto("/");
  await expect(page.getByRole("radio", { name: "Fundo plano" })).toBeChecked();
  await page.getByText("Adicionar fonte de mapa").click();
  const form = page.getByRole("form", { name: "Fonte de mapa" });
  const add = async (name: string, base = false) => {
    await form.getByLabel("Nome da fonte").fill(name);
    await form.getByLabel("URL da fonte").fill(`${ORIGIN}/mapa/{z}/{x}/{y}.png`);
    if (base) await form.getByLabel("Exibir como").selectOption("base");
    await form.getByLabel("Cabeçalho de autenticação (opcional)").selectOption("Authorization");
    const authInput = form.getByLabel("Valor de autenticação");
    await authInput.fill(SECRET);
    await expect(authInput).toHaveAttribute("type", "password");
    await expect(authInput).not.toHaveAttribute("value", SECRET);
    await form.getByRole("button", { name: "Adicionar fonte" }).click();
    await expect(authInput).toHaveValue("");
  };
  expect(tiles).toEqual([]);
  expect(unexpected).toEqual([]);
  await add("Cartografia");
  await expect(page.getByRole("switch", { name: "Cartografia" })).toBeChecked();
  await expect(page.getByRole("alert").filter({ hasText: "A fonte recusou o acesso." })).toContainText(ORIGIN);
  await expect(page.locator("body")).not.toContainText(SECRET);
  const failedCount = tiles.length;
  allow();
  await page.getByRole("button", { name: "Tentar novamente: Cartografia" }).click();
  await expect.poll(() => tiles.length).toBeGreaterThan(failedCount);
  await expect(page.getByRole("alert").filter({ hasText: "A fonte recusou o acesso." })).toHaveCount(0);
  expect(new Set(tiles)).toEqual(new Set([SECRET]));
  await page.getByRole("button", { name: "Remover Cartografia" }).click();
  await expect(page.getByRole("switch", { name: "Cartografia" })).toHaveCount(0);

  await add("Cartografia base", true);
  await expect(page.getByRole("radio", { name: "Cartografia base" })).toBeChecked();
  await page.getByRole("button", { name: "Remover Cartografia base" }).click();
  await expect(page.getByRole("radio", { name: "Fundo plano" })).toBeChecked();

  await add("Cartografia temporária");
  await expect(page.getByRole("switch", { name: "Cartografia temporária" })).toBeChecked();
  await page.reload();
  await expect(page.getByRole("switch", { name: "Cartografia temporária" })).toHaveCount(0);
  expect(unexpected).toEqual([]);
});
