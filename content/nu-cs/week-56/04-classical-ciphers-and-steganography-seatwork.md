---
id: w56-04-classical-ciphers-and-steganography-seatwork
title: "The cryptography and steganography seatwork: three classical ciphers, one hidden file"
week: 56
order: 4
minutes: 40
objectives:
  - identify a Caesar shift, a rail fence and a pigpen-plus-Vigenère cipher from their clues and ciphertext, and decode each
  - explain why each classical cipher falls to brute force or frequency analysis, and what replaces it today
  - describe how to detect and extract a file hidden in a JPEG (metadata, appended data, embedded archives, steganography tools)
  - spot the copy-paste errors in the seatwork rubric
sources:
  - {id: nu-ctinassl, scope: "Week 9/Seatwork Activity - Cryptography and Steganography.pdf (task 1 cipher decoding with CyberChef or dCode, three ciphers with joke clues; task 2 steganography detection and extraction on a supplied JPEG; activity rubric, four criteria, 16 points, bands); Week 7/filler activity on cryptography (symmetric and asymmetric encryption)"}
verified: false
---
# The cryptography and steganography seatwork: three classical ciphers, one hidden file

The seatwork has two tasks: decode three ciphers, each with a joke as a clue, and find and extract a file hidden in a JPEG. Pages 2 and 3 are images; the ciphertexts below were read from them. This lesson works through all three ciphers and the method for the image. The point is less the answers than the reasoning: every classical cipher here is broken by a method you can run in a few lines of Python.

## Cipher 1: a Caesar shift

Clue: a bicycle "tired of all the ROTation". Ciphertext: `rfgq ayl lmr zc rfgq qgknjc`.

"ROT" names the rotation family (ROT13 is the famous member). A shift cipher has only 25 possible keys, so try them all. One stands out at once: the repeated word `rfgq` must be a short common word, and shifting each letter **forward by 2** gives `this`. The whole message becomes **"this can not be this simple"**. The sender shifted back by 2, which is the same as ROT24.

Why it is broken: 25 keys is no key space at all. Even a substitution cipher with a scrambled alphabet (26! keys, about 4 x 10^26) falls to **frequency analysis**, because letter frequencies survive substitution: the most common ciphertext letter is probably E or T.

## Cipher 2: a rail fence

Clue: a joke about trains that "went off the RAIL". Ciphertext: `MO OFRSIB ECSNIENI ULSF`.

A **rail fence** cipher writes the message in a zigzag over a number of rails and reads it off rail by rail. It is a **transposition**: the letters are the plaintext's own, only reordered (you can check: the ciphertext has the letters of a normal English sentence). Try each rail count. With **5 rails, counting the spaces as characters**, it decodes to **"MOBILE FORENSICS IS FUN"**. Without the spaces no rail count gives English, a common trap: tools such as CyberChef have an option for whether spaces are kept.

Why it is broken: the number of rails is the only key, and it cannot exceed the message length.

## Cipher 3: pigpen, then Vigenère

Clue: "Giovan Battista Bellaso probably LOVED pigs". The ciphertext is a picture of angular symbols.

Two layers, two hints:

1. **"pigs"** points to the **pigpen cipher**: each letter is drawn as the piece of a tic-tac-toe grid or an X around it, with or without a dot. Reading the symbols with the standard grids (A-I plain grid, J-R dotted grid, S-V plain X, W-Z dotted X) gives `AWBWDCSOVXW MVQDKWIKDYW HEOD`. That is still not English, so there is another layer.
2. **Bellaso** described in 1553 the cipher now called **Vigenère**: each letter is shifted by the matching letter of a repeated keyword. The capitalised **LOVED** is the key. Decrypting gives **"PIGS ARE TRULY AMAZING ANIMALS"**.

Exercise e1 implements all three decoders. Why Vigenère is broken: the key repeats, so letters a key-length apart are encrypted with the same shift. The **Kasiski examination** finds the key length from repeated fragments; then each position is a Caesar cipher, solved by frequency analysis. It was called "the indecipherable cipher" for three centuries and has been routinely broken since the 1860s.

## What replaces them

Classical ciphers hide the method; modern cryptography assumes the attacker knows the method and protects only the key (Kerckhoffs's principle).

- **Symmetric**: one shared key, fast; today AES (in an authenticated mode such as GCM) or ChaCha20-Poly1305.
- **Asymmetric**: a public and a private key; RSA or elliptic-curve algorithms, used for key exchange and signatures.
- **Hybrid**: TLS uses asymmetric cryptography to agree on a fresh symmetric key, then encrypts the traffic symmetrically.

The week 7 filler activity on symmetric and asymmetric encryption gets the roles right. One reason it gives is off: asymmetric encryption is not slow "because it uses two keys". It is slow because its operations are arithmetic on very large numbers (or elliptic-curve points), thousands of times costlier than AES's simple operations per byte. That is exactly why real systems use the hybrid design.

## Task 2: finding a file in a JPEG

The supplied image is not in this course's files, so this lesson cannot give its answers; here is the method that finds them.

**Steganography** hides the existence of a message; **steganalysis** looks for it. Work from cheap checks to expensive ones:

1. **Metadata**: `exiftool image.jpg` shows comments, software and thumbnails; a message is sometimes simply in a comment field.
2. **Strings**: `strings image.jpg` can reveal file names or text inside the data.
3. **Appended data**: a JPEG ends with the marker bytes `FF D9`. Viewers stop there, so anything after it is invisible. A ZIP archive starting with `PK\x03\x04` after `FF D9` is the classic trick (`copy /b image.jpg + secret.zip out.jpg`). `binwalk image.jpg` lists embedded file signatures; `binwalk -e` extracts them. Exercise e2 finds appended data.
4. **Steganography tools**: `steghide extract -sf image.jpg` (with a passphrase, possibly empty) extracts data hidden inside the JPEG's compressed coefficients. Least-significant-bit hiding in pixels works for lossless formats such as PNG or BMP; JPEG compression would destroy it, which is why JPEG tools hide data in the coefficients instead.
5. **Examine the artefact**: check the extracted file's real type from its first bytes (its "magic number"), not its extension, before opening it, and open it in an isolated environment.

## The rubric

Four criteria at 0-4, so 16 points at most. Two errors show the rubric was adapted from another activity:

- The bands give "Exemplary 16" and "Proficient 12-17": the ranges overlap, and 17 is unreachable.
- The band descriptions speak of "mastery of Wireshark features" and "network investigation", from a network forensics activity. Nothing in this seatwork uses Wireshark.

## Summary

- ROT clue and 25 keys: shift by 2 gives "this can not be this simple".
- RAIL clue: 5 rails with spaces counted gives "MOBILE FORENSICS IS FUN".
- pigs and Bellaso: pigpen symbols, then Vigenère with key LOVED gives "PIGS ARE TRULY AMAZING ANIMALS".
- Classical ciphers fall to brute force, frequency analysis or Kasiski; modern systems use AES, RSA/ECC and hybrid TLS.
- For a JPEG: metadata, strings, data after `FF D9`, binwalk, steghide; check the extracted file's magic number.
