# Statistical Charts

This project generates charts based on statistical data from various sources.

## Chart colours

To override the default colours, add JSON mappings to the deployment's `.env` file
and recreate the app container with `docker compose up -d`.

```dotenv
CLUSTER_COLOURS='{"BC01 - Sooke":"#4466AA"}'
NBHD_COLOURS='{"Harewood":"#227755"}'
```

Use the area names as they appear in the chart. A six-digit hex colour sets both
the line and point/fill colours for that area. Names are matched separately for
clusters and neighbourhoods. Omitted areas keep their existing colours.
