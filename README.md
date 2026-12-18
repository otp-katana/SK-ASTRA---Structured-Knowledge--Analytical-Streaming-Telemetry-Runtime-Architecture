# SK-ASTRA (`v2.0.0`) — Structured-Knowledge Analytical Streaming Telemetry Runtime Architecture

![Python](https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-NeonDB-4169E1?logo=postgresql&logoColor=white)
![Power BI](https://img.shields.io/badge/Power%20BI-DirectQuery%20%2F%20Mixed-F2C811?logo=powerbi&logoColor=black)

**SK-ASTRA** is an end-to-end data engineering project that ingests real-time Wikipedia and sister-project edit events (edits, new pages, bot activity, byte deltas, and edit comments) from Wikimedia EventStreams, stores them in a dimensional schema on cloud PostgreSQL (**NeonDB**), and visualizes live metrics through a four-page **Power BI** dashboard.

---

## System Architecture

```mermaid
flowchart LR
    A[Wikimedia EventStreams<br/>SSE Live Feed] --> B[Python Ingestion Script<br/>Hybrid Flush: 100 rows / 1 s]
    B -->|execute_values<br/>SSL / Parameterized| C[(NeonDB PostgreSQL<br/>Star Schema + Views)]
    C -->|Mixed Storage Mode<br/>DirectQuery + Import/Dual| D[Power BI Desktop / Service<br/>4-Module Dark Theme Report]
    D --> E[Full-Screen Web or<br/>PowerPoint Live Embed]
```

### Key Architectural Details
* **Hybrid Batch Ingestion (Hybrid Flush):** Rather than executing one database round trip per event, the Python consumer buffers incoming SSE records in memory and flushes them in bulk via `psycopg2.extras.execute_values` whenever **100 records** accumulate or **1 second** elapses.
* **Mixed Storage Mode:** The high-velocity `fact_edits` table runs in **DirectQuery** mode for live querying, while dimension tables remain cached for responsive cross-filtering across visuals.
* **Multi-Module Presentation Layout:** Four 16:9 report pages styled with custom dark-theme PNG backgrounds, connected through a persistent left-hand navigation sidebar.

---

## Tech Stack

| Layer | Technology | Role |
| :--- | :--- | :--- |
| **Data Source** | Wikimedia EventStreams (SSE) | Consumes live edit events across Wikimedia projects |
| **Ingestion** | Python (`requests`, `psycopg2-binary`, `python-dotenv`) | Stream consumption, field sanitization, and hybrid batch loading |
| **Database** | PostgreSQL (NeonDB) | Dimensional storage (`dim_cografya`, `fact_edits`) and SQL views (`vw_astra_*`) |
| **Visualization** | Power BI Desktop & Service | Interactive KPI cards, charts, 3D geographic map, and cross-filtering |
| **Presentation** | Power BI Service / PowerPoint Live Embed | Live viewing without editor toolbars or selection handles |

---

## Data Model & Schema

The core database schema is defined in `schema.sql`:

* **`dim_cografya` (Dimension Table):** Maps the 20 most active Wikipedia language editions (`enwiki`, `trwiki`, `dewiki`, `frwiki`, etc.) to a representative country, region, and latitude/longitude coordinates (`wiki_code` as primary key).
* **`fact_edits` (Fact Table):** Stores incoming Wikimedia events (`edit_id`, `wiki_code`, `sayfa_basligi`, `kullanici_adi`, `bot_mu`, `ad_alani`, `kucuk_duzenleme_mi`, `islem_turu`, `geri_alma_mi`, `bayt_farki`, `yorum`, `zaman_damgasi`).
* **Indexes:** B-tree indexes on `wiki_code` (`idx_fact_wiki`) and `zaman_damgasi` (`idx_fact_time`) support filtering and time-window aggregations.
* **Reporting Layer:** Power BI visuals query `dim_islem_turu` alongside PostgreSQL views prefixed with `vw_astra_*`.

---

## Dashboard Modules

1. **Overview (`GENEL BAKIŞ`):** Real-time stream summary KPIs and baseline activity view.
2. **Bot Analysis (`BOT ANALİZİ`):** Comparative breakdown and volume tracking of bot versus human edits.
3. **Data Architecture (`VERİ MİMARİSİ`):** Displays *Unique Page Count*, *Net Byte Change*, *Top 15 Active Pages*, *Action Type Distribution* (edit vs. new page), and *Wiki Project Distribution*.
4. **Global 3D (`KÜRESEL 3D`):** Geographic activity map plotted from `dim_cografya` coordinates.

---

## Security & Data Hygiene

* **Environment Variable Isolation:** The live `DB_URL` connection string is kept strictly inside a local `.env` file. `.gitignore` excludes `.env`, `.env.*` (while keeping `.env.example`), `*.pbix`, and local Power BI cache/settings files (`**/.pbi/localSettings.json`, `**/.pbi/cache.abf`).
* **Enforced SSL/TLS:** Database connections require `sslmode=require` for encrypted transport to NeonDB.
* **Parameterized Inserts & Field Limits:** Bulk inserts use `execute_values` to prevent SQL injection, and key identifier columns are bounded at the schema level (`wiki_code`: 20, `islem_turu`: 30, `kullanici_adi`: 150 characters), while `sayfa_basligi` and `yorum` use `TEXT`.
* **Controlled Access:** The Power BI Service report is not exposed via *Publish to web (public)*; database credentials are stored encrypted in the workspace settings.

---

## Project Structure

```text
.
├── .env.example        # Environment variable template (no credentials)
├── .gitignore          # Secret, Python, and local Power BI exclusions
├── requirements.txt    # Python dependencies
├── schema.sql          # NeonDB dimension/fact table DDL and indexes
├── README.md           # Project documentation
└── ...                 # Python ingestion script, Power BI (.pbip) files, and PNG backgrounds
```

---

## Setup & Usage

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/otp-katana/](https://github.com/otp-katana/)<repo-name>.git
   cd <SK-ASTRA---Structured-Knowledge--Analytical-Streaming-Telemetry-Runtime-Architecture>

   > [!WARNING]
   > **Windows Long Path Warning (`.pbip`):** Because Power BI Project (`.pbip`) folders contain deeply nested definition files, a long repository name or deep directory path can trigger a path-length warning in Power BI Desktop (Windows 260-character path limit). Clone or move the repository into a short root path such as `C:\dev\sk-astra` before opening the `.pbip` file.
   ```

2. **Create a virtual environment and install dependencies:**
   ```bash
   python -m venv .venv
   # Windows (PowerShell):
   .venv\Scripts\Activate.ps1
   # macOS / Linux:
   source .venv/bin/activate

   pip install -r requirements.txt
   ```

3. **Configure environment variables:**
   Copy `.env.example` to `.env` and add your NeonDB connection string:
   ```env
   DB_URL="postgresql://user:password@host/neondb?sslmode=require"
   ```

4. **Initialize the database schema:**
   Run `schema.sql` via the NeonDB SQL Editor or `psql` to create `dim_cografya`, `fact_edits`, and the supporting indexes.

5. **Start the live ingestion script:**
   ```bash
   python <main>.py
   ```

6. **Connect Power BI:**
   Open the project in Power BI Desktop and authenticate to NeonDB. For web or PowerPoint presentation, save as `.pbix`, publish via **Home → Publish** to a Power BI Service workspace, and configure encrypted **Basic** credentials under *Semantic model → Settings → Data source credentials*.

---

## Pre-Demo Database Reset

To start a live demonstration with an empty fact table before running the ingestion script:

```sql
TRUNCATE TABLE fact_edits RESTART IDENTITY;
```

---

## Known Limitations & Presentation Notes

* **Power BI Service Refresh Interval:** Built-in automatic page refresh in standard Power BI Service workspaces has a 30-minute minimum interval. For faster updates during live demos, use *DirectQuery Page Refresh* in Power BI Desktop or manual/triggered refresh inside PowerPoint live embedding (*Export → PowerPoint → Embed live data*).
* **Account Requirement:** Publishing to `app.powerbi.com` and using live embed features require a work or school Microsoft account.
* **`.pbip` Path Length Warning on Windows:** Due to the nested folder structure of Power BI Project files and the long project/file name, Power BI Desktop may display a path-length warning when opening the project from a deeply nested directory. To avoid this (or prevent save/load issues), clone the repo to a short path (e.g., `C:\projects\sk-astra`) or open the folder after renaming your local copy to a shorter name.
---

## Author

* GitHub: [@otp-katana](https://github.com/otp-katana)