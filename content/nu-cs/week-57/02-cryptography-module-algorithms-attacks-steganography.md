---
id: w57-02-cryptography-module-algorithms-attacks-steganography
title: "Module 5: ciphers, hashes, public keys, attacks and steganography, with corrections"
week: 57
order: 2
minutes: 45
objectives:
  - reproduce the module's classical cipher examples and spot the one with a wrong answer
  - explain why a one-time pad is perfectly secure and why reusing it (or a book as key) breaks it
  - correct the module's claims about hashes (SHA-1 as secure, MACs, password hashing) and public-key cryptography (based on hashes, Diffie-Hellman as encryption)
  - name the attack models (ciphertext-only, known-plaintext, chosen-plaintext, chosen-ciphertext) and connect the NTLM cracking demo to salting
  - compare steganography techniques and detection tools, and see their limits
sources:
  - {id: nu-ctinassl, scope: "Week 11/Module 5 Cryptography and Steganography.pdf, Lesson 1 (cryptology terms, history and export controls); Lesson 2 (bit stream and block ciphers, substitution, Vigenère square example SECURITY, transposition, Caesar block, rail fence and columnar examples, Vernam one-time pad, book or running-key cipher, hash functions, SHS and FIPS 180-4, CyberChef, dCode); Lesson 3 (symmetric and asymmetric encryption, key size, PKI, digital signatures, certificates, hybrid systems and Diffie-Hellman, six attack types, prevention, Windows SAM and John the Ripper demo); Lesson 4 (steganography history, text, image, audio, video and network techniques, tools, appended archive demo, JPHide, stegdetect); seatwork"}
verified: false
---
# Module 5: ciphers, hashes, public keys, attacks and steganography, with corrections

Module 5 is the reading behind the seatwork of week 56 (lesson 04). This lesson keeps what is sound, recomputes the worked examples, and corrects the parts that are wrong or out of date.

## Classical ciphers: the module's examples recomputed

**Cryptology** is cryptography (making ciphers) plus cryptanalysis (breaking them). Security rests on the key, not on a secret algorithm.

- **Substitution**: a shift of three turns MOM into PRP. The module's "Vigenère square" example encrypts SECURITY as TGFYWOAG by moving down one row per letter: shift 1, 2, 3, and so on. That checks out. It is strictly Trithemius's progressive cipher, not Vigenère with a keyword (week 56, lesson 04 used a keyword, LOVED).
- **Columnar transposition**: INCLUDEHELP IS AWESOME (spaces removed) in four columns, read in column order 4, 1, 3, 2, gives LHIEEIUESSCEPWMNDLAO. Correct.
- **Rail fence**: the module gives ICUEEPSWSMNLDHLIAEOW for two rails. Recomputing gives **ICUEEPSWSMNLDHLIAEOE**: the last letter is E (from AWESOM**E**), not W. A one-letter slip, but it shows why you check worked examples by running them. Exercise e1 does.

**Vernam / one-time pad.** Add a random key letter to each plaintext letter, mod 26. INCLUDEHELP with key ATQXRZWOBYV gives IGSILCAVFJK. A one-time pad is the only cipher proven perfectly secure (Shannon), on three conditions: the key is truly random, as long as the message, and **never reused**. Reuse it once and subtracting the two ciphertexts cancels the key, leaving the difference of two plaintexts, which is easy to unpick. Exercise e2 shows this.

**Book or running-key cipher.** The module says this is "incorrectly" called a running-key cipher and that the book page acts as a one-time pad. Both are off. "Running-key cipher" is the standard name for using book text as a Vigenère key. And book text is not random: its letter frequencies make it breakable, so it is not a one-time pad.

## Hashes: three corrections

A hash maps any input to a fixed-length digest; good hashes are one-way and collision-resistant.

1. **SHA-1 is not secure.** The module says FIPS 180-4 specifies SHA-1 "as a secure algorithm". SHA-1 collisions were demonstrated publicly in 2017, and NIST has set its retirement. Use SHA-256 or SHA-3. (SHA-256/384/512 were standardised in the early 2000s; the module still calls them "proposed".)
2. **A MAC does not restrict who can read the digest.** A message authentication code (such as HMAC) lets holders of a shared key check that a message is authentic and unchanged (week 55, lesson 01). It provides no confidentiality.
3. **Plain hashes are not enough for passwords.** The module describes storing a hash of the password and comparing. That is the right idea, but it needs a per-user salt and a deliberately slow algorithm (bcrypt, scrypt, Argon2; week 54, lesson 06). The module's own cracking demo shows why.

