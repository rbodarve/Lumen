---
id: w50-01-hci-foundations-human-computer-interaction
title: "HCI foundations: the human, the computer and the interaction"
week: 50
order: 1
minutes: 30
objectives:
  - state what HCI studies and name its key components
  - describe the human as an information processor with limited channels and memory
  - tell a slip from a mistake and pick the design fix for each
  - check whether a colour pair has enough contrast to read
sources:
  - {id: nu-ccinthci, scope: "Week 6/Introduction to HCI.pdf (learning outcomes; ACM definition of HCI with design, evaluation and implementation examples; design quote from a 2000 interview; brief history from the late 1970s; key components; importance of HCI); Week 7/2-3 Human vs Computer Senses.pdf (the human: channels, memory, reasoning, slips and mistakes; the computer: text entry, pointing, displays, raster vs vector, VR, physical devices, memory, processing; the interaction: domain, goal, task, ergonomics, interaction styles; the paradigm: batch, time sharing, networks, direct manipulation, the web, ubiquitous computing, the waterfall model)"}
verified: false
---
# HCI foundations: the human, the computer and the interaction

This lesson opens the human-computer interaction (HCI) course. The first two decks set up three parts: the human, the computer, and the interaction between them. All later work in the course, including user-centred design, design thinking and heuristic evaluation, builds on this picture.

## What HCI is

The intro deck quotes the ACM definition. HCI is the discipline concerned with the **design, evaluation and implementation** of interactive computing systems for human use, and with the phenomena around them. The deck illustrates each part:

- **design**: a screen-flow diagram;
- **evaluation**: a usability test, with a user at a computer and an observer beside them;
- **implementation**: a menu bar and toolbar.

HCI emerged in the late 1970s and early 1980s, as personal computers reached people who were not specialists. Graphical interfaces such as the Macintosh's made that shift visible. The field now covers mobile, wearable, AR, VR and AI interfaces.

The deck names four key components: interface design, usability testing, accessibility and interaction techniques. It also gives four reasons HCI matters: user experience, accessibility, safety and efficiency, and innovation.

A quoted 2000 interview adds a warning: users find it hard to say what they want before they have seen it. Asking users is necessary but not enough. You also have to watch them and test prototypes with them, which is the subject of lessons 2 and 3.

## The human

The senses deck models a person as a limited information processor:

```
input channels ──▶ sensory memory ──▶ short-term (working) memory ◀──▶ long-term memory
(sight, hearing,     (a moment)          (a few items, seconds)         (large, lasting)
 touch, movement)                                │
                                                 ▼
                              reasoning, problem solving, skill ──▶ output (movement, speech)
```

**Channels.** Information comes in through sight, hearing and touch (the haptic channel), and goes out through movement and speech. A design that uses only one channel fails people who cannot use that channel. For example, a red error border alone fails people who cannot see red.

**Memory.** Sensory memory holds an impression just long enough to pass it on. Working memory holds only a small amount for a short time. The deck says "small amount"; classic estimates are about 7 ± 2 items (Miller, 1956), and later work puts it nearer 4 chunks. Long-term memory is large but slow to write and to search.

The design rule follows from these limits: **recognition beats recall**. Show the options instead of making people remember them. Group long numbers into chunks, so that 09171234567 reads as 0917 123 4567.

**Errors.** The deck separates two kinds:

| | slip | mistake |
|---|---|---|
| intention | right | wrong |
| cause | inattention, poor motor skill, a changed habit | wrong understanding of the system |
| example | clicking "Delete" next to "Save" | deleting a file because you think it is a copy |
| design fix | space dangerous buttons apart, allow undo, confirm destructive actions | make the system state visible, use clear labels and feedback |

Better training does little for slips, because the user already knows what to do. The design has to catch them.

## The computer

The deck surveys the machine side as the devices people touch:

- **Text entry:** keyboard (104 keys is the de facto PC layout), phone keypads, speech recognition and handwriting recognition.
- **Pointing:** mouse, touchpad, stylus and trackball.
- **Displays:** raster screens. A raster image is made of pixels and blurs or gets jagged when enlarged. A vector image is stored as shapes and scales cleanly, which is why logos are kept as vectors.
- **VR and 3D devices:** goggles, gloves and headphones.
- **Physical-world devices:** sensors, haptic and sound feedback, and paper in and out (printers, scanners and OCR).
- **Memory and processing:** RAM for short-term storage and disks for long-term storage. The deck notes that a system can be too slow for the user, and that network delay counts too.

