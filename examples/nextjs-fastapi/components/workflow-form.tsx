"use client";

import { useSearchParams } from "next/navigation";
import { FormEvent, useState } from "react";

const routes = ["/api/py/sleep", "/api/py/call", "/api/py/auth"];

const fieldClass =
  "mt-1 block w-full rounded-md border border-neutral-400 bg-white px-3 py-2 dark:border-neutral-600 dark:bg-neutral-950";

type Result = { runId: string } | { error: string };

export function WorkflowForm() {
  const search = useSearchParams().get("function");
  const [route, setRoute] = useState(
    routes.find((r) => r === search) ?? routes[0],
  );
  const [password, setPassword] = useState("secret_password");
  const [requestBody, setRequestBody] = useState(
    '{"date":123,"email":"my@mail.com","amount":10}',
  );
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<Result>();

  const startWorkflow = async (): Promise<Result> => {
    let payload: unknown;
    try {
      payload = JSON.parse(requestBody);
    } catch {
      return { error: "The body is not valid JSON." };
    }

    try {
      const response = await fetch(route, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          authentication: `Bearer ${password}`,
        },
        body: JSON.stringify({ payload }),
      });
      const data = await response.json();
      return response.ok
        ? { runId: data.workflowRunId }
        : { error: data.message ?? `Failed with status ${response.status}.` };
    } catch {
      return {
        error: "Could not start the workflow. Is the FastAPI server running?",
      };
    }
  };

  const handleSend = async (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    setLoading(true);
    setResult(undefined);
    setResult(await startWorkflow());
    setLoading(false);
  };

  return (
    <form
      onSubmit={handleSend}
      className="grid gap-4 rounded-md border border-neutral-300 bg-white p-5 dark:border-neutral-700 dark:bg-neutral-900"
    >
      <label className="text-sm font-medium">
        Route
        <select
          value={route}
          onChange={(e) => setRoute(e.target.value)}
          className={fieldClass}
        >
          {routes.map((r) => (
            <option key={r}>{r}</option>
          ))}
        </select>
      </label>

      {route === "/api/py/auth" && (
        <label className="text-sm font-medium">
          Password
          <input
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className={fieldClass}
          />
        </label>
      )}

      <label className="text-sm font-medium">
        Body (JSON)
        <textarea
          value={requestBody}
          onChange={(e) => setRequestBody(e.target.value)}
          rows={3}
          spellCheck={false}
          className={`${fieldClass} font-mono`}
        />
      </label>

      <button
        disabled={loading}
        className="cursor-pointer justify-self-start rounded-md bg-[#00C98D] px-4 py-2 text-sm font-medium text-neutral-950 disabled:cursor-wait disabled:opacity-60"
      >
        {loading ? "Starting..." : "Start workflow"}
      </button>

      <div aria-live="polite" className="text-sm wrap-anywhere empty:hidden">
        {result &&
          ("error" in result ? (
            <p className="text-red-700 dark:text-red-400">{result.error}</p>
          ) : (
            <p>
              Workflow started. Run ID:{" "}
              <code className="font-mono">{result.runId}</code>
            </p>
          ))}
      </div>
    </form>
  );
}
