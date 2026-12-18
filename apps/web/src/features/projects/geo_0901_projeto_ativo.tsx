"use client";

import { useEffect, useState } from "react";

export const PROJECTS_URL = "/api/v1/projects";
const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;

export function isProjectId(value: unknown): value is string {
  return typeof value === "string" && value.length === 36 && UUID.test(value);
}

export interface Project { project_id: string; name: string; archived_at: string | null }
export const LAST_SCENARIO = "geo:projects:last-scenario";

export function rememberProject(id: string | undefined) {
  try {
    if (id) localStorage.setItem(LAST_SCENARIO, id);
    else localStorage.removeItem(LAST_SCENARIO);
  } catch { /* O armazenamento pode estar desativado. */ }
}

function lastProject() {
  try { return localStorage.getItem(LAST_SCENARIO); }
  catch { return null; }
}

type ActiveProject =
  | { readonly status: "loading"; readonly projectId?: undefined }
  | { readonly status: "ready"; readonly projectId: string; readonly projects: Project[] }
  | { readonly status: "error"; readonly projectId?: undefined; readonly message: string };

const failure = (message = "Não foi possível acessar o projeto. Tente novamente."): ActiveProject =>
  ({ status: "error", message });

function httpFailure(status: number): ActiveProject {
  if (status === 401) return failure("Sua sessão expirou. Entre novamente.");
  if (status === 503) return failure("Serviço de projetos indisponível. Tente novamente em instantes.");
  return failure();
}

export function isProject(value: unknown): value is Project {
  const project = value as Partial<Project> | null;
  return isProjectId(project?.project_id) && typeof project.name === "string" &&
    (project.archived_at === null || typeof project.archived_at === "string");
}

function ready(projects: Project[]): ActiveProject {
  const last = lastProject();
  const selected = projects.find((item) => item.project_id === last) ?? projects[0];
  return selected ? { status: "ready", projectId: selected.project_id, projects } : failure();
}

async function loadProject(): Promise<ActiveProject> {
  try {
    const active: Project[] = [];
    for (let offset = 0; ; offset += 50) {
      const list = await fetch(offset === 0 ? PROJECTS_URL : `${PROJECTS_URL}?offset=${String(offset)}`);
      if (list.status !== 200) return httpFailure(list.status);
      const page: unknown = await list.json().catch(() => undefined);
      if (!Array.isArray(page) || !page.every(isProject)) return failure();
      active.push(...page.filter((project) => project.archived_at === null));
      if (page.length < 50) break;
    }
    if (active.length) return ready(active);
    return await createFirst();
  } catch {
    return failure("Sem conexão para acessar o projeto. Verifique sua internet.");
  }
}

async function createFirst(): Promise<ActiveProject> {
  const created = await fetch(PROJECTS_URL, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name: "Cenário 1" }),
  });
  if (created.status !== 201) return httpFailure(created.status);
  const project: unknown = await created.json().catch(() => undefined);
  return isProject(project) && project.archived_at === null ? ready([project]) : failure();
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
