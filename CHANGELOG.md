# Version history

What changed in CryptoRot, newest first. The scanner uses no AI: every change is a rule that was written and tested.

## 0.9.5, 25 December 2026

Many programs never make their own keys. They ask a cloud service or a wallet library for one and the weak algorithm shows only as a name in that request. CryptoRot now reads those names in Python. Java scans also read settings that let somebody pick an old algorithm from a list.

### Python

- Keys and signatures requested from AWS KMS, Azure Key Vault and Google Cloud KMS, such as KeySpec="RSA_2048".
- Ethereum and Solana wallet keys made or used through eth_account and solders.
- OpenPGP keys made with pgpy, XML signed with signxml and Google Tink key templates.
- JSON Web Keys from josepy, joserfc and Authlib.

### Java

- Enums and constant lists that offer a weak algorithm, such as SHA1("SHA-1") in a list of password hashes. Lists of file checksums and lists of blocked algorithms stay silent.
- Algorithm names tried 1 after another in a loop and key factories kept in a constant.
- Token keys made with jose4j, RSA key settings and login methods built on MD5.

### JavaScript and TypeScript

- Certificate keys made with acme-client and selfsigned, signing keys from oslo and key requests to AWS KMS.

### Reports

- A line that already has a finding is no longer listed a second time under We could not tell.

## 0.9.4, 25 December 2026

Large projects often pick their encryption with a ready made constant from a library or with a short name in a setting. CryptoRot now reads both. It also stays quiet in more places where it used to raise an alarm for code that protects nothing.

### Java

- Constants from Mozilla JSS, Hutool, Eclipse Milo, libp2p and java-otp, such as KeyWrapAlgorithm.DES3_CBC_PAD.
- Login token names such as RS256 used as a default, in a list of allowed names or in an enum.
- SSH key types in a list of allowed names.
- Keys built for DES and Triple DES and token keys loaded with Nimbus.
- Settings such as getString("encryptionAlgorithm", "DES3") and signature names handed to a signer.
- Helper classes from another library, such as RSAUtils, and elliptic curve signatures used by blockchains (BLS).
- Encryption that reads its algorithm from the key or certificate it is given, and signing classes named after RSA or elliptic curves.
- Passwords hashed with MD5 through a helper from another library.
- Keys made from Google Tink templates such as ECDSA_P256, and SSH keys made with ssh-keygen.
- Fewer false alarms on tables of standard object numbers and on code that only asks whether an algorithm is available.

### JavaScript and TypeScript

- DES, Triple DES and Blowfish where the name is put together from 2 parts.
- PGP keys made with kbpgp, RSA keys put together by hand and OAuth 1 requests signed with HMAC-SHA1.
- OPC UA security policies, passkey algorithm numbers and token algorithms held in a constant or a schema.
- Every openssl command in a file, 1 per function.
- Elliptic curve key exchange in a file that offers ML-KEM only as an extra.
- Fewer false alarms on tests written inside a source file, on public token addresses and on AES key wrapping.

## 0.9.3, 24 December 2026

2 mistakes that no version of CryptoRot looked for before are now found in Python, Java, JavaScript and TypeScript. Both are problems today, so they come up as due now with the line and the fix. JavaScript and TypeScript scans also follow keys that a class keeps for later.

### All 4 languages

- SSL 2, SSL 3, TLS 1.0 and TLS 1.1 where the code turns them on. Code that blocks or only lists them is left alone.
- Fixed IVs, where encryption starts from a value written in the code. Equal messages then come out equal and patterns show through.
- All zero IVs next to a key made for 1 use and code that only opens old data are listed as reviewed.

### JavaScript and TypeScript

- Signing with a key stored on a class, such as this.privateKey.sign, using the type of the key to tell RSA from elliptic curves.
- Keys loaded from a PEM file with node-forge.

## 0.9.2, 23 December 2026

Many Java projects never write the weak choice where the signing happens. It sits in a setting, a default value or a small helper function somewhere else in the code. Those places are read now and each one comes with its line, the year it has to go and what to use instead.

### Java

- Signature and key names given as plain text, such as a certificate setting that falls back to SHA1WithRSA.
- Names put together from 2 halves, such as "SHA1With" joined to the key type.
- Login token checks that accept every RSA or elliptic curve algorithm through the Nimbus library, common in Spring apps.

### Fewer repeats

- The new checks report an algorithm once per method, on the first line that names it.

## 0.9.1, 23 December 2026

