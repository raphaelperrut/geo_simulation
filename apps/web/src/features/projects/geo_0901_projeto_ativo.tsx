"use client";

import { useEffect, useState } from "react";

const PROJECTS_URL = "/api/v1/projects";
const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;

export function isProjectId(value: unknown): value is string {
  return typeof value === "string" && value.length === 36 && UUID.test(value);
}

type ActiveProject =
  | { readonly status: "loading"; readonly projectId?: undefined }
  | { readonly status: "ready"; readonly projectId: string }
  | { readonly status: "error"; readonly projectId?: undefined; readonly message: string };

const failure = (message = "Não foi possível acessar o projeto. Tente novamente."): ActiveProject =>
  ({ status: "error", message });

function httpFailure(status: number): ActiveProject {
  if (status === 401) return failure("Sua sessão expirou. Entre novamente.");
  if (status === 503) return failure("Serviço de projetos indisponível. Tente novamente em instantes.");
  return failure();
}

function projectField(project: unknown, key: string): unknown {
  return typeof project === "object" && project !== null ? (project as Record<string, unknown>)[key] : undefined;
}

function ready(project: unknown): ActiveProject {
  const id = projectField(project, "project_id");
  return isProjectId(id) ? { status: "ready", projectId: id.toLowerCase() } : failure();
}

async function loadProject(): Promise<ActiveProject> {
  try {
    const list = await fetch(PROJECTS_URL);
    if (list.status !== 200) return httpFailure(list.status);
    const projects: unknown = await list.json().catch(() => undefined);
    if (!Array.isArray(projects)) return failure();
    const active = (projects as unknown[]).find((project) => projectField(project, "archived_at") === null);
    if (active !== undefined) return ready(active);
    if (projects.some((project: unknown) => typeof projectField(project, "archived_at") !== "string")) return failure();

    const created = await fetch(PROJECTS_URL, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name: "Projeto local" }),
    });
    if (created.status !== 201) return httpFailure(created.status);
    return ready(await created.json().catch(() => undefined));
  } catch {
    return failure("Sem conexão para acessar o projeto. Verifique sua internet.");
  }
}

// Compartilha apenas a requisição em andamento, inclusive durante o remonte do Strict Mode.
let inFlight: Promise<ActiveProject> | undefined;

export function useActiveProject(): ActiveProject {
  const [project, setProject] = useState<ActiveProject>({ status: "loading" });

  useEffect(() => {
    let current = true;
    inFlight ??= loadProject().finally(() => { inFlight = undefined; });
    void inFlight.then((result) => { if (current) setProject(result); });
    return () => { current = false; };
  }, []);

  return project;
}
