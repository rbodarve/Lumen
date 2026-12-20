---
id: w27-06-an-mvc-skeleton-in-tkinter
title: "An MVC skeleton in Tkinter: singletons, auto-imports and fitting an image"
week: 27
order: 6
minutes: 50
objectives:
  - explain how a class-attribute singleton behaves with subclasses, and write one that keeps one instance per class
  - spot mutable class attributes that are shared by every instance
  - weigh automatic package imports against explicit ones
  - scale an image to fit a box on both axes, enlarging as well as shrinking
sources:
  - {id: nu-ccadmacl, scope: "CCADMACL_COM221_FINAL/UI/Main.py (App with class-level widget dictionaries), UI/Controllers/Controller.py (singleton with getInstance), UI/Controllers/__init__.py and UI/Services/__init__.py (automatic imports), UI/Controllers/EventHandlerController.py (selectImage, showImage), UI/Controllers/ServiceController.py, UI/Services/PosterRatePredictor.py, UI/Views/MainView.py, UI/requirements.txt"}
verified: false
---
# An MVC skeleton in Tkinter: singletons, auto-imports and fitting an image

Next to the working `tvGUI.py` (lesson 05), the final folder has a second app in `UI/`, built with more structure. It splits the code into **views** (windows and widgets), **controllers** (what happens on a click) and **services** (the model). This is the model-view-controller (MVC) idea. The skeleton is unfinished: "Predict" only prints a line, and `PosterRatePredictor` is an empty class. Its structure is still worth a careful read, because it uses four Python patterns that are easy to get subtly wrong.

## 1. A singleton through a class attribute

Every controller inherits from `Controller`, which makes `__init__` raise an error and offers `getInstance()` instead:

```python
class Controller:
    __instance = None

    @classmethod
    def getInstance(cls):
        if cls.__instance is None:
            cls.__instance = cls.__new__(cls)
        return cls.__instance
```

`__instance` is name-mangled to `_Controller__instance`. When a subclass calls `getInstance()`, the assignment creates that attribute on the subclass. So `ServiceController` and `EventHandlerController` each get their own instance. That is what the author wanted, and it works in this app.

It breaks in one order. If anything calls `Controller.getInstance()` first, the base class gets an instance. A later `ServiceController.getInstance()` then *reads* the inherited attribute, finds it is not None, and returns the **base** `Controller` object, not a `ServiceController`. Nothing fails until a method that only the subclass has is called.

A safer singleton stores instances in a dictionary keyed by the class. In Python there is an even simpler option: a module is created once, so a module-level object is already a singleton. `service = ServiceController()` at the bottom of its module, and `from Controllers.ServiceController import service` wherever it is needed.

## 2. Mutable class attributes

`App` declares its widget registry at class level:

```python
class App(tk.Tk):
    __widgets: Dict[str, tk.Widget] = {}
```

A dictionary written in the class body is created **once** and shared by every instance. `self.__widgets[name] = widget` changes that shared dictionary. With one window this does no harm. A second `App`, or a test that builds two, would see the first one's widgets. Create mutable state in `__init__`: `self.__widgets = {}`.

## 3. Automatic imports

`Controllers/__init__.py` and `Services/__init__.py` find every `.py` file in their folder with `glob`, import it, and expect a class with the same name as the file. If the class is missing, they raise `RuntimeError`.

`Services/EventHandlers.py` is an **empty** file. So the first `import Services` anywhere in the app will fail. Nothing imports it yet, which is the only reason the app starts.

Automatic discovery saves a line per module. It costs more than that: an editor cannot see where names come from, adding a scratch file can break start-up, and the import order follows the file system. For a handful of modules, write the imports out:

```python
from Controllers.EventHandlerController import EventHandlerController
from Controllers.ServiceController import ServiceController
```

## 4. Fitting an image into a box

`showImage` scales the chosen poster to the preview label. It compares only the longer side of the image with the same side of the box, and its ratio is inverted when the image is smaller than the box:

- a 200 × 300 image in a 400 × 600 box becomes **100 × 150**: it shrinks, when it should double;
- a 1000 × 800 image in a 500 × 300 box becomes 500 × 400: the height overflows the box.

The correct scale is the smaller of the two ratios, which fits both sides at once:

```python
scale = min(box_w / img_w, box_h / img_h)
new_size = (round(img_w * scale), round(img_h * scale))
```

Pillow's `img.thumbnail((box_w, box_h))` does the same for shrinking (it never enlarges). Also note that a Tk widget reports a width of 1 until it has been drawn: call `widget.update_idletasks()` before you read `winfo_width()`.

## Smaller points

- `selectImage` saves the chosen **file** path as the "last directory". Use `os.path.dirname(file)`.
- `selectImage` is annotated `-> str` but returns nothing. Annotations are only useful if they are true; a type checker such as mypy would flag this.
- `requirements.txt` lists `tk==0.1.0`. Tkinter comes with the Python installer and cannot be installed with pip; that line names an unrelated package. The real model code will also need NumPy, OpenCV, pandas and scikit-learn, pinned to the versions that saved the model (lesson 04).
- `iconbitmap("assets/icon.ico")` uses a Windows icon format. On Linux it raises an error. Guard it, or use `iconphoto` with a PNG.

The structure (views, controllers, services) is a good plan for an app that will grow. The lesson is to keep the plumbing plain. Explicit imports, state created in `__init__` and one clear place for the model make it easier to finish than a clever framework.
