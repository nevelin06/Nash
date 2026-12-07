# Live trading release requirements
Live trading is the intended final product, but is currently disabled. No funds or credentials are accepted.

- [ ] Verify official execution API, supported jurisdiction and provider terms.
- [ ] Implement authenticated execution adapter with withdrawal permissions disabled where supported.
- [ ] Implement persistent order journal, idempotency, reconciliation and restart recovery.
- [ ] Verify executable quotes, fees, slippage, liquidity and asset security.
- [ ] Require owner-configured capital, exposure and loss limits; reject missing limits.
- [ ] Test emergency halt, outages, partial fills and duplicate orders.
- [ ] Validate strategies on out-of-sample historical data and realistic paper fills.
- [ ] Deploy authenticated backend and verify Android controls.
- [ ] Require explicit owner activation after independent security review.

Never commit credentials, wallet seed phrases or private keys to this public repository. Stop-loss triggers cannot guarantee execution price. Profit is not guaranteed.
