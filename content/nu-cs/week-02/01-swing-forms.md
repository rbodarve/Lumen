---
id: w02-01-swing-forms
title: "Swing forms: input fields, validation and saving records"
week: 2
order: 1
minutes: 45
objectives:
  - lay out a data-entry form with labels, text fields, combo boxes and buttons
  - validate input and report problems next to the field or in a dialog
  - keep the data and its rules in a plain class that can be tested without a window
  - save form records to a text file and load them back
sources:
  - {id: nu-ccprgg2l, scope: "Week 11/swingall/swingForm/src/dormInfo.java (dorm information form saved to a text file)"}
  - {id: nu-ccprgg2l, scope: "Week 11/swingall/swingSamples/src/swingsamples/*.java (userInfo, storeuserInfo, FileReaderFrame, basicArithmeticOperation, promptAssortedPrograms)"}
  - {id: nu-ccprgg2l, scope: "Week 11/swingall/swingOldPrograms/src/swingoldprograms/guiOldProgram.java (console programs moved into a GUI)"}
verified: false
---
# Swing forms: input fields, validation and saving records

Last week's window had one button. Real programs collect **records**: a dorm resident, a user, an order.
The week 11 programs do this. They show a form, check what was typed, and append it to a text file. This
lesson shows how to build such a form so it stays easy to change and to test.

## The form: components and a grid

A form is a list of label + field pairs, then buttons. `GridLayout(rows, 2)` gives equal cells.
`GridBagLayout` gives full control, but it is verbose. For simple forms, a grid in a `BorderLayout.CENTER`
with a button row in `SOUTH` works well.

```java
JPanel fields = new JPanel(new GridLayout(0, 2, 8, 8));   // 0 rows = as many as needed, 2 columns, 8 px gaps
JTextField name = new JTextField(20);
JTextField room = new JTextField(5);
JComboBox<String> building = new JComboBox<>(new String[] {"North", "South"});
fields.add(new JLabel("Name"));     fields.add(name);
fields.add(new JLabel("Room"));     fields.add(room);
fields.add(new JLabel("Building")); fields.add(building);

JButton save = new JButton("Save");
JPanel buttons = new JPanel(new FlowLayout(FlowLayout.RIGHT));
buttons.add(save);

JFrame f = new JFrame("Dorm information");
f.add(fields, BorderLayout.CENTER);
f.add(buttons, BorderLayout.SOUTH);
```

Useful components for forms: `JTextField` (one line), `JPasswordField` (hidden text, read with
`getPassword()`), `JTextArea` (several lines, put it in a `JScrollPane`), `JComboBox` (pick one),
`JCheckBox`, and `JRadioButton` in a `ButtonGroup` (pick exactly one).

## Separate the data from the window

Many first GUI programs do everything inside the button listener: read the fields, check them, format a
line and write the file. That works, but you can only test it by clicking. Split it in three:

```
 ┌──────────────┐  reads fields   ┌──────────────────┐  save/load  ┌────────────────┐
 │  Form (Swing)│ ──────────────► │ Resident (record)│ ──────────► │ ResidentFile   │
 │  listeners   │ ◄── errors ──── │ validate()       │             │ (text file I/O)│
 └──────────────┘                 └──────────────────┘             └────────────────┘
```

```java
record Resident(String name, int room, String building) {
    static Resident parse(String name, String room, String building) {
        if (name.isBlank()) throw new IllegalArgumentException("Name is required");
        int r;
        try { r = Integer.parseInt(room.trim()); }
        catch (NumberFormatException e) { throw new IllegalArgumentException("Room must be a number"); }
        if (r < 100 || r > 999) throw new IllegalArgumentException("Room must be 100-999");
        return new Resident(name.trim(), r, building);
    }
    String toLine() { return name + "," + room + "," + building; }
    static Resident fromLine(String line) {
        String[] p = line.split(",", -1);
        return new Resident(p[0], Integer.parseInt(p[1]), p[2]);
    }
}
```

The listener becomes short. All the rules now live in `Resident.parse`, which a plain `main` or a unit
test can call:

```java
save.addActionListener(e -> {
    try {
        Resident r = Resident.parse(name.getText(), room.getText(), (String) building.getSelectedItem());
        Files.writeString(Path.of("residents.txt"), r.toLine() + "\n",
                          StandardOpenOption.CREATE, StandardOpenOption.APPEND);
        JOptionPane.showMessageDialog(f, "Saved " + r.name());
        name.setText(""); room.setText("");
        name.requestFocusInWindow();
    } catch (IllegalArgumentException ex) {
        JOptionPane.showMessageDialog(f, ex.getMessage(), "Check the form", JOptionPane.WARNING_MESSAGE);
    } catch (IOException ex) {
        JOptionPane.showMessageDialog(f, "Could not save: " + ex.getMessage(), "Error", JOptionPane.ERROR_MESSAGE);
    }
});
```

## Validation that helps the user

- Say exactly what is wrong and how to fix it: "Room must be 100-999", not "Invalid input".
  `parse` stops at the first problem. To report every problem at once, collect the messages in a list
  and throw one exception that holds them all.
- Keep what the user typed. Clear the fields only after a successful save.
- Put the focus back where the user needs it (`requestFocusInWindow()`).
- Disable the Save button while required fields are empty, if you want to go further: listen to the
  fields' documents with a `DocumentListener`.

## A text-file format that survives

`toLine` writes comma-separated values. Two things break naive formats:

1. **A comma inside a value** (`"Cruz, Ana"`) shifts every later column. Reject commas in `parse`, or
   choose a separator that cannot appear (a tab), or use a CSV library that quotes values.
2. **Empty trailing values**: `"a,b,".split(",")` drops the last empty string. `split(",", -1)` keeps it.

Loading is the mirror image: `Files.readAllLines`, then `fromLine` for each line. Put that in a `JTable`
or a `JTextArea` to show what was saved.

## Summary

- Build forms from label/field pairs in a `GridLayout`, with a button row below.
- Keep the data and its rules in a plain class (a record with `parse`), and keep listeners short.
- Report specific errors, keep the user's input, and clear fields only after success.
- Pick a file format that tolerates real data: no stray separators, and `split(",", -1)`.