Some details have aged or are too narrow:

- **Long-term storage:** the deck lists magnetic and optical disks. Most machines now use solid-state drives.
- **Optical mouse:** the deck credits Microsoft with the optical mouse in 1999. Optical mice existed around 1980, but they needed a special patterned pad. Microsoft's 1999 model was an early LED mouse that worked on ordinary surfaces `[unverified]`.

## The interaction

The deck defines an interaction with three terms:

1. **Domain:** the area of work, for example home electricity use.
2. **Goal:** what the user wants to achieve, for example to lower the monthly bill.
3. **Task:** the steps the user takes, for example to read the meter and enter the value.

The fit of the system's tasks to the user's goals is what usability measures.

**Ergonomics** fits the workplace and the product to the people who use them. Examples:

- group controls by function, frequency of use or sequence;
- make seating adjustable;
- control lighting, noise and temperature;
- use colour carefully.

The colour example in the deck is red for warning and green for OK, "with awareness of colour-blindness".

**Interaction styles:**

- command line;
- menus;
- natural language;
- question-and-answer and query dialogues;
- form fills and spreadsheets;
- WIMP (windows, icons, menus, pointer), first used on the Xerox Alto;
- point and click;
- 3D interfaces.

Two definitions in the deck are too narrow:

- **Command line:** the deck describes it as an interface found on network devices such as routers. Routers have one, but so does every operating system's shell. The point is that the user types commands at a prompt.
- **Natural language:** the deck describes it as a programming language that uses human grammar. As an interaction style, natural language means the user types or speaks ordinary sentences, as in a voice assistant or a chatbot.

## Paradigms

The deck traces how people have used computers over time:

1. **Batch processing:** submit jobs and wait for the results (impersonal computing).
2. **Time sharing:** many users share one machine interactively.
3. **Networks:** computers connected to share data (community computing).
4. **Graphics and direct manipulation:** act on visible objects instead of typing commands.
5. **The World Wide Web:** a graphical layer over the Internet. The deck stresses that the web is not the Internet.
6. **Ubiquitous computing:** processing embedded in everyday objects, always connected.

Each paradigm moved the computer closer to the user's task. The deck ends with the waterfall model. Lesson 2 shows why user-centred design pushes back against it.

## Checking colour contrast

"Use colour carefully" can be checked with a number. The Web Content Accessibility Guidelines (WCAG) define a **contrast ratio** between two colours:

1. Convert each sRGB channel c (0–255) to linear light: c′ = c/255; if c′ ≤ 0.03928, use c′/12.92, else ((c′ + 0.055)/1.055)^2.4.
2. Relative luminance: L = 0.2126·R + 0.7152·G + 0.0722·B.
3. Ratio = (L_lighter + 0.05) / (L_darker + 0.05). It runs from 1 (identical) to 21 (black on white).

WCAG level AA asks for at least **4.5** for normal text and 3 for large text.

| pair | ratio | AA for normal text? |
|---|---|---|
| black on white | 21.0 | yes |
| blue #0000FF on white | 8.59 | yes |
| grey #767676 on white | 4.54 | yes |
| grey #777777 on white | 4.48 | no, by a hair |
| pure red on green #008000 | 1.29 | no |

The red-on-green row explains the deck's colour-blindness warning. The two colours differ in hue but have almost the same luminance. A reader who cannot tell red from green sees almost no difference. Never let colour be the only signal. Add an icon, a word or a shape.

## Summary

- HCI designs, evaluates and implements interactive systems for people.
- People have narrow channels and a small working memory. Show options, chunk information, and use more than one channel.
- A slip is a right intention carried out wrongly; a mistake is a wrong intention. Design against slips with spacing and undo, and against mistakes with visibility and feedback.
- Domain, goal and task describe an interaction; usability is how well the tasks serve the goals.
- Contrast is measurable: aim for at least 4.5:1 for body text, and never rely on colour alone.
