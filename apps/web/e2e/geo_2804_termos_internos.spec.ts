import { expect, test } from "@playwright/test";

test("termos internos: versao 0-provisorio, texto e hash legiveis no modal", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("button", { name: "Ler e aceitar os termos" }).click();
  const termos = page.getByTestId("termos-internos");
  await expect(termos.getByRole("note")).toHaveText("TEXTO PROVISÓRIO");
  await expect(termos.getByTestId("termos-version")).toHaveText("0-provisorio");
  await expect(termos.getByTestId("termos-text")).toHaveText(
    "Mensagem temporária, depois modifique isso antes da entrega do sistema",
  );
  await expect(termos.getByTestId("termos-hash")).toHaveText(/^[0-9a-f]{64}$/);
  await expect(termos.getByTestId("termos-integridade")).toContainText("Integridade verificada");
  await expect(termos.getByRole("alert")).toHaveCount(0);
});
