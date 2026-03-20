# news-signal-lib

**Reusable News Sentiment and Trading Signal Library**

A standalone Python package that extracts reusable signal infrastructure from algorithmic trading systems — sentiment analysis, momentum indicators, regime detection, and confluence scoring — into a composable library anyone can drop into their project.

> ⚠️ **Disclaimer:** This library is for educational and research purposes only. Nothing here constitutes financial advice. Use at your own risk. Past signal performance does not guarantee future results.

---

## Signals Included

| Signal | What it does |
|---|---|
| **Sentiment** | Scores news headlines with VADER NLP → STRONG_BUY / BUY / HOLD / SELL / STRONG_SELL |
| **Momentum** | RSI(14) + MACD(12/26/9) — requires both to agree for directional signal |
| **Regime** | VIX-based market regime: BULL (<15) / NEUTRAL (15-25) / BEAR (>25) |
| **Confluence** | Meta-signal: requires ≥2 signals to agree, all-agree → STRONG signal |
| **PCR** | Put/call ratio from options data (yfinance, graceful fallback) |

---

## Quick Start

```python
from news_signal import SignalPipeline, MockNewsSource

# Score AAPL with sentiment + momentum + regime
pipeline = SignalPipeline(signals=["sentiment", "momentum", "regime", "confluence"])
result = pipeline.run("AAPL")

print(result.direction)           # e.g. Direction.BUY
print(result.confidence)          # e.g. 0.72
print(result.regime)              # e.g. Regime.NEUTRAL
print(result.position_multiplier) # 0.5 in BEAR, 1.0 otherwise
```

### With MockNewsSource (no network needed)

```python
from news_signal import SignalPipeline
from news_signal.data.news_source import MockNewsSource
import pandas as pd

news = MockNewsSource(bias=0.5, seed=42)  # biased positive
pipeline = SignalPipeline(signals=["sentiment", "confluence"], news_source=news)

# Provide your own prices (or let it fetch via yfinance)
prices = pd.DataFrame({"Close": [100 + i for i in range(60)]})
result = pipeline.run("TSLA", prices=prices, vix=18.0)
print(result.to_json())
```

### CLI

```bash
pip install news-signal-lib

# Score a symbol
news-signal score --symbol AAPL --signals sentiment,momentum,confluence --vix 18.0

# JSON output
news-signal score --symbol TSLA --format json

# Markdown report
news-signal score --symbol MSFT --format markdown
```

---

## Signal Details

### Sentiment Signal
Scores news headlines using [VADER](https://github.com/cjhutto/vaderSentiment) (Valence Aware Dictionary and sEntiment Reasoner):

- **STRONG_BUY**: compound score ≥ 0.5  
- **BUY**: compound 0.2–0.5  
- **HOLD**: compound −0.2 to 0.2  
- **SELL**: compound −0.5 to −0.2  
- **STRONG_SELL**: compound ≤ −0.5  
- **Confidence**: `|compound|` value

Supports recency-weighted aggregation — older headlines matter less.

### Momentum Signal
Price momentum using RSI(14) and MACD(12/26/9):

- RSI < 35 → bullish; RSI > 65 → bearish
- MACD line > signal line → bullish confirmation
- **Requires RSI + MACD agreement** for BUY/SELL
- RSI alone (no MACD confirmation) → HOLD

### Regime Signal
Market regime classification using VIX:

- VIX < 15 → **BULL** (position multiplier: 1.0)
- VIX 15–25 → **NEUTRAL** (position multiplier: 1.0)
- VIX > 25 → **BEAR** (position multiplier: 0.5 — halve positions)

### Confluence Signal
Meta-aggregator across other signals:

- Requires ≥ 2 signals to agree for BUY/SELL
- All signals agree → STRONG_BUY / STRONG_SELL
- Disagreement → HOLD
- Confidence = fraction of signals agreeing

### PCR Signal
Put/call ratio from live options data (yfinance):

- PCR > 1.2 → SELL (excess bearish positioning)
- PCR < 0.7 → BUY (excess bullish positioning)
- Falls back to HOLD with low confidence if data unavailable

---

## Extending with Custom Signals

Implement the `Signal` base class:

```python
from news_signal.signals.base import Signal
from news_signal.output.result import SignalResult, Direction

class MySignal(Signal):
    name = "my_signal"

    def score(self, data) -> SignalResult:
        # data can be anything you pass to pipeline.run()
        value = compute_my_value(data)
        direction = Direction.BUY if value > 0 else Direction.SELL
        return SignalResult(
            signal_name=self.name,
            direction=direction,
            confidence=abs(value),
            value=value,
            metadata={"raw": value},
        )

# Use in pipeline
from news_signal import SignalPipeline
pipeline = SignalPipeline(signals=[MySignal(), "confluence"])
result = pipeline.run("AAPL")
```

---

## Output Formats

```python
from news_signal.output import to_dict, to_json, to_markdown

result = pipeline.run("AAPL")

result.to_dict()        # dict
result.to_json()        # JSON string
to_markdown(result)     # Markdown report
```

---

## Installation

```bash
pip install news-signal-lib
```

Or from source:

```bash
git clone https://github.com/danieleschmidt/news-signal-lib
cd news-signal-lib
pip install -e .
```

---

## Running Tests

```bash
pip install -e ".[dev]"
pytest
```

---

## Attribution

Inspired by the 10-layer algorithmic trading signal stack in [neural-trader](https://github.com/danieleschmidt/neural-trader). This library extracts the non-proprietary, reusable signal infrastructure into a standalone package.

---

## License

MIT
