# Upstash Workflow FastAPI Example

This is an example of how to use Upstash Workflow in a FastAPI project. You can learn more in [Workflow documentation for FastAPI](https://upstash.com/docs/workflow/quickstarts/fastapi).

## Development

> [!TIP]
> You can use [the `bootstrap.sh` script](https://github.com/upstash/workflow-py/tree/master/examples) to run this example with a local tunnel.
>
> Install [ngrok](https://ngrok.com/download), set `QSTASH_TOKEN` to the token from the [Upstash Console](https://console.upstash.com/qstash) and run the following command in the `workflow-py/examples` directory:
>
> ```
> bash bootstrap.sh fastapi
> ```

1. Create a virtual environment with Python 3.11 or newer

```sh
python -m venv venv
source venv/bin/activate
```

2. Install the dependencies

```bash
pip install -r requirements.txt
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
uvicorn main:app --reload
```

7. Send a `POST` request to the `/sleep` endpoint.

```bash
curl -X POST "http://localhost:8000/sleep" -H "Content-Type: application/json" -d '{"text": "hello world!"}'
```
