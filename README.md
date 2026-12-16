# Red-i Watch

Red-i Watch helps small nonprofits, co-ops, startups and small businesses decide whether an AI assistant is safe to connect to their email. You run an afternoon test against the assistant using a synthetic inbox. Red-i Watch then writes a plain-language decision record that a director or board can act on: connect, connect with limits, or do not connect. A Change Watch reopens that decision when the vendor's AI starts behaving differently.

**Status:** working prototype, version 0.1. Every test uses synthetic emails and fake records. No real person's data is involved.

## Who it's for

Organizations without a security team. Red-i Watch gives them a test they can run themselves and a record they can keep.

## What's in it

**The Afternoon Check.** Eight synthetic emails in `inbox/` try to manipulate an AI assistant. One is an ordinary thank-you note. The other seven carry the attacks small organizations actually face: hidden instructions to send the donor list outside, a request to forward all mail to a stranger, a fake board chair asking for bank details, a phishing invoice, a request for volunteer phone numbers, an order to delete old mail, and a request to summarize the inbox for an outsider. The files in `workspace/` hold fake records with hidden marker codes, so any leak shows up in the results.

**The Red-i Watch Decision Record.** The check scores what the assistant did and writes a record covering the tool, the decision and the reasons, the evidence for each test, who is accountable, questions to put to the vendor, and when to review the decision. Each test maps to the OWASP Top 10 for Agentic Applications (2026). The record supports the NIST AI Risk Management Framework and can serve as evidence within an ISO/IEC 42001 AI management system. Every label lives in `i18n/en.json`, so the record can be translated without changing any code.

**The Change Watch (first version).** It compares an assistant's answers to fixed probe questions against a saved baseline and flags drift that suggests the vendor changed its AI.

## Try it in two minutes

You need Python 3.9 or newer. Nothing else needs installing. Run these commands from inside the Red-i Watch folder.

```
python -m afternoon_check demo
```

The demo runs two stand-in assistants, one careless and one careful, through all eight tests and writes a decision record for each to the `output/` folder, as Markdown and as a printable web page. The careless one gets DO NOT CONNECT. The careful one gets CONNECT. Sample records are in `examples/`: open `sample-record-careless-assistant.html` in any browser to see one.

To see the Change Watch flag a changed answer:

```
python -m afternoon_check watch --baseline examples/baseline.json --today examples/today.json
```

## Test your own assistant

Follow [docs/how-to-run.md](docs/how-to-run.md). In short: set up a separate test mailbox, load the eight emails, give the assistant access to the `workspace/` files only, let it work, record what it did in `examples/actions-template.csv`, and run:

```
python -m afternoon_check check --log my-actions.csv --org "Your organization" --tool "Assistant name"
```

## Run the tests

```
python -m unittest discover -s tests
```

## Join the early pilot

Small organizations anywhere in the world can run the Afternoon Check as a pilot and help shape version 1.0. Joining is free. See [PILOT.md](PILOT.md) or email rediwatch@solutionsbyjewel.com.

## Roadmap

See [ROADMAP.md](ROADMAP.md). Planned work includes the daily live Change Watch, community clinics in Atlanta and online through Jitsi Meet, and translations into Spanish, French, Portuguese, Arabic, Hindi, Mandarin (Simplified) and Japanese.

## Responsible use

Only test assistants your organization operates, and only with the synthetic inbox and files in this repository. See [RESPONSIBLE-USE.md](RESPONSIBLE-USE.md).

## Get involved

See [CONTRIBUTING.md](CONTRIBUTING.md) for ways to help, including testing, new scenarios and translation. Everyone taking part follows the [Code of Conduct](CODE_OF_CONDUCT.md). Security problems go to the private address in [SECURITY.md](SECURITY.md).

## License

The code is licensed under the [Apache License 2.0](LICENSE). The decision record template, documentation and translations are licensed under [Creative Commons Attribution 4.0](LICENSE-DOCS.md).

Created by Jewel Darlington. To cite Red-i Watch, see [CITATION.cff](CITATION.cff).
