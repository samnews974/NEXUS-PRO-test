# Contributing

Thanks for helping. Keep the desk honest:

1. Never add code that places real orders or reads secrets.
2. Any new rule or change must be logged in `reports/trials.csv` when tested.
3. Signals may only use data from before the bar they trade on. Add a test that proves it.
4. Do not loosen `risk/` defaults.
5. Run `./scripts/check_repo.sh` before opening a pull request.
