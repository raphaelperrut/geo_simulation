import { expect, test } from "@playwright/test";

const ORIGIN = "http://127.0.0.1:3100";

test("painel de camadas: base exclusiva, overlay liga/desliga, opacidade e ordem sem requisicoes externas", async ({ page }) => {
  const external: string[] = [];
  page.on("request", (request) => {
    const url = request.url();
    if (!url.startsWith(ORIGIN) && !url.startsWith("blob:") && !url.startsWith("data:")) {
      external.push(url);
    }
  });
  await page.goto("/");
  const panel = page.getByRole("complementary", { name: "Painel lateral" }).getByTestId("layer-panel");
  await expect(panel).toBeVisible();
  await expect(panel.getByRole("radio", { name: "Fundo plano" })).toBeChecked();

  const grid = panel.getByRole("switch", { name: "Grade de referência" });
  await grid.focus();
  await page.keyboard.press("Space");
  await expect(grid).toBeChecked();
  await expect(panel.getByTestId("layers-live")).toContainText("Grade de referência ativada");

  const slider = panel.getByRole("slider");
  await slider.focus();
  await page.keyboard.press("ArrowLeft");
  await expect(panel.getByText("Opacidade 95%")).toBeVisible();

  await expect(panel.getByRole("button", { name: "Subir" })).toBeDisabled();
  await expect(panel.getByRole("button", { name: "Descer" })).toBeDisabled();
  expect(external).toEqual([]);
});
