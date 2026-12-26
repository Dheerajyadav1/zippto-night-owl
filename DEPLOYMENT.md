# GitHub and Streamlit Community Cloud

The project is local. Publishing, deployment and submission require the owner's explicit approval. There is no live URL yet.

## Release checks

1. Run the rebuild and tests described in README.md. Check git status, the three aggregate Parquets, the final audit and all report outputs.
2. The v1.1 README contains no affirmative redistribution grant. Keep Data/, processed/, all ZIPs and all local environment or secrets files out of Git. Confirm assessment rules for publishing derived results, charts and question text before sharing them.
3. **Preserve the original development history.** [AccioJob's rules](https://acciojob.com/aiopen/rules) describe commit review, the Data Analyst document option and the live link. Earlier commits contain finer identifier-free hourly aggregates. Keep that history private pending permission. For a document-based entry, share the reviewed analytical PDF and a separate hosted dashboard when authorized. If a repository is required, provide approved evaluator access to genuine history. Never present a deployment snapshot as the original development history.
4. For dashboard hosting, `python package_dashboard.py` builds a compact Night_Owl_Dashboard.zip with the three aggregate files, UI, supporting code, PDFs and report extracts. Extract the contents at the deployment repository root, including .streamlit. For a full project snapshot, use the following alternative. These example PowerShell commands prepare a local release only. Choose a new empty destination and review it before publishing.

```powershell
git status --short
New-Item -ItemType Directory -Force tmp | Out-Null
git archive --format=zip HEAD -o tmp/night-owl-release.zip
Expand-Archive -LiteralPath tmp/night-owl-release.zip -DestinationPath tmp/release-review
Get-ChildItem -Force tmp/release-review
```

5. For the hosting copy, initialize a deployment repository on main in the reviewed folder, inspect the staged list and label the commit as a deployment snapshot. After owner approval create an empty GitHub repository, add its URL as origin and push main. Use the account's normal Git credential manager. Never include credentials in the remote URL.

## Deploy after approval

1. Sign in at [Streamlit Community Cloud](https://share.streamlit.io/) with access to the reviewed GitHub repository.
2. Choose **Create app** and select the option for an existing app. Select the repository and branch **main**. The entrypoint is **app.py** at the repository root.
3. In **Advanced settings**, select Python **3.12**. Leave secrets empty. The runtime installs requirements.txt. The full project has a separate requirements-dev.txt for notebook, formatting and testing utilities.
4. Choose a subdomain if wanted and deploy. Review build logs. These steps follow [Streamlit's deployment guide](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy).
5. Verify six pages, the overview total of 173,726, the Night only result of 29,343, the INR -21.52 contribution rate, Bengaluru to SBEN01 drill-down, SBEN06 empty night, reset, experiment denominators and answer download. Confirm the approved visibility setting before sharing the resulting URL. Update README only when the link works.

Keep the live link available through 31 January as described in the [Round 2 rules](https://acciojob.com/aiopen/rules). Confirm the deadline in the candidate portal because the public overview and rules display different dates.

## What runs in the hosted app

No import-time pipeline or database connection. Streamlit reads aggregate Parquets and report CSV/JSON files. The ledger has band totals, with a minimum 55 orders in this release. Hourly chart files have only rounded margin per delivery for eligible slices with at least five orders. No raw identifiers or customer-level tables are required. Small-cell suppression is a precaution and cannot guarantee anonymity across all possible comparisons.

If a file is missing, restore the complete approved snapshot. Do not upload raw data to the hosted app. To roll back a bad release, redeploy the last reviewed snapshot and verify the same checks.
