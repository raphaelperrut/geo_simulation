import { expect, test } from "@playwright/test";

// NOT_EXECUTED no sandbox (navegador indisponível); o CI do PR é a evidência.
// Simula a API por interceptação de rede (caminho relativo /api/v1/...), sem backend real.
test("painel Cache da área: pré-carrega, conclui e limpa", async ({ page }) => {
  await page.route("**/api/v1/projects/local/aoi-cache/preloads", (route) =>
    route.fulfill({ status: 202, json: { preload_id: "p1", status: "running" } }));
  await page.route("**/api/v1/projects/local/aoi-cache/preloads/p1", (route) =>
    route.fulfill({ json: { preload_id: "p1", status: "complete", expected: 4, obtained: 4, provenance: null } }));
  await page.route("**/api/v1/aoi-cache", (route) => route.fulfill({ json: { deleted: 4 } }));
  await page.goto("/");
  const panel = page.getByTestId("cache-aoi-panel");
  await expect(panel.getByRole("button", { name: "Pré-carregar área" })).toBeDisabled();
  await expect(panel.getByText("Uso sujeito aos termos da fonte")).toBeVisible();
  await panel.getByRole("button", { name: "Limpar cache" }).click();
  await panel.getByRole("button", { name: "Confirmar limpeza" }).click();
  await expect(panel.getByText("4 tiles apagados")).toBeVisible();
});
