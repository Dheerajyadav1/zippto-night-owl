# Zippto Night Owl deployment

[Open the dashboard](https://codingpatient-zippto-night-owl.static.hf.space/index.html) or visit the [Hugging Face Space](https://huggingface.co/spaces/codingpatient/zippto-night-owl). The public Static Space runs the Streamlit app in the visitor's browser through Stlite. The private GitHub repository is independent of the Space. GitHub organization permissions are unnecessary for this deployment.

## Rebuild the public dashboard

1. Follow the Python 3.12 setup in [README.md](README.md) and run `python -m pytest`. From the project root, run `python package_space.py` to rebuild the dashboard ZIP and `tmp/Night-Owl-Static/index.html`.
2. Review the asset list in `package_dashboard.py`. All embedded code, aggregate extracts, reports and PDFs are public. Keep raw data, credentials and local database files out of the bundle.
3. Preview the result with `python -m http.server 8765 --bind 127.0.0.1 --directory tmp/Night-Owl-Static`. Open [the local preview](http://127.0.0.1:8765/index.html). The browser downloads Python and chart libraries on the first visit, which can take about a minute. Both PDF downloads are available during startup.
4. To publish an approved update, open the Space, choose **Files** → **Add file** → **Upload files**, and upload only the generated `index.html` to the root of `main`. Review the selected file and commit the update. Changes in GitHub do not automatically redeploy the Space.
5. Open the [public dashboard](https://codingpatient-zippto-night-owl.static.hf.space/index.html) in a private window. Check for 173,726 deliveries. Select **Night only** and confirm 29,343 deliveries and −₹21.52 contribution per order. Choose **Reset filters** and verify both **Compare day & night** and 173,726 deliveries return.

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

## Optional Streamlit Community Cloud deployment

This option requires a separate GitHub authorization. Leave it unused if the requested permissions exceed the approved scope.

1. Sign in at [Streamlit Community Cloud](https://share.streamlit.io/) with access to the reviewed GitHub repository.
2. Choose **Create app** and select the option for an existing app. Select the repository and branch **main**. The entrypoint is **app.py** at the repository root.
3. In **Advanced settings**, select Python **3.12**. Leave secrets empty. The runtime installs requirements.txt. The full project has a separate requirements-dev.txt for notebook, formatting and testing utilities.
4. Choose a subdomain if wanted and deploy. Review build logs. These steps follow [Streamlit's deployment guide](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy).
5. Verify six pages, the overview total of 173,726, the Night only result of 29,343, the INR -21.52 contribution rate, Bengaluru to SBEN01 drill-down, SBEN06 empty night, reset, experiment denominators and answer download. Confirm the approved visibility setting before sharing the resulting URL. Update README only when the link works.

Keep the live link available through 31 January as described in the [Round 2 rules](https://acciojob.com/aiopen/rules). Confirm the deadline in the candidate portal because the public overview and rules display different dates.

## What runs in the hosted app

No import-time pipeline or database connection. Streamlit reads aggregate Parquets and report CSV/JSON files. The ledger has band totals, with a minimum 55 orders in this release. Hourly chart files have only rounded margin per delivery for eligible slices with at least five orders. No raw identifiers or customer-level tables are required. Small-cell suppression is a precaution and cannot guarantee anonymity across all possible comparisons.

If a file is missing, restore the complete approved snapshot. Do not upload raw data to the hosted app. To roll back a bad release, redeploy the last reviewed snapshot and verify the same checks.