Python 3.15 added new ways to write imports and lists, and files using them were skipped before with only a small note. They are read now. When a file still cannot be read, the result says so at the top and names it, so a skipped file is never mistaken for a clean one.

### Python

- Lazy imports and unpacking inside lists from Python 3.15 and template strings from Python 3.14.

### Files that could not be read

- Shown at the top of the result on the website, with the file names.
- Named in the pull request check on GitHub, in the exported reports and in the answer Claude gives.

### JavaScript and TypeScript

- A call that can use RSA or elliptic curves is reported for both. Only 1 of them was shown before.
- Weak hashes picked in an if, settings built by a helper function, key agreement names, TLS cipher lists and more curve libraries.

## 0.9.0, 22 December 2026

Scan a JavaScript or TypeScript project from a GitHub link, a folder or pasted code. Every weak spot comes with its line, the year it has to go and what to use instead, the same as in Python and Java. This is the first public version. It misses more than the Python and Java rules do, and we will publish its benchmark score after a new blind test.

### JavaScript and TypeScript

- Node crypto, WebCrypto, jsonwebtoken, jose, CryptoJS, node-forge, elliptic, noble, tweetnacl, libsodium, ethers, web-push and SSH libraries.
- Algorithms set in another file, behind a helper function, in a list or in a settings object are followed to the place that uses them.
- Files ending in .js, .jsx, .mjs, .cjs, .ts, .tsx, .mts, .cts, .vue and .svelte. Packed files, type descriptions and node_modules are skipped.

### Java

- Algorithms picked through a constant, a default value or a setter and the names used in signed and encrypted XML.

### Everywhere you use it

- The paste box works out by itself if you gave it Python, Java, JavaScript or TypeScript.
- Claude has a new scan_javascript_code tool through the MCP server.

### Safer scans

- Each scan runs in its own process with a time and a memory limit, and leftover files are removed when the server starts.

## 0.8.5, 22 December 2026

0.8.5 comes from a check of the newest Python and Java test projects and a bug hunt with damaged files. It was compared with 0.8.4 on all 577 labelled projects and lost 0 confirmed findings. False alarms on those projects fell from 448 to 363. These projects were used to check the fixes, so the blind results on the site stay the earlier ones.

| Check | 0.8.4 | 0.8.5 |
|---|---|---|
| False alarms, newest Python round | 61 | 21 |
| False alarms, newest Java round | 32 | 22 |
| False alarms, all 9 rounds | 448 | 363 |
| Confirmed findings lost |  | 0 |
| Damaged and hostile file tests passed | 12 of 18 | 18 of 18 |

### Scanner

- Java code that uses Hutool, TweetNaCl, BouncyCastle key classes and its low level curve calls or that runs keytool.
- Java algorithm names chosen with a condition or kept on an enum constant.
- Python password and secret hashes on long lines, which earlier versions could mark as harmless.
- RSA keys made through python-gnupg and RC4 through Samba.

### Fewer false alarms

- Hashes that only make an ID, a cache key or a checksum stay quiet when a nearby comment or module name happens to contain a word such as token or salt.
- Certificate fingerprints, placeholder values, header names and keys that vendors publish on purpose.

### Reliability

- Damaged files, very large generated files and broken links are skipped and listed, and the rest of the project is still scanned.
- Functions with thousands of lines scan in about 2 seconds.
- Line numbers and code excerpts are right in files with unusual line characters.

## 0.8.4, 17 December 2026

On 8 December 2026 India's Controller of Certifying Authorities told licensed CAs to stop issuing digital signature certificates with RSA-2048 or P-256 keys from 1 January 2027 and to use RSA-4096 or P-384. 0.8.4 dates that code to 2027 and cites the order. P-256 CA findings now also cite Microsoft Edge, which stops trusting P-256 CA keys by 15 March 2027.

| Check | Result |
|---|---|
| Self-test mutants missed | 0 of 97 |
| Self-test false positives | 0 of 13 controls |
| Java planted cases | 33 of 33 |

### Scanner

- An RSA key from 2048 to 3071 bits or an ECDSA P-256 key in a Python or Java file that names an Indian CA, the CCA or Aadhaar eSign and builds a CSR or signs is due in 2027 and cites the CCA order. Other files keep their NIST dates.
- P-256 CA findings cite the Microsoft Edge announcement next to Mozilla and Chrome.

## 0.8.3, 14 December 2026

