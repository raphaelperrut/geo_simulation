import { expect, test } from "@playwright/test";

test("app abre com landmarks pt-BR e area de mapa vazia identificada", async ({ page }) => {
  const external: string[] = [];
  page.on("request", (request) => {
    if (!request.url().startsWith("http://127.0.0.1:3100")) {
      external.push(request.url());
    }
  });
  await page.goto("/");
  await expect(page.locator("html")).toHaveAttribute("lang", "pt-BR");
  await expect(page.getByRole("banner")).toBeVisible();
  await expect(page.getByRole("heading", { level: 1 })).toHaveCount(1);
  await expect(page.getByRole("complementary", { name: "Painel lateral" })).toBeVisible();
  await expect(page.getByRole("main")).toBeVisible();
  await expect(page.getByText("Nenhuma camada")).toBeVisible();
  const map = page.getByRole("region", { name: "Area do mapa" });
  await expect(map).toBeVisible();
  await expect(map).toHaveAttribute("data-testid", "map-area");
  await expect(page.locator("canvas")).toHaveCount(0);
  expect(external).toEqual([]);
});

test("skip-link recebe foco visivel pelo teclado", async ({ page }) => {
  await page.goto("/");
  await page.keyboard.press("Tab");
  await expect(page.getByRole("link", { name: "Ir para o conteúdo principal" })).toBeFocused();
});
