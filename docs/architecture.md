# Zetaperps Architecture

## Agent Pipeline

```
┌─────────────────────────────────────────────────┐
│                  Orchestrator                    │
│  runs all agents concurrently every 60 seconds  │
└───────────┬──────────────┬───────────────────────┘
            │              │                │
     ┌──────▼──────┐ ┌─────▼──────┐ ┌──────▼──────┐
     │  Funding    │ │  Momentum  │ │ Liquidation │
     │   Agent     │ │   Agent    │ │    Agent    │
     └──────┬──────┘ └─────┬──────┘ └──────┬──────┘
            │              │                │
     ┌──────▼──────────────▼────────────────▼──────┐
     │            Signal Aggregator                 │
     │     sorted by strength, deduped              │
     └──────┬──────────────────────────────────────┘
            │
     ┌──────▼──────┐       ┌──────────────┐
     │  FastAPI    │       │   Telegram   │
     │   /signals  │       │   Notifier   │
     └─────────────┘       └──────────────┘
```

## Data Sources

| Agent        | Source              | Metric              |
|--------------|---------------------|---------------------|
| Funding      | Hyperliquid, dYdX   | Hourly funding rate |
| Momentum     | DexScreener         | Volume, buy ratio   |
| Liquidation  | Hyperliquid         | Open interest $     |

## Signal Schema

```json
{
  "agent":     "funding",
  "symbol":    "SOL",
  "direction": "long",
  "strength":  0.74,
  "reason":    "Funding spread 0.04%/hr — long Hyperliquid / short dYdX",
  "data":      { "hl_rate": -0.01, "dy_rate": 0.03, "spread": 0.04 },
  "ts":        1718000000.0
}
```

## API Endpoints

| Method | Path                     | Description                    |
|--------|--------------------------|--------------------------------|
| GET    | `/health`                | Service health + uptime        |
| GET    | `/signals`               | All signals (filterable)       |
| GET    | `/signals/funding`       | Funding arb signals only       |
| GET    | `/signals/momentum`      | Momentum signals only          |
| GET    | `/signals/liquidation`   | Liquidation cluster signals    |
| GET    | `/agents/status`         | Agent registry                 |
| GET    | `/agents/markets`        | Raw market snapshots           |