On 10 December 2026 Mozilla confirmed that Firefox, like Chrome, stops trusting public certificate chains with a P-256 root or intermediate CA on 15 March 2027 and that Apple and Microsoft are making matching changes. 0.8.3 dates the code that builds those CA keys to 2027 instead of 2031.

| Check | Result |
|---|---|
| Self-test mutants missed | 0 of 97 |
| Self-test false positives | 0 of 13 controls |
| Java planted cases | 33 of 33 |

### Scanner

- An ECDSA P-256 key in a Python or Java file that builds CA certificates (BasicConstraints with CA set or keyCertSign) is due in 2027 and cites the Mozilla and Chrome announcements. Leaf keys keep the 2031 date.
- The fix for an undersized curve now recommends P-384 in place of P-256.

## 0.8.2, 14 December 2026

0.8.2 comes from reading every line in the bench that names a weak or quantum vulnerable algorithm and checking whether CryptoRot flagged it. That found 35 kinds of Python miss and 6 kinds of Java miss, all fixed and rechecked on rounds 2 to 7, j1 and j2 with 0 confirmed findings lost. A fresh blind round of 60 Python projects scored 79.3% of alarms confirmed and the 11 lines it missed are now caught. The blind numbers quoted on the site stay the earlier ones until the next full round.

| Check | Result |
|---|---|
| New Python rule groups | 35 |
| New Java rule groups | 6 |
| Confirmed findings lost on 9 rounds | 0 |
| Blind Python round 7, alarms confirmed | 79.3% of 301 |
| 314,000 line generated Java file | 18 s, was over 110 s |

### Scanner

- SSH keys from paramiko, asyncssh and pyOpenSSL key generation, M2Crypto, pyDes, jwcrypto keys, libsecp256k1 through ctypes and more python-ecdsa, coincurve and fastecdsa calls.
- Calls such as ecdsa.SigningKey.generate after a plain import ecdsa, which every earlier version missed.
- JWT algorithm lists in settings, dicts and .get defaults, Django password hashers and hashes passed by reference.
- Java algorithm names handed to a project's own classes, enum tables, super calls, setters and helper methods.

### Fewer false alarms

- Tokens decoded with signature checks turned off, password hashers set only for tests or development, usedforsecurity=False and isinstance checks.

### Speed

- 2 loops in the Java reader grew with the square of the file size. Large generated files such as protobuf classes now scan in seconds.

## 0.8.1, 12 December 2026

0.8.1 recognises tables that map algorithm names to enums, adds a Blowfish rule and catches hand written digest classes. On the 40 projects of the Java blind round, 54 of CryptoRot's alarms are now false where 91 were and 85.5% of its alarms are confirmed. It also finds 2 faults 0.8.0 missed there. These projects were used to check the fixes, so the 85.5% is not a blind result.

| Java blind projects, 40 | 0.8.0 (blind) | 0.8.1 (after fixes) |
|---|---|---|
| False alarms | 91 | 54 |
| Share of alarms confirmed | 77.5% | 85.5% |
| Confirmed findings lost |  | 0 |

### Scanner

- Algorithm names put into a map and names returned from a switch on plain name labels, are listed as name only and kept out of the debt count.
- Sets and lists of signature algorithms stay flagged, because an allow list is where code agrees to accept RSA or elliptic curve signatures. The 9 such lines in dhis2 were labelled false in the blind round and still count as false here.
- Blowfish is its own finding, dated now for its 64 bit block (Sweet32), across Cipher, SecretKeySpec, KeyGenerator and Bouncy Castle BlowfishEngine.
- Classes that extend MessageDigest, MessageDigestSpi or Bouncy Castle GeneralDigest and are named for MD4, MD5, SHA-1 or HMAC-MD5 are flagged, which catches the hand written HMACT64 class in jcifs-ng.

### Benchmark

- Round j1, 198 projects: false alarms went from 112 to 109 with no confirmed finding lost. 7 OFBiz lines moved from ECB mode to the new Blowfish finding on the same lines.
- Round j2, 40 projects: false alarms went from 91 to 54. The 5 new findings were read and all 5 are confirmed.

## 0.8.0, 12 December 2026

Paste Java, scan a Java repository, run the GitHub Action or ask Claude through the MCP server, the same way as Python. The Java rules were written on 198 projects and then locked. 40 new projects were picked by category after that and every alarm was read and labelled. 77.5% of the alarms were confirmed. An earlier version of this note compared the result with Semgrep only. That comparison is withdrawn until the scanners built for quantum risk have run on the same projects.

