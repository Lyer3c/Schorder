import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { apiClient } from "../api/client";
import { App } from "./App";

vi.mock("../api/client", () => ({
  apiClient: {
    GET: vi.fn(),
  },
}));

const getMock = vi.mocked(apiClient.GET);

beforeEach(() => {
  getMock.mockReset();
});

function renderRoute(route: string) {
  const client = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });

  return render(
    <QueryClientProvider client={client}>
      <MemoryRouter initialEntries={[route]}>
        <App />
      </MemoryRouter>
    </QueryClientProvider>,
  );
}

describe("App shell", () => {
  it("renders the not-found route", () => {
    renderRoute("/missing");

    expect(screen.getByText("页面不存在")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "返回应用首页" })).toHaveAttribute("href", "/");
  });

  it("renders readiness from the typed API client", async () => {
    getMock.mockResolvedValue({
      data: {
        status: "ready",
        checks: {
          database: { status: "ok", detail: null },
          redis: { status: "ok", detail: null },
        },
      },
      response: new Response(null, { status: 200 }),
    } as never);

    renderRoute("/");

    expect(await screen.findByText("READY")).toBeInTheDocument();
    expect(screen.getByText("数据库与 Redis 均可用")).toBeInTheDocument();
  });
});
