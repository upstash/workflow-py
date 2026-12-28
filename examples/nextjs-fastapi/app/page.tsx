import { Suspense } from "react";
import { WorkflowForm } from "@/components/workflow-form";

export default function HomePage() {
  return (
    <main className="mx-auto max-w-[640px] px-5 py-12">
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img src="/upstash-logo.svg" alt="Upstash" className="mb-6 w-8" />
      <h1 className="text-2xl font-semibold">
        Upstash Workflow with Next.js and FastAPI
      </h1>
      <p className="mt-2 text-neutral-600 dark:text-neutral-400">
        Select a route and start its workflow. The routes are defined in{" "}
        <code className="font-mono text-sm">api/index.py</code>.
      </p>
      <nav className="mt-4 flex gap-4 text-sm">
        <a
          className="underline underline-offset-4"
          href="https://upstash.com/docs/workflow/quickstarts/nextjs-fastapi"
        >
          Docs
        </a>
        <a
          className="underline underline-offset-4"
          href="https://github.com/upstash/workflow-py/tree/master/examples/nextjs-fastapi"
        >
          Repository
        </a>
      </nav>

      <section className="mt-8">
        {/* The form reads the ?function= search parameter */}
        <Suspense fallback={<p>Loading...</p>}>
          <WorkflowForm />
        </Suspense>
      </section>

      <section className="mt-8 grid gap-2 text-sm text-neutral-600 dark:text-neutral-400">
        <p>
          The steps print their input and output to the terminal of the FastAPI
          server. If you use Upstash, you can also see the run in the{" "}
          <a
            className="underline underline-offset-4"
            href="https://console.upstash.com/qstash?tab=workflow"
          >
            Upstash Console
          </a>
          .
        </p>
        <p>
          Upstash needs a public URL to call a server on your computer. Use the{" "}
          <a
            className="underline underline-offset-4"
            href="https://upstash.com/docs/workflow/howto/local-development/development-server"
          >
            local QStash server
          </a>{" "}
          or a{" "}
          <a
            className="underline underline-offset-4"
            href="https://upstash.com/docs/workflow/howto/local-development/local-tunnel"
          >
            tunnel
          </a>
          .
        </p>
      </section>
    </main>
  );
}