### Scanner

- Java source is read as a syntax tree: MessageDigest, Cipher, Signature, KeyPairGenerator, KeyFactory, KeyAgreement, Mac, SecretKeyFactory and KeyGenerator, Bouncy Castle, Commons Codec, Guava hashing, Spring DigestUtils and the JWT libraries jjwt, Nimbus, auth0 and Spring Security.
- Algorithm names are followed through constants, static fields, enums and string concatenation across files.
- Hashes that build ids, cache keys and file checksums, the WebSocket handshake and algorithm names that are only compared are listed as harmless and kept out of the debt count.
- A comment by the call saying the hash does no security work counts the same way as usedforsecurity=False in Python.
- Java files in test folders are scanned and reported apart from shipped code.

### Benchmark

- Round j1, 198 Java and Android projects, 995 alarms read and labelled. The rules were written on it, so its numbers are not quoted.
- Round j2, 40 projects picked after the rules were locked at commit f9dcd3d: identity servers, security libraries, Android apps, web servers, databases, payment SDKs and business apps.
- CryptoRot missed at least 2 faults there: a hand written HMAC-MD5 class in jcifs-ng and a Blowfish key generator in OFBiz.
- Most of CryptoRot's 91 false alarms in the blind test are tables that map algorithm names to enums. The next version recognises them.

### Website and API

- The paste box tells Java from Python on its own and folder scans pick up .java files.
- GitHub repository scans and the GitHub Action send Java files with the Python ones.
- The MCP server has a scan_java_code tool next to scan_python_code.

## 0.7.2, 4 December 2026

QuantumSafe Scan, cryptoscan-pqc, cbom-scan, PQBlocks and qscan ran on the 40 projects of round 6, scored the way Bandit and Semgrep are. Counted by fault, meaning one weak algorithm doing one job in one function, CryptoRot 0.7.1 found 104 of the 109 confirmed faults and the best of the others found 88. Between them they caught 5 faults CryptoRot missed: an MD5 password check through passlib, ECDSA through libwally and through a hardware key store, an RSA key loaded from a JWK and PBKDF2 with a SHA-1 default. 0.7.2 catches all 5.

|  | 0.7.1 | 0.7.2 |
|---|---|---|
| Round 6 confirmed faults another scanner caught that CryptoRot missed | 5 | 0 |
| Round 6 confirmed faults found, of 109 | 104 | 109 |
| False alarms added on the 40 round 6 projects |  | 0 |
| Self-test | 97 planted mistakes, 0 missed | 97 planted mistakes, 0 missed |

### Scanner

- passlib password hashers built on MD5 or SHA-1, such as apr_md5_crypt, md5_crypt and the ldap and hex variants.
- libwally ECDSA and Schnorr signing and verification, as Bitcoin wallets use them.
- PKCS#11 mechanisms that run RSA, elliptic curves or DSA inside a hardware key store.
- RSA and EC keys loaded from a JWK with PyJWT.
- hashlib.pbkdf2_hmac with MD5 or SHA-1, written out or passed in. When the hash comes in as a parameter, its default counts too, because every caller that leaves it out gets it.

### Benchmark

- Round 6 against every free crypto scanner we could install, out of 109 confirmed faults: CryptoRot 104, QuantumSafe Scan 88, cryptoscan-pqc 49, cbom-scan 48, qscan 41, PQBlocks 34, Semgrep 21, Bandit 20.
- On the 28 broken or retiring faults, where every tool has rules, QuantumSafe Scan matched CryptoRot at 26, PQBlocks found 20 and Bandit and Semgrep 19.
- Snyk Code ran on the same 40 projects with every rule on. It found 19 of the 109 confirmed faults and 10 of the 81 quantum keys, with 55% of its crypto alarms confirmed and every fault it found CryptoRot found too.
- On the 81 quantum keys: CryptoRot 78, QuantumSafe Scan 62, Snyk Code 10 and the rest 40 or fewer.
- QuantumSafe Scan raised about 20 flags for every confirmed fault and CryptoRot about 4. We read all 2,346 lines the others flagged that CryptoRot did not.
- PQBlocks stops the whole scan when one file fails to parse, so 4 of the 40 projects got no report from it.

### Website

- The Compare page has the blind test against Snyk Code and every free scanner and a list of every tool we could find, paid ones included.
- Since 11 December 2026 every count on the site is by fault, so a weakness spread over 9 lines counts once. The grouping script is bench/faults.py.

## 0.7.1, 4 December 2026

