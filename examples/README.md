# Workflow Examples

This directory has example projects for Upstash Workflow with different frameworks.

## How to Run

There are three alternatives:

1. Run [the QStash development server](https://upstash.com/docs/workflow/howto/local-development/development-server) and the example project locally. The README of each example explains how. You don't need an Upstash account.
2. Run the app locally and [create a local tunnel with ngrok](https://upstash.com/docs/workflow/howto/local-development/local-tunnel) so that QStash can call it. The `bootstrap.sh` script does this.
3. Deploy the app and use the interface to call it.

### `bootstrap.sh` Script

First, install [ngrok](https://ngrok.com/download) and set the environment variable `QSTASH_TOKEN`. Leave `QSTASH_URL` unset.

The `bootstrap.sh` script makes it possible to start an example workflow project and create an ngrok tunnel in one script. To run it, choose the framework:

```
bash bootstrap.sh <example-framework>
```

Here is an example call:

```
bash bootstrap.sh nextjs-fastapi
```

Here is what the script does in a nutshell:

* create an ngrok tunnel from `localhost:8000`
* Public URL of the tunnel is inferred from the ngrok logs. This URL is set to the `UPSTASH_WORKFLOW_URL` environment variable.
* `pip install` and framework-specific commands are executed in the example directory

To use the app, simply send a request through the interface or use the `curl` command.

You will be able to see the workflow executing in the console logs. You can also monitor the events in [the QStash tab of Upstash Console](https://console.upstash.com/qstash?tab=workflow).
