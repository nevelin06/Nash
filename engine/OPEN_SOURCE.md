# Open-source integration
Ollama (https://github.com/ollama/ollama, MIT): optional local HTTP adapter in local_ai.py. Install Ollama separately and download a compatible model with appropriate license. Call research(market, model) explicitly. No automatic model download or paid API. Three bounded concurrent research roles; outputs unverified and never authorize orders.
TradingAgents (Apache-2.0), CrewAI (MIT), LangGraph (MIT): candidate orchestration and debate frameworks; not installed. Choose one orchestration framework after benchmarking rather than running redundant frameworks.
Freqtrade (GPL-3.0): candidate standalone backtesting/dry-run service; review license before redistribution.
FinRL (MIT): offline experiments only, requires historical data.
Hummingbot (Apache-2.0): candidate separate execution simulator; no live credentials or FOMO integration.
All candidates require compatibility and security review. Free software does not supply free compute. Local AI adapter is not yet wired to the server or mobile UI.