Round 5 listed 4 lines that Bandit caught and CryptoRot missed, all in pypykatz, where MD4 builds Windows password hashes through the unicrypto library. Rechecking every Bandit hit for this release turned up a 5th of the same kind that the list had left out. 0.7.1 catches all 5 and the 20 project reports from round 1 now run on the current engine.

|  | 0.7.0 | 0.7.1 |
|---|---|---|
| Round 5 lines Bandit or Semgrep caught that CryptoRot missed | 5 (4 listed) | 0 |
| Round 5 confirmed lines | 120 | 125 |
| Round 5 precision | 83% | 84% |
| Round 1 project reports | Engine 0.4 | Engine 0.7.1 |

### Scanner

- md4() called from a hashlib lookalike, such as unicrypto.hashlib, is a finding now. Python's own hashlib only offers MD4 through hashlib.new, which was already covered.

### Website

- The 20 project reports from round 1, from python-rsa to botocore, were rescanned with 0.7.1.
- Every release now has its own mark, grown from its version number with the hash that draws your account mark. The newest one greets you once when a version ships.

## 0.7.0, 4 December 2026

Round 4 scored 61% precision. Most false alarms were an MD5 or SHA-1 that only names a file, a cache entry or a record. 0.7 tells those apart and on 40 projects picked after the rules were locked it scored 82% and missed nothing Bandit or Semgrep found.

|  | 0.6.1 | 0.7 |
|---|---|---|
| Round 4 precision, 100 projects | 61% | 87% |
| Round 3 precision, 20 projects | 88% | 95% |
| Confirmed lines lost across rounds 2 to 4 | – | 0 |
| Round 6 precision, 40 projects the rules never saw | Not run | 82% |
| Confirmed lines Bandit or Semgrep caught that CryptoRot missed, round 6 | Not run | 0 |
| Self-test | 94 planted mistakes, 0 missed | 97 planted mistakes, 0 missed, 13 clean controls passed |

### Scanner

- An MD5 or SHA-1 that only builds an ID, a cache key, a file name or a checksum is listed in the inventory and left out of the debt count. The proof trail says why.
- Anything secret going into the hash, such as a password, token, salt or signing key, keeps the finding and so does a hash kept as raw bytes, the form confirmed cryptography uses.
- The WebSocket handshake hash, which RFC 6455 defines and which protects nothing, is no longer reported.
- DES in ECB mode on one line is one finding now, the DES one.

### Benchmark

- Round 5: 40 projects including Superset, Streamlit, Gradio, MLflow, Prowler, Checkov and PGPy. 120 confirmed lines, precision 83%. pypykatz computes Windows hashes with MD4 from the unicrypto library, which CryptoRot has no rule for yet: 4 lines Bandit found and we missed, listed on the Compare page.
- Round 6, the blind test: 40 projects picked after 0.7 was locked, including pretix, Indico, Seahub, Keylime, Sigstore and LocalStack. 122 confirmed lines. Bandit found 24, Semgrep 25. Precision 82%, against 56% and 57% for the other two on the same lines.
- Across rounds 3 to 6 CryptoRot found 556 RSA, elliptic curve and DSA keys. Bandit found 5 and Semgrep 7.

### Website

- New Benchmark and Compare pages, built around the blind test.

## 0.6.1, 4 December 2026

Benchmark round 4 on 100 more projects found two gaps: files written in Python 3.14 syntax were skipped and constants that hold a name were read as hardcoded keys. 0.6.1 fixes both.

|  | 0.6.0 | 0.6.1 |
|---|---|---|
| Files using the Python 3.14 except syntax, round 4 | 614 skipped and listed as blind spots | All read |
| Hardcoded-key findings that were only a name, round 4 | 56 | 0, with no confirmed key lost |
| Round 3 precision | 85% | 88% |
| Self-test | 93 planted mistakes, 0 missed | 94 planted mistakes, 0 missed |

### Scanner

- Python 3.14 lets an except clause list exceptions without brackets. Those files used to fail to parse. Home Assistant alone had 445 of them.
- A constant whose value is a dotted, colon or dashed name, such as a cache key or a settings path, is no longer reported as a hardcoded key.
- Celery style t/unit and t/integration folders count as tests. Example folders also include docs_src, samples, demo and tutorial.

### Benchmark

