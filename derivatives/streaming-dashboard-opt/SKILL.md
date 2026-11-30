---
name: streaming-dashboard-opt
description: >-
  Optimizations for real-time quantitative streaming dashboards: WebSocket ConflatedQueue
  backpressure mitigation, Streamlit fragment rendering (st.fragment), and WebGL 3D surface decimation.
---

# Real-Time Streaming & Dashboard Optimization

This skill provides optimization patterns for high-frequency market streaming interfaces and interactive 3D WebGL volatility visualizers.

---

## 1. WebSocket ConflatedQueue (TCP Backpressure Elimination)

When streaming tick quotes or Monte Carlo paths over WebSockets, slow clients or network latency cause queue bloat and TCP backpressure.

### Protocol
Use a **Conflated Queue** that retains only the most recent market snapshot per instrument ID:

```python
import asyncio
from typing import Dict, Any

class ConflatedQueue:
    """Async queue that conflates updates for identical keys, discarding stale states."""
    def __init__(self):
        self._items: Dict[str, Any] = {}
        self._event = asyncio.Event()

    def put(self, key: str, payload: Any):
        self._items[key] = payload
        self._event.set()

    async def get_all(self) -> Dict[str, Any]:
        await self._event.wait()
        items = self._items.copy()
        self._items.clear()
        self._event.clear()
        return items
```

---

## 2. Streamlit Fragment Rendering (`st.fragment`)

Standard Streamlit reruns the entire Python script upon any user interaction or incoming WebSocket tick, causing DOM flickering and 3D WebGL context re-initialization.

### Protocol
Isolate updating widgets with `@st.fragment`:
```python
import streamlit as st

@st.fragment(run_every="500ms")
def live_volatility_ticker():
    # Only this fragment re-executes; the 3D surface remains stable and responsive
    quote = get_latest_quote()
    st.metric("Live SPX ATM Vol", f"{quote.atm_vol:.2%}", f"{quote.change_bps:+.1f} bps")
```

---

## 3. WebGL Surface Mesh Decimation

Plotly 3D surfaces with dense grids (e.g. $100 \times 100 = 10{,}000$ polygons) cause browser frame drops during rotation.
- In production dashboards, decimate the display grid to $\le 30 \times 30$ using bilinear interpolation for rendering, while keeping the full-resolution tensor in memory for calculations.
