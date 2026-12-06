import { expect, test } from "@playwright/test";

// NOT_EXECUTED no sandbox (navegador indisponível); o CI do PR é a evidência.
// O JobProgressPanel ainda não está montado em página (Lote 5); este spec só roda quando houver a montagem.
// Simula a API por interceptação de rede (caminho relativo /api/v1/...), sem backend real.
test("painel de progresso: recebe eventos SSE até concluir", async ({ page }) => {
  const frame = (lifecycle: string) =>
    `event: progress\nid: 1\ndata: ${JSON.stringify({ job_id: "j1", state: "RUNNING", progress_phase: null, lifecycle, message: "Mensagem do servidor", attempts: 1, error_code: null, artifacts: [], updated_at: "2026-01-01T00:00:00Z" })}\n\n`;
  await page.route("**/api/v1/projects/local/jobs/j1/events", (route) =>
    route.fulfill({ status: 200, contentType: "text/event-stream", body: frame("running") + frame("completed") }));
  await page.goto("/");
  const panel = page.getByTestId("job-progress-panel");
  await expect(panel.getByText("Mensagem do servidor")).toBeVisible();
  await expect(panel.getByRole("status")).toHaveText("Etapa: Concluído");
});
