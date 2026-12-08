# Tehtu Plugins

Official Claude plugin marketplace for **Tehtu Accounts** ([tehtu.com](https://tehtu.com)),
operated by OÜ HMB tech.

> [!IMPORTANT]
> Review previews, VAT rates, and accounting details before confirming any
> write or email send. Tehtu Accounts never initiates bank transfers through
> the connector. See the [Tehtu Privacy Policy](https://tehtu.com/privacy) and
> [Terms of Service](https://tehtu.com/terms).

## Plugins

| Plugin | Description | Version |
| --- | --- | --- |
| [**tehtu-accounts**](plugins/tehtu-accounts) | Estonian bookkeeping in Tehtu Accounts: company setup, live and snapshot financial reports, draft invoices, offers, bank matching, expenses, KMD VAT return checks, and connector feedback. | See `plugin.json` |

## Installation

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

## Documentation

- [Tehtu Accounts with Claude](https://docs.tehtu.com/CLAUDE_GUIDE) ([Estonian](https://docs.tehtu.com/et/CLAUDE_GUIDE))
- [MCP tools reference](https://docs.tehtu.com/MCP_TOOLS) ([Estonian](https://docs.tehtu.com/et/MCP_TOOLS))
- [Support](https://docs.tehtu.com/FAQ) (`support@tehtu.app`)

## License

Proprietary software of OÜ HMB tech. See [LICENSE](LICENSE).
