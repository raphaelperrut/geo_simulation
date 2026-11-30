import { expect, test } from "@playwright/test";

const ORIGIN = "http://127.0.0.1:3100";

test("modal de responsabilidade: Editar bloqueado ate o aceite, foco e sem requisicoes externas", async ({ page }) => {
  const external: string[] = [];
  page.on("request", (request) => {
    const url = request.url();
    if (!url.startsWith(ORIGIN) && !url.startsWith("blob:") && !url.startsWith("data:")) {
      external.push(url);
    }
  });
  await page.goto("/");
  const panel = page.getByRole("complementary", { name: "Painel lateral" });
  const editar = panel.getByRole("button", { name: "Editar" });
  await expect(editar).toBeDisabled();

  const gatilho = panel.getByRole("button", { name: "Ler e aceitar os termos" });
  await gatilho.click();
  const dialog = page.getByRole("dialog", { name: "Termos de responsabilidade" });
  await expect(dialog).toHaveAttribute("aria-modal", "true");
  await expect(dialog.getByText("TEXTO PROVISÓRIO")).toBeVisible();
  await expect(dialog.getByRole("button", { name: "Aceitar" })).toBeDisabled();

  await page.keyboard.press("Escape");
  await expect(dialog).toBeHidden();
  await expect(gatilho).toBeFocused();
  await expect(editar).toBeDisabled();

  await gatilho.click();
  await dialog.getByRole("checkbox", { name: "Li e aceito os termos" }).check();
  await dialog.getByRole("button", { name: "Aceitar" }).click();
  await expect(editar).toBeEnabled();
  await expect(editar).toBeFocused();
  await editar.click();
  await expect(panel.getByText("Edição ainda não disponível")).toBeVisible();

  await page.reload();
  await expect(panel.getByRole("button", { name: "Editar" })).toBeDisabled();
  expect(external).toEqual([]);
});
