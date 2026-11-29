import { expect, test } from "@playwright/test";

const ORIGIN = "http://127.0.0.1:3100";

test("mapa: controles, escala, coordenadas e troca de camada sem requisicoes externas", async ({ page }) => {
  const external: string[] = [];
  page.on("request", (request) => {
    const url = request.url();
    if (!url.startsWith(ORIGIN) && !url.startsWith("blob:") && !url.startsWith("data:")) {
      external.push(url);
    }
  });
  await page.goto("/");
  const map = page.getByTestId("map-area");
  await expect(map.getByRole("button", { name: "Aproximar" })).toBeVisible();
  await expect(map.getByRole("button", { name: "Afastar" })).toBeVisible();
  await expect(map.getByText("EPSG:4326")).toBeVisible();
  const scale = map.getByTestId("scale-bar");
  await expect(scale).toHaveText(/\d+ (m|km)/);

  const webgl = await page.locator("canvas").count();
  if (webgl > 0) {
    const before = await scale.textContent();
    await map.getByRole("button", { name: "Aproximar" }).click();
    await expect(scale).not.toHaveText(before ?? "");
    const box = await page.locator("canvas").first().boundingBox();
    if (box) {
      await page.mouse.move(box.x + box.width / 2, box.y + box.height / 3);
      await expect(map.getByTestId("cursor-readout")).toHaveText(/-?\d+\.\d{5}, -?\d+\.\d{5}/);
      await page.mouse.move(0, 0);
      await expect(map.getByTestId("cursor-readout")).toContainText("—");
    }
  } else {
    await expect(page.getByRole("alert")).toContainText("WebGL");
  }

  const select = map.getByRole("combobox", { name: "Camada" });
  await expect(select.locator("option")).toHaveText(["Fundo plano", "Grade de referência"]);
  await select.selectOption("grid");
  await expect(select).toHaveValue("grid");
  expect(external).toEqual([]);
});
