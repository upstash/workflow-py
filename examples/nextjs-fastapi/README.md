[![Deploy with Vercel](https://vercel.com/button)](https://vercel.com/new/clone?repository-url=https%3A%2F%2Fgithub.com%2Fupstash%2Fworkflow-py%2Ftree%2Fmaster%2Fexamples%2Fnextjs-fastapi\&env=QSTASH_TOKEN\&envDescription=You%20can%20access%20this%20variable%20from%20Upstash%20Console%20under%20QStash%20page.\&envLink=https%3A%2F%2Fconsole.upstash.com%2Fqstash\&project-name=workflow-nextjs-fastapi\&repository-name=workflow-nextjs-fastapi\&demo-title=Upstash%20Workflow%20Example\&demo-description=Next.js%20FastAPI%20application%20utilizing%20Upstash%20Workflow.)

# Upstash Workflow Next.js & FastAPI Example

This project has some routes showcasing how Upstash Workflow can be used in a Next.js & FastAPI project. You can learn more in [Workflow documentation for Next.js & FastAPI](https://upstash.com/docs/workflow/quickstarts/nextjs-fastapi).

## Deploying the Project at Vercel

To deploy the project, you can simply use the `Deploy with Vercel` button at the top of this README. If you want to edit the project and deploy it, you can read the rest of this section.

To deploy the project at vercel and try the endpoints, you should start with setting up the project by running:

```
vercel
```

Next, you should go to vercel.com, find your project and add `QSTASH_TOKEN` to its environment variables. You can find the token in the [Upstash Console](https://console.upstash.com/qstash). To accept only the requests that come from QStash, also add `QSTASH_CURRENT_SIGNING_KEY` and `QSTASH_NEXT_SIGNING_KEY`. The form on the page calls the endpoints directly, so it stops working once the keys are set: start the workflows through QStash instead. See [Secure a Workflow](https://upstash.com/docs/workflow/howto/security).

Once you add the environment variables, you can deploy the project with:

```
vercel --prod
```

Note that the project won't work in preview. It should be deployed to production like above. This is because preview requires authentication.

Once you have the app deployed, you can go to the deployment and call the endpoints using the form on the page.

You can observe the logs at [Upstash console under the Workflow tab](https://console.upstash.com/qstash?tab=workflow) or vercel.com to see your workflow operate.

## Local Development

> [!TIP]
> You can use [the `bootstrap.sh` script](https://github.com/upstash/workflow-py/tree/master/examples) to run this example with a local tunnel.
>
> Install [ngrok](https://ngrok.com/download), set `QSTASH_TOKEN` to the token from the [Upstash Console](https://console.upstash.com/qstash) and run the following command in the `workflow-py/examples` directory:
>
> ```
> bash bootstrap.sh nextjs-fastapi
> ```

1. Create a virtual environment with Python 3.11 or newer

```sh
python -m venv venv
source venv/bin/activate
```

2. Install the dependencies. The Python packages are installed when the development server starts

```bash
npm install
```

3. Start the local QStash server in another terminal. It prints a `QSTASH_TOKEN`.

```bash
npx @upstash/qstash-cli dev
```

4. Create the `.env` file, and set `QSTASH_TOKEN` in it

```bash
cp .env.example .env
```

To use Upstash instead of the local server, remove `QSTASH_URL`, take the token from the [Upstash Console](https://console.upstash.com/qstash), and set `UPSTASH_WORKFLOW_URL` to the URL of a [local tunnel](https://upstash.com/docs/workflow/howto/local-development/local-tunnel) to port 8000.

5. Set the environment variables

```bash
source .env
```

6. Run the development server

```bash
npm run dev
```

The FastAPI server will be running at `localhost:8000` and the Next.js server will be running at `localhost:3000`. Visit `http://localhost:3000` to see the app.
