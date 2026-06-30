# Sanitization Notes

This artifact excludes local credentials and large generated workspaces.

The controlled security-scan task intentionally contains examples of hardcoded secrets. Before packaging, realistic-looking fake tokens were replaced with placeholders:

- `STRIPE_SECRET_PLACEHOLDER`
- `AWS_ACCESS_KEY_ID_PLACEHOLDER`
- `AWS_SECRET_ACCESS_KEY_PLACEHOLDER`
- `GITHUB_TOKEN_PLACEHOLDER`
- `SLACK_BOT_TOKEN_PLACEHOLDER`

The replacements are only to prevent GitHub secret-scanning false positives. They do not change the expected vulnerability labels or recorded runtime usage. They can slightly change static token estimates for the affected skill files.

Local absolute paths in derived RQ1 CSV/JSON/Markdown outputs were replaced with `<LOCAL_RA3_ROOT>`.

