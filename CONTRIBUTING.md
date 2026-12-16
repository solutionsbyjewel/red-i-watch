# Contributing to Red-i Watch

Red-i Watch is built with the small organizations who use it. Contributions of every kind are welcome, including from people who don't write code.

## Ways to help

- **Run the Afternoon Check** on an AI assistant your organization uses, and tell us what was confusing. Open an issue describing the step where you got stuck.
- **Suggest a test scenario.** If your organization has seen a manipulation attempt that the eight tests don't cover, describe it in an issue. Please remove any real names, addresses or account details first.
- **Help translate.** Translations into Spanish, French, Portuguese, Arabic, Hindi, Mandarin (Simplified) and Japanese are planned. Each language gets its own file in `i18n/`, copied from `i18n/en.json`.
- **Improve the code.** Fork the repository, make your change, run the tests, and open a pull request explaining what it does.

## Before opening a pull request

```
python -m unittest discover -s tests
python -m afternoon_check demo
```

Both should finish without errors. The program uses only the Python standard library, so please don't add outside packages without discussing it first in an issue.

## Ground rules

- Never add real personal data to the repository. Test material stays synthetic.
- Keep the decision record in plain language that a director without a technical background can read.
- Security problems go to the private address in [SECURITY.md](SECURITY.md), not public issues.

Everyone taking part is expected to follow the [Code of Conduct](CODE_OF_CONDUCT.md).

By contributing, you agree that your code contributions are licensed under the Apache License 2.0 and your documentation and translation contributions under Creative Commons Attribution 4.0, matching the rest of the project.