- Round 4: 100 projects in 8 groups, from web frameworks and login libraries to Sentry, Airflow, Home Assistant and calibre. 22.5 million lines and 679 findings in shipped code labelled: 407 confirmed, 257 false alarms, 15 borderline. Precision 61%.
- Bandit found 163 of the 407 confirmed lines and Semgrep 171. On the 166 RSA, elliptic curve and DSA lines they found 1 and 2.
- Most false alarms are an MD5 or SHA-1 that only builds an ID or a cache key. Bandit flagged 218 of those same lines and Semgrep 241. Telling those apart is the next piece of work.
- Round 3 rescanned on 0.6.1: 498 findings, 423 confirmed, 58 false alarms, 17 borderline.

### Website

- The Benchmark page lists every round in 1 table and the Projects page lists all 160 projects with their counts.

## 0.6.0, 4 December 2026

Benchmark round 3 on 20 apps and protocol libraries showed the scanner only saw keys being created. Confirmed apps mostly load a key and use it, so 0.6 reads keys in use.

|  | 0.5 | 0.6 |
|---|---|---|
| Confirmed weak-crypto lines found in round 3 | 151 of 423 | 423 of 423 |
| RSA, elliptic curve and DSA keys found | 21 of 223 | 223 of 223 |
| Broken-today lines found (MD5, RC4, DES and more) | 101 of 159 | 159 of 159 |
| google-auth | 0 findings | 6 findings |
| Self-test | 82 planted mistakes, 0 missed | 93 planted mistakes, 0 missed |

### Scanner

- Keys that are loaded or used now count: RSA paddings and number classes, PyCryptodome import_key, python-rsa sign and verify, PyNaCl, coincurve and Electrum keys.
- DSA is its own finding type. FIPS 186-5 stopped approving it for new signatures in 2023.
- HMAC with MD5 or SHA-1 passed as digestmod is reported and so is PyCrypto's old SHA name for SHA-1.
- Example folders that ship inside a package, such as impacket/examples, count as shipped code.
- Files that start with a byte order mark are read. 3 files in Microsoft's msal were skipped before.
- One finding per line and algorithm, so nested calls on one line are not counted twice.

### Benchmark

- Round 3: 20 projects, 3.2 million lines, 514 findings in shipped code labelled: 423 confirmed, 74 false alarms, 17 borderline. Precision 85%.
- Bandit found 159 of the 423 confirmed lines and Semgrep 164. On RSA, elliptic curve and DSA keys they found 2 each.

### Website and service

- Version history page, no-AI statement, NSA post-quantum advisory guide and homepage numbers across every round.
- Security fixes: confirmed client address behind Cloudflare for rate limits, a cap on how far an upload may expand, spreadsheet formula injection blocked in CSV and Excel exports, an hourly cap on sign-in emails and a Turnstile check on sign-in codes.

## 0.5.0, 3 December 2026

Round 2 found 6 confirmed lines that Bandit and Semgrep caught and CryptoRot had no rule for. 0.5 adds those rules and turns the reports into files people can hand to an auditor.

### Scanner

- Rules for MD4, RC4, DES and Triple DES.
- Every finding says how to check it, what a false flag looks like and how to mark one with a # cryptorot: ignore comment.

### Exports

- Designed JSON report, CycloneDX 1.6 CBOM, SARIF 2.1.0 and CSV, checked against their official schemas.
- Federal inventory export with the OMB M-23-02 fields, as a spreadsheet and a print-ready report.

### Website and service

- Scan a public GitHub repository from its link.
- CI endpoint and a GitHub Actions workflow that checks pull requests.
- MCP server so Claude can run a scan in a conversation.
- Accounts with Google or an email code, 5 repository scans a day.

## 0.4.0, 9 November 2026

A rebuilt engine that reads the code as a tree, follows each name to its value and shows its working.

### Scanner

- Import aliases, constant folding, keyword arguments and one-hop parameter tracking.
- A proof trail for every finding and a list of places it cannot resolve.
- Every finding dated against a cited standard: today, 2030, 2031 or 2035.
- The engine runs on our server, so the web page ships no rules.

### Benchmark

- Round 1: 20 open-source projects pinned by commit, 52 shipped findings labelled, precision 61%.
- Round 2: 20 more projects run through CryptoRot, Bandit, Semgrep and CodeQL.
- Self-test of 82 planted weaknesses: 0.3 found 27, 0.4 finds 77 and reports the other 5 as unresolved.

## 0.3, September 2026

First version: a command-line scanner with pattern rules for weak hashes, ECB mode, hardcoded keys and RSA or elliptic curve key generation.
