# Text Formatter MCP

A beginner-friendly **Model Context Protocol (MCP)** server written in Python.  
It gives AI assistants (such as ChatGPT or MCP Inspector) clean tools to format plain text into **Markdown**.

---

## What Can It Format?

| Tool Name | Purpose | Example Input | Example Output |
| :--- | :--- | :--- | :--- |
| `format_h2` | Level-2 heading (H2) | `My Heading` | `## My Heading` |
| `format_h3` | Level-3 subheading (H3) | `My Subheading` | `### My Subheading` |
| `format_paragraph` | Clean paragraph | `  This is my paragraph.  ` | `This is my paragraph.` |
| `format_quote` | Blockquote | `This is my quotation.` | `> This is my quotation.` |
| `format_text` | Combined tool using `style` (`h2`, `h3`, `paragraph`, `quote`) | `text="My Heading"`, `style="h2"` | `## My Heading` |

---

## Project Structure

```text
my-text-formatter/
│
├── server.py               # Starts the MCP server and exposes the 5 MCP tools
├── formatter.py            # Pure Python Markdown formatting and validation logic
├── requirements.txt        # Python packages needed by this project
├── README.md               # Beginner-friendly setup and usage guide
├── .gitignore              # Keeps .venv, cache files, and .env out of Git
├── .env.example            # Template for optional environment variables
│
└── tests/
    ├── test_formatter.py   # Automated tests for formatter.py
    └── test_server.py      # Automated tests for the MCP tools in server.py
```

---

## Windows Setup (PowerShell)

Open **PowerShell** inside the `my-text-formatter` folder and run these steps in order:

### 1. Create a virtual environment (`.venv`)

```powershell
python -m venv .venv
```

A **virtual environment** is an isolated folder for this project's Python packages so they do not conflict with other projects on your computer.

### 2. Activate `.venv`

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks the script with an execution policy message, run this once for the current session:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process
.\.venv\Scripts\Activate.ps1
```

When activated, you will see `(.venv)` at the start of your PowerShell prompt.

### 3. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

> **Note on SDK Version:** This project uses the official `mcp` Python SDK **v2.x** (`mcp>=2.3.0,<3.0.0`), where `FastMCP` was renamed to `MCPServer` (`from mcp.server.mcpserver import MCPServer`).

---

## Running Automated Tests

Make sure `(.venv)` is active, then run:

```powershell
python -m pytest -v
```

Every test should show `PASSED`.

---

## Starting the MCP Server (Streamable HTTP)

With `(.venv)` active:

```powershell
python server.py
```

You should see:

```text
Starting Text Formatter MCP (Streamable HTTP) at http://127.0.0.1:8000/mcp
INFO:     Started server process [...]
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

- **Endpoint URL:** `http://127.0.0.1:8000/mcp`
- **Press `Ctrl + C`** in the terminal when you want to stop the server.

*(Optional)* If an MCP client needs local **stdio** transport instead of HTTP:

```powershell
python server.py --transport stdio
```

---

## Testing with MCP Inspector

**MCP Inspector** is an official visual tool for listing and testing MCP tools in your browser.

1. Keep `python server.py` running in one PowerShell window.
2. Open a second PowerShell window in `my-text-formatter` and run:

```powershell
npx @modelcontextprotocol/inspector
```

3. When the Inspector opens in your browser:
   - Set **Transport Type** to **Streamable HTTP**.
   - Set **URL** to `http://127.0.0.1:8000/mcp`.
   - Click **Connect**.
   - Open the **Tools** tab, click **List Tools**, select any tool (such as `format_h2`), enter `My Heading` for `text`, and click **Run Tool**.

---

## Connecting to ChatGPT

ChatGPT runs in the cloud, so it **cannot** directly reach `http://127.0.0.1:8000/mcp` on your Windows PC.

### Important ChatGPT Account Requirements

According to OpenAI's official guide (*Connecting custom MCP servers in ChatGPT*, Article `12584461`):
- Custom MCP server connections are available on **ChatGPT Business**, **ChatGPT Enterprise**, and **ChatGPT Edu** workspaces on **ChatGPT web** (`chatgpt.com`).
- **ChatGPT Free** and standard individual **Plus** accounts do **not** have the custom MCP server connector menu in ChatGPT web (unless your workspace/plan enables it).
- In **Business/Enterprise/Edu** workspaces, workspace admins/owners must allow custom MCP servers (or grant you RBAC permission to create/test them).

### Option A (Recommended for Local Development): OpenAI Secure MCP Tunnel

A **Secure MCP Tunnel** lets your local PC open an **outbound** HTTPS connection to OpenAI so you do not have to expose your computer or router ports to the public internet.

1. In your **OpenAI Platform** dashboard (`platform.openai.com`), open the **Tunnels** section and create a new tunnel to get your `tunnel_id` (for example, `tunnel_...`).
2. Create an OpenAI API key that has **Tunnels Read + Use** permission.
3. Keep your secret values in environment variables (or a private `.env` file copied from `.env.example` — never share or commit `.env`):
   ```powershell
   $env:CONTROL_PLANE_API_KEY="your-api-key-here"
   $env:CONTROL_PLANE_TUNNEL_ID="tunnel_your_id_here"
   ```
4. Start your local MCP server (`python server.py`) or point OpenAI's official `tunnel-client` (`github.com/openai/tunnel-client`) to your local server.
5. In **ChatGPT web**:
   - Go to **Plugins** -> **+** -> **Add custom MCP server**.
   - Enter a name (for example, `Text Formatter MCP`).
   - Under **Connection**, choose **Tunnel** and select or paste your `tunnel_id`.
   - Review the safety notice and click **Create as a plugin** to discover the 5 formatting tools.

### Option B: Public HTTPS Endpoint (Production / Cloud Hosting)

If you host this server on a cloud platform with HTTPS (such as Azure, Railway, Fly.io, or a VPS with Nginx/Caddy + TLS):
1. Deploy the app behind HTTPS so its public URL is `https://your-domain.example.com/mcp`.
2. Set `MCP_ALLOWED_HOSTS` (and optionally `MCP_ALLOWED_ORIGINS`) in your server environment so DNS rebinding protection allows your domain.
3. Add authentication (such as OAuth / Bearer token verification) before exposing any public endpoint on the internet.
4. In ChatGPT web (**Plugins** -> **+** -> **Add custom MCP server**), choose the **HTTPS URL** connection option and enter `https://your-domain.example.com/mcp`.

---

## Security Practices Used in This Project

- **No hardcoded secrets:** Configuration uses environment variables and `.env` (which is ignored by `.gitignore`).
- **Localhost binding by default:** The server binds to `127.0.0.1` so other computers on the internet cannot reach it directly.
- **DNS rebinding protection:** Automatically enabled by the MCP SDK for `127.0.0.1` and `localhost`.
- **Strict input validation:** Empty text, whitespace-only text, non-string values, and unsupported styles are rejected with clear error messages.
- **No file-system or shell access:** Tools only transform strings in memory and are marked `read_only_hint=True`.