## Public-key cryptography: two corrections

Symmetric encryption is fast but needs the key delivered securely ("out of band"). Asymmetric encryption uses a key pair: a public key anyone may have and a private key only the owner holds.

1. **Not "based on a hash value".** Public-key algorithms rest on mathematical problems that are easy one way and hard to reverse without a secret (trapdoor one-way functions): factoring large numbers (RSA) or discrete logarithms, including on elliptic curves (ECDH, ECDSA, Ed25519). Hashes have no trapdoor.
2. **Diffie-Hellman is key agreement, not encryption.** Two parties combine public values to arrive at the same secret, which neither ever sends. TLS 1.3 uses ephemeral (EC)DH for every connection, then encrypts with AES or ChaCha20 (the hybrid design).

"Either key can encrypt, the other decrypts" holds for textbook RSA only. Digital signatures are better described as **signing a hash of the message with the private key**, verified with the public key; modern schemes (RSA-PSS, ECDSA, Ed25519) are designed as signatures, not as "encryption with the private key". **Certificates** bind a public key to an identity, signed by a certificate authority; that is the PKI behind every HTTPS padlock. The module still shows Internet Explorer's certificate screen; IE has been retired.

## Attack models

What the attacker has decides what they can do:

| Model | Attacker has | Example |
|---|---|---|
| Ciphertext-only | ciphertexts | frequency analysis of a Caesar cipher |
| Known-plaintext | some plaintext-ciphertext pairs | linear cryptanalysis; a known file header |
| Chosen-plaintext | can encrypt inputs of their choice | differential cryptanalysis |
| Chosen-ciphertext | can get chosen ciphertexts decrypted | Bleichenbacher's 1998 attack on RSA PKCS#1 v1.5 padding |
| Brute force | time | 8-bit key: 256 tries; 128-bit: infeasible |

(The module's ciphertext-only line says the attacker "can determine the ciphertext"; it means the plaintext or the key.)

**The NTLM demo.** The module extracts the Windows SAM and SYSTEM registry hives with FTK Imager, dumps hashes with `samdump2`, and cracks them with John the Ripper. Two details teach more than the steps:

- The LM hash shown, `aad3b435b51404eeaad3b435b51404ee`, is the LM hash of an **empty** password: LM storage is disabled, which is good.
- NT hashes are **unsalted** MD4. The same password gives the same hash on every Windows machine, so precomputed tables and fast GPU cracking work (week 55, lesson 03).

Reading the hives needs administrator rights or physical access to the disk, which is why full-disk encryption (BitLocker) matters. Only do this on machines you own, in the lab.

## Steganography

Steganography hides that a message exists; cryptography hides what it says. The two combine well: encrypt, then hide. The module's history (wax tablets, invisible ink, microdots, null ciphers) and its five carriers (text, image, audio, video, network protocol fields) are a fair survey.

Two points to sharpen:

- **The appended-archive demo** (`copy /b picture.jpg + secret.zip out.jpg`) is not really hidden: the extra bytes after the JPEG's end marker are found by `binwalk` or a hex view in seconds (week 56, lesson 04). The module's steps also create `Secret.rar` but then append `foldername.zip`; use one name. Opening the result in WinRAR works because archive tools search for their own signature inside the file.
- **Detectors are tool-specific.** `stegdetect` runs statistical tests for particular embedding tools (jsteg, outguess, jphide, invisible secrets); it dates from the early 2000s and misses newer tools. The module's description of it (a Python tool that marks pixels) mixes it up with another program. StegExpose tests lossless images (PNG, BMP) for LSB embedding. A clean result means "none of these tests fired", not "nothing is hidden".

The module mentions export controls from 1992. U.S. encryption exports moved from munitions rules to commerce rules in 1996 and were largely relaxed in 2000; strong encryption is now in every browser and phone.

## Summary

- Module examples: progressive cipher and columnar check out; the rail fence answer ends in E, not W.
- One-time pads are perfect only with random, full-length, never-reused keys; book text is not a pad.
- SHA-1 is broken; MACs give authenticity, not secrecy; password hashes need salt and slowness.
- Public-key cryptography rests on trapdoor problems, not hashes; Diffie-Hellman agrees keys, it does not encrypt.
- Unsalted NT hashes explain why the cracking demo works; steganalysis tools only detect what they test for.
