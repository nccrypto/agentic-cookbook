# Agent Payment Flow Simulator

Simulate an agent buyer/provider commerce flow with quote, acceptance, delivery,
receipt, and dispute-path visibility.

## Why it is interesting

Agent-native commerce needs clear state transitions before any wallet, payment,
or protocol integration is safe. This recipe models the lifecycle locally and
emits an auditable event log.

## Run it

```bash
python3 scripts/run_recipe.py agent-payment-simulator
```

## Safety boundary

No wallet, payment, signing, broadcast, network, or credentials are used. The
price and receipt are synthetic fixtures.
