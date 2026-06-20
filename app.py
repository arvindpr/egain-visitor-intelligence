name: Keep app awake
on:
  schedule:
    - cron: "0 */6 * * *"   # every 6 hours
  workflow_dispatch: {}       # also run manually from the Actions tab
jobs:
  wake:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: pip install playwright && python -m playwright install --with-deps chromium
      - run: python wake.py
        env:
          # 🔧 EDIT THIS to your deployed app URL after you deploy on Streamlit:
          APP_URL: https://YOUR-APP.streamlit.app
