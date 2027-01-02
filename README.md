<p>
  <a href="https://tehtu.com">
    <img src="plugins/tehtu-accounts/assets/icon.png" alt="Tehtu Accounts" width="64" height="64">
  </a>
</p>

# Tehtu Plugins

Official Claude, OpenAI Codex, and Google Antigravity plugin marketplace for
**Tehtu Accounts** ([tehtu.com](https://tehtu.com) · [app](https://tehtu.app) · [docs](https://docs.tehtu.com)),
operated by OÜ HMB tech.

> [!IMPORTANT]
> Review previews, VAT rates, and accounting details before confirming any
> write or email send. Recording a payment updates the books. A separate
> pending LHV payment still needs a signature in the bank. See the [Tehtu Privacy Policy](https://tehtu.com/privacy) and
> [Terms of Service](https://tehtu.com/terms).

## Plugins

| Plugin | Description | Version |
| --- | --- | --- |
| [**tehtu-accounts**](plugins/tehtu-accounts) | Estonian bookkeeping in Tehtu Accounts: company setup, bookkeeping migration, live and snapshot financial reports, draft invoices, offers, bank matching, expenses, KMD VAT return checks, and connector feedback. | See `plugin.json` |

## Installation

Choose one connection per client. The plugin includes the hosted Tehtu MCP
connector. If you prefer a manual connection without the skills, follow
[the setup guide](plugins/tehtu-accounts/SETUP.md#connect-without-installing-the-plugin).
After sign-in, [check your profile and companies](plugins/tehtu-accounts/SETUP.md#check-the-connection)
before changing records.

### Claude Code (one-step install)

```text
/plugin install tehtu-accounts --marketplace tehtu/plugins
```

Or from your terminal:

```sh
claude plugin marketplace add tehtu/plugins
claude plugin install tehtu-accounts@tehtu
```

Verify installation:

```sh
claude plugin list
```

Update to the latest version:

```sh
claude plugin marketplace update tehtu
```

### Claude Desktop / Cowork

Open **Cowork → Customize → Plugins**, add the `tehtu/plugins` marketplace,
enable **Tehtu Accounts**, and start a new conversation. See
[plugins/tehtu-accounts/SETUP.md](plugins/tehtu-accounts/SETUP.md) for single-connection
rules, available `/` commands, and live report Artifact prerequisites.

### OpenAI Codex CLI

```sh
codex plugin marketplace add tehtu/plugins
codex plugin add tehtu-accounts@tehtu
codex mcp login tehtu-accounts
```

`codex plugin add` registers the bundled `tehtu-accounts` MCP server without
signing in; run `codex mcp login tehtu-accounts` (or `/mcp login tehtu-accounts`
inside Codex) to complete browser OAuth with Tehtu, and select skills via
`/skills` or `$tehtu-accounts:<skill>`.

Update to the latest version:

```sh
codex plugin marketplace upgrade tehtu
```

Use one Tehtu connection: do not keep both the plugin connector and a manual
`codex mcp add tehtu` connection at the same time.

### Google Antigravity (AGY)

```sh
agy plugin install https://github.com/tehtu/plugins/tree/main/plugins/tehtu-accounts
```

After installing, open **Settings → Customizations → Installed MCP Servers**
and click **Authenticate** next to `tehtu` to complete browser OAuth with
Tehtu. Use one Tehtu connection: do not keep a duplicate manual entry for
`https://tehtu.app/mcp` in `~/.gemini/config/mcp_config.json` alongside the
plugin.

## Independent checks with Estonia AI Kit

Start with Tehtu MCP. If tax records or annual filing evidence are missing,
follow [the verification guide](https://docs.tehtu.com/CLAUDE_GUIDE#estonia-ai-kit).
[Estonia AI Kit](https://github.com/tehtu/estonia-ai-kit) is a separate installation.
Verify the company, period and access before using it. Installing the plugin
does not authorize a tax filing.

## Documentation and Links

- **Tehtu website and app:** [tehtu.com](https://tehtu.com) · [Sign up / Sign in](https://tehtu.app/login?register=1)
- **Plugin setup guide:** [plugins/tehtu-accounts/SETUP.md](plugins/tehtu-accounts/SETUP.md) · [Plugin README](plugins/tehtu-accounts/README.md)
- **AI agent guide:** [docs.tehtu.com/CLAUDE_GUIDE](https://docs.tehtu.com/CLAUDE_GUIDE) ([Estonian](https://docs.tehtu.com/et/CLAUDE_GUIDE))
- **MCP tools reference:** [docs.tehtu.com/MCP_TOOLS](https://docs.tehtu.com/MCP_TOOLS) ([Estonian](https://docs.tehtu.com/et/MCP_TOOLS))
- **Getting started with an AI agent:** [docs.tehtu.com/GETTING_STARTED](https://docs.tehtu.com/GETTING_STARTED) ([Estonian](https://docs.tehtu.com/et/GETTING_STARTED))
- **Accounting recipes:** [docs.tehtu.com/RECIPES](https://docs.tehtu.com/RECIPES) ([Estonian](https://docs.tehtu.com/et/RECIPES))
- **Tehtu CLI and Accounts API:** [Install Tehtu CLI](https://docs.tehtu.com/CLI_INSTALL) ([Estonian](https://docs.tehtu.com/et/CLI_INSTALL)) · [Accounts API](https://docs.tehtu.com/ACCOUNTS_API) ([Estonian](https://docs.tehtu.com/et/ACCOUNTS_API))
- **Support and legal:** [FAQ](https://docs.tehtu.com/FAQ) (`support@tehtu.app`) · [Privacy Policy](https://tehtu.com/privacy) · [Terms of Service](https://tehtu.com/terms)

## License

Proprietary software of OÜ HMB tech. See [LICENSE](LICENSE).
