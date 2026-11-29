# Grafana Dashboard Exporter

A Bash script to export the EVCC dashboards using the Grafana V2 API. Exported dashboards are saved as JSON files suitable for sharing and importing into other Grafana instances.

## Features

- Exports dashboards using Grafana's V2 API (`/apis/dashboard.grafana.app/v2/`)
- Configurable via environment variables, `.env` file, or command-line arguments
- Exports multiple dashboards in a single run
- Outputs properly formatted JSON files
- Prepares V2 external exports with data source selectors on import

## Requirements

- **bash** (version 4.0+)
- **curl**
- **jq**

## Installation

1. Clone or copy the script to your desired location
2. Make the script executable:
   ```bash
   chmod +x export-dashboards.sh
   ```
3. Copy the example configuration file:
   ```bash
   cp ../.env.example ../.env
   ```
4. Edit `internal/.env` with your development Grafana server details

## Configuration

### Using `.env` file (recommended)

Use the shared `internal/.env` file (one directory above this script). Development connection variables use `DEV_GRAFANA_*`; local test variables use `TEST_GRAFANA_*`:

```bash
# Grafana server URL
DEV_GRAFANA_URL="http://localhost:3000"

# Grafana authentication
DEV_GRAFANA_USER="admin"
DEV_GRAFANA_PASSWORD="your-password"

# Grafana namespace (for V2 API)
DEV_GRAFANA_NAMESPACE="default"

# Output defaults to the repository dashboards/en/ directory.
# Optional override (relative paths use the current working directory):
# OUTPUT_DIR="/path/to/dashboards/en"
```

### Using environment variables

```bash
export DEV_GRAFANA_URL="http://grafana.example.com:3000"
export DEV_GRAFANA_USER="admin"
export DEV_GRAFANA_PASSWORD="secret"
./export-dashboards.sh
```

### Using command-line arguments

```bash
./export-dashboards.sh \
  --url http://grafana.example.com:3000 \
  --user admin \
  --password secret \
  --namespace default \
  --output ./my-dashboards
```

## Usage

```
Usage: export-dashboards.sh [OPTIONS]

Export Grafana 13 dashboards using the V2 API.

Options:
    -u, --url URL          Grafana server URL (default: http://localhost:3000)
    -U, --user USER        Grafana username (default: admin)
    -p, --password PASS    Grafana password
    -n, --namespace NS     Grafana namespace (default: default)
    -o, --output DIR       Output directory (default: repository dashboards/en/ directory)
    -e, --env FILE         Path to .env file (default: internal/.env in the repository)
    -h, --help             Show help message
```

### Examples

Export dashboards using defaults from `.env`:
```bash
./export-dashboards.sh
```

Export to a specific directory:
```bash
./export-dashboards.sh --output /path/to/dashboards/en
```

Use a different configuration file:
```bash
./export-dashboards.sh --env /path/to/production.env
```

## Exported Dashboards

The script exports the following dashboards by default:

| UID       | Filename            | Description        |
|-----------|---------------------|--------------------|
| evcc-today-mobile   | today-mobile.json   | Mobile view        |
| evcc-details   | today-details.json  | Detailed view      |
| evcc-today   | today.json          | Today overview     |
| evcc-month   | month.json          | Monthly overview   |
| evcc-year   | year.json           | Yearly overview    |
| evcc-all-time-vm | all-time.json | All-time overview |

Define the `DASHBOARDS` associative array in your `.env` file:

```bash
declare -A DASHBOARDS=(
    ["your-uid"]="your-filename.json"
    ["another-uid"]="another-filename.json"
)
```

By default, exports are written to `dashboards/en/` at the repository root, regardless of the current working directory. `OUTPUT_DIR` or `--output` can override this destination.

## Output Format

Exported dashboards use the Grafana V2 resource format. The exporter removes instance metadata and replaces concrete data source references with `grafana.app/export-label` labels, matching Grafana's V2 external export mechanism. On import, Grafana offers a data source selector for each distinct source. Two sources of the same plugin type remain separate inputs.

Data source variable references and built-in Grafana/expression sources are preserved. Query variable options and current selections are cleared so they can be refreshed on the destination. The companion `external-export.jq` file must be kept next to the script. Import requires a Grafana version supporting this V2 format and the relevant data source plugins.

Library panels are rejected because their definitions are stored separately; inline them before exporting. The exporter leaves any existing output file intact if fetching or transforming its replacement fails.

## Troubleshooting

### Authentication errors

- Verify your username and password are correct
- Check that the user has permission to view dashboards
- For Grafana Cloud, you may need to use an API key instead

### Dashboard not found

- Verify the dashboard UID is correct
- Check that the namespace is correct (usually `default`)
- Ensure the dashboard exists and is accessible to the user

### Connection errors

- Verify the Grafana URL is correct and accessible
- Check firewall rules if connecting to a remote server
- Ensure Grafana is running and healthy
