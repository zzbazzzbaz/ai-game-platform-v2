/** 游戏 / 会话 / 版本接口。 */

import { apiFetch } from "./client";

export type SandboxMode = "browser" | "lite";

export interface GameResponse {
  game_id: string;
  name: string;
  status: string;
  sandbox_mode: SandboxMode;
  sandbox_id: string | null;
  public_url: string | null;
  created_at: string;
  updated_at?: string;
}

export interface ThreadResponse {
  thread_id: string;
  game_id: string;
  title: string;
  status: string;
  created_at: string;
  updated_at?: string;
}

export interface VersionResponse {
  version_id: string;
  seq: number;
  status: string;
  note: string;
  revision: string | null;
  created_at: string;
  deployed_at: string | null;
}

export interface PublishResponse {
  game_id: string;
  version_id: string;
  seq: number;
  status: string;
  public_url: string | null;
}

export interface CreateDemoResponse {
  game_id: string;
  thread_id: string;
  kickoff_prompt: string;
}

export function listGames(): Promise<GameResponse[]> {
  return apiFetch<GameResponse[]>("/games");
}

export function createGame(name: string, sandboxMode: SandboxMode): Promise<GameResponse> {
  return apiFetch<GameResponse>("/games", {
    method: "POST",
    body: { name, sandbox_mode: sandboxMode },
  });
}

export function getGame(gameId: string): Promise<GameResponse> {
  return apiFetch<GameResponse>(`/games/${gameId}`);
}

export function listThreads(gameId: string): Promise<ThreadResponse[]> {
  return apiFetch<ThreadResponse[]>(`/games/${gameId}/threads`);
}

export function createThread(gameId: string, title: string): Promise<ThreadResponse> {
  return apiFetch<ThreadResponse>(`/games/${gameId}/threads`, {
    method: "POST",
    body: { title },
  });
}

export function listVersions(gameId: string): Promise<VersionResponse[]> {
  return apiFetch<VersionResponse[]>(`/games/${gameId}/versions`);
}

export function publishGame(
  gameId: string,
  body: { thread_id?: string; name?: string },
): Promise<PublishResponse> {
  return apiFetch<PublishResponse>(`/games/${gameId}/publish`, {
    method: "POST",
    body,
  });
}

/** 复制当前项目，创建一个独立的体验版项目；改造由新会话里的 agent 执行。 */
export function createDemo(gameId: string): Promise<CreateDemoResponse> {
  return apiFetch<CreateDemoResponse>(`/games/${gameId}/demos`, {
    method: "POST",
  });
}
