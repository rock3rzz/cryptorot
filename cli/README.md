<a href="https://cryptorot.tech"><img src="https://raw.githubusercontent.com/rock3rzz/cryptorot/main/docs/img/hero.webp" alt="A padlock rusts, springs open in 2030 and collapses by 2035. RSA retires after 2030." width="100%"></a>

# CryptoRot

Find the encryption in your Python, Java, JavaScript and TypeScript code that is broken today or about to be retired, with the year each one has to go and what to use instead.

RSA is a lock that keeps logins, payments and websites private. Quantum computers will be able to open it, so NIST, the US standards body, retires it after 2030. This tool shows you where your code still uses it.

## Use it

```
pip install cryptorot
cryptorot .
```

<img src="https://raw.githubusercontent.com/rock3rzz/cryptorot/main/docs/img/terminal.webp" alt="cryptorot scanning a folder in the terminal. A closed lock rusts and springs open, then the weak spots are listed by the year each one has to go." width="100%">

The lock shows your result. It rusts further when more needs fixing and stays shut when nothing weak is found.

| You want to | Run |
|---|---|
| Scan a public GitHub project | `cryptorot https://github.com/paramiko/paramiko` |
| Stop a build when something is broken today | `cryptorot . --fail-on now` |
| Get a cryptography inventory (CycloneDX CBOM) | `cryptorot . --format cbom -o cbom.json` |
| Send results to GitHub code scanning | `cryptorot . --format sarif -o cryptorot.sarif` |
| Get everything as JSON | `cryptorot . --format json` |
| See which files would be sent and send nothing | `cryptorot . --list` |
| Print the result without the animation | `cryptorot . --no-animation` |
| Print plain text with no colour | `cryptorot . --no-color` |

`--fail-on` takes `now`, `policy` and `quantum`, separated by commas. In build logs and files the output is always still. The exit code is 0 when the build can pass, 1 when `--fail-on` matched and 2 when the scan could not run.

## What happens to your code

This package is a small client. It sends your source files to `api.cryptorot.tech` over HTTPS, the scan runs there and the files are deleted when it ends. We keep no copy and use none of it for training. Inside a git repository it sends the files git tracks plus new files your `.gitignore` does not cover. A file that was committed before it was ignored is still tracked, so it is sent too. Run `cryptorot . --list` to see every file first without sending anything. [Privacy](https://cryptorot.tech/privacy)

## How well it works

We ran CryptoRot and other scanners on 40 open source Python projects it had never seen and read every CryptoRot finding in shipped code. Of 109 confirmed weak spots that any tool found in 40 Python projects, CryptoRot 0.7.1 found 104, the best free post-quantum scanner 88, Semgrep 21 and Snyk Code 19. The labels were drafted with AI help and nobody independent has checked them yet. Every label is public with its reason at [cryptorot.tech/compare](https://cryptorot.tech/compare).

The scanner follows fixed rules and uses no AI, so the same code gets the same answer every time.

## Limits

1 scan takes up to 1,500 files and 20 MB of code. Scanning your own folders is free with an hourly limit. GitHub links are free too, 2 a day without an account. With a free key from [cryptorot.tech/account](https://cryptorot.tech/account), set as `CRYPTOROT_KEY`, folders and links share 5 scans a day.

To check every pull request, use the [GitHub Action](https://github.com/marketplace/actions/cryptorot-post-quantum-check).

This client is MIT licensed. The scanning engine runs as a hosted service.
