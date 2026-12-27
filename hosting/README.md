# Hosting the dashboard

The [live dashboard](https://codingpatient-zippto-night-owl.static.hf.space/index.html) runs the Streamlit application in the browser using Stlite on a [Hugging Face Static Space](https://huggingface.co/spaces/codingpatient/zippto-night-owl). The Space runs independently of GitHub. A push to GitHub does not update the Space.

## Reproduce the hosted version

Follow the [project setup](../README.md#run-locally). From the repository root, build and preview the single-page version.

```sh
python -m hosting.package_space
python -m http.server 8765 --bind 127.0.0.1 --directory tmp/Night-Owl-Static
```

Open [the preview](http://127.0.0.1:8765/index.html). The first visit downloads Python and the chart libraries. Either PDF can be opened during startup.

The builder creates `Night_Owl_Dashboard.zip` and embeds the selected files in `tmp/Night-Owl-Static/index.html`. To build only the Streamlit archive, use `python -m hosting.package_dashboard`. Review the [file list](package_dashboard.py) before publishing. The page exposes its embedded code, aggregates, report tables and PDFs to visitors.

## Publish and verify

1. In the Static Space, select **Files → Add file → Upload files**. Upload only the generated `index.html` at the root of `main` and review the change before committing.
2. Visit the direct dashboard link in a private browser window. Confirm the 173,726-delivery overview, select **Night only** and check for 29,343 deliveries at −₹21.52 per order.
3. Select **Reset filters**. The dropdown should show **Compare day & night** and the total should return to 173,726. Check the two PDF downloads under **Data Quality & Answers**.

Keep the original data files, customer-level outputs, local database and credentials out of the Space.
