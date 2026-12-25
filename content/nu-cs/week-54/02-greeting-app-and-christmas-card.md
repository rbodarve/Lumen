---
id: w54-02-greeting-app-and-christmas-card
title: "Lab 1 and the midterm: a greeting app and a greeting card"
week: 54
order: 2
minutes: 40
objectives:
  - read an XML layout and explain match_parent, wrap_content, dp, sp and @+id
  - explain what setContentView, findViewById and setOnClickListener do at run time
  - show a Toast from inside a click listener, and move hard-coded text into strings.xml
  - say why a greeting can vanish when the phone rotates, and design a readable, accessible card screen
sources:
  - {id: nu-ctapdevl, scope: "Week 5/Lab Activity 1-Android App.pdf (HelloUserApp: objectives, Empty Activity with Java and minimum SDK 21, the LinearLayout with tvTitle, etName, btnGreet, tvGreeting, MainActivity with findViewById and the click listener, expected output, the four lab questions, submission); Week 5/Exercise_SimpleGreeting.pdf (answers to the lab questions); Week 7/Midterm Activity.pdf (Christmas greeting card app: content, required components, design guidelines, naming, submission, rubric 35/25/25/15)"}
verified: false
---
# Lab 1 and the midterm: a greeting app and a greeting card

## Lab 1: the app

HelloUserApp shows a title, a name field, a "Greet Me" button and an empty text line. When the user types a name and taps the button, the text line shows "Hello, [Name]! Welcome to Android Development." If the field is empty, it shows "Please enter your name."

## The layout

```xml
<LinearLayout android:orientation="vertical" android:padding="16dp"
    android:layout_width="match_parent" android:layout_height="match_parent">
    <TextView android:id="@+id/tvTitle" android:textSize="20sp" ... />
    <EditText android:id="@+id/etName" android:hint="Enter your name" ... />
    <Button   android:id="@+id/btnGreet" android:text="Greet Me" ... />
    <TextView android:id="@+id/tvGreeting" android:textSize="18sp" ... />
</LinearLayout>
```

| Attribute | Meaning |
|---|---|
| `orientation="vertical"` | children stack top to bottom |
| `match_parent` | as wide (or tall) as the parent |
| `wrap_content` | just big enough for the content |
| `16dp` | density-independent pixels: the same physical size on every screen |
| `20sp` | scale-independent pixels: like dp, but grows with the user's font-size setting; use for text |
| `@+id/etName` | create the ID `etName` in the R class |

## The Java code, step by step

```java
setContentView(R.layout.activity_main);
etName = findViewById(R.id.etName);
btnGreet.setOnClickListener(new View.OnClickListener() { public void onClick(View v) { ... } });
```

The lab asks what each call does. The exercise answers say these calls "tell Android Studio" where things are. Android Studio only builds the app; these calls run **on the phone**, when the activity starts:

- **`setContentView(R.layout.activity_main)`** reads the layout XML, creates the view objects it describes (this is called *inflating*), and makes that tree of views the activity's screen.
- **`findViewById(R.id.etName)`** searches that tree for the view with this ID and returns the object, so Java code can read or change it. It returns `null` if no view in the current layout has the ID. That is why it must come **after** `setContentView`.
- **`setOnClickListener(...)`** registers an object whose `onClick` method the system calls when the user taps the button. The code inside does not run when the line is reached; it runs later, at each tap.

## The optional challenge: a Toast

The lab asks for a Toast (a short pop-up message) when the name is empty:

```java
if (name.isEmpty()) {
    Toast.makeText(MainActivity.this, "Please enter your name.", Toast.LENGTH_SHORT).show();
    return;
}
```

Two traps:

- **`this` inside the listener** is the anonymous `OnClickListener`, not the activity. `makeText` needs a Context, so write `MainActivity.this`. With a lambda, `btnGreet.setOnClickListener(v -> { ... })`, plain `this` means the activity again.
- **Forgetting `.show()`** builds the Toast and never displays it.

## Strings belong in strings.xml

The lab types every text into the XML and the Java code. Android Studio marks these as warnings. Put them in `res/values/strings.xml`:

```xml
<string name="greet_button">Greet Me</string>
<string name="greeting">Hello, %1$s! Welcome to Android Development.</string>
```

Then use `android:text="@string/greet_button"` in the layout and `getString(R.string.greeting, name)` in Java. Two gains: a translator can add `values-fil/strings.xml` without touching code, and the `%1$s` placeholder lets a language put the name in a different place in the sentence.

## Why the greeting vanishes on rotation

Rotate the phone after greeting: the name stays in the EditText, but the greeting line goes blank.

Rotation is a configuration change. Android destroys the activity and creates it again, calling `onCreate` a second time. Views save some state automatically: an EditText keeps its text. A TextView does not save its text by default (`android:freezesText` is false). The fix is to keep screen state outside the view: save it in `onSaveInstanceState` and restore it in `onCreate`, or hold it in a `ViewModel`, which survives configuration changes.

## The midterm: a Christmas greeting card

The midterm asks for a one-screen app for the student's loved ones: a festive background, a decorative image, a message of three to five sentences, a signature, and a button that shows a Toast. It must use an ImageView, TextViews, a Button, and a LinearLayout or ConstraintLayout; a ScrollView is optional for long messages.

| Criterion | Points |
|---|---|
| Creativity and theme | 35 |
| Message quality | 25 |
| UI layout and organisation (spacing, alignment, readability) | 25 |
| Technical requirements (button, required components) | 15 |

Design-focused does not mean anything goes. Three checks earn the "readability" marks:

- **Contrast.** Red and green backgrounds with gold text can fall far below the 4.5:1 contrast ratio that WCAG asks for body text (week 50 lesson 01 computed it). Test the exact colours; put text on a plain panel if needed.
- **Long text scrolls.** A five-sentence message in large script font overflows a small phone. Wrap the message in a ScrollView, and test on a small emulator.
- **Images have a description.** Give a meaningful ImageView `android:contentDescription="@string/tree_desc"`, so screen readers can describe it. A purely decorative image should be hidden from them with `android:importantForAccessibility="no"`.

Use images you may use: royalty-free, as the brief says, and credit them in the reflection.

## Summary

- dp for sizes, sp for text, `@+id` creates an ID; `wrap_content` and `match_parent` size views.
- setContentView inflates the layout at run time; findViewById returns a view from it (or null); a listener's code runs at each tap.
- Toast from a listener: `MainActivity.this` and `.show()`. Texts go in strings.xml, with `%1$s` placeholders.
- Rotation recreates the activity; save screen state yourself or in a ViewModel.
- A card is read first: check contrast, scrolling and content descriptions.
