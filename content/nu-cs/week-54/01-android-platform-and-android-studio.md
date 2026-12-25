---
id: w54-01-android-platform-and-android-studio
title: "The Android platform and Android Studio"
week: 54
order: 1
minutes: 35
objectives:
  - describe the five layers of the Android stack and what each gives an app
  - explain API levels and the three SDK settings (minSdk, targetSdk, compileSdk)
  - name an app's building blocks (resources, components, manifest, Gradle build) and where they live in a project
  - say what has changed since the course slides (Kotlin, Jetpack Compose, Kotlin build scripts)
sources:
  - {id: nu-ctapdevl, scope: "Week 3/Week 2 - Intro to Android.pdf (Android as an ecosystem; SDK and Android Studio; Google Play; the five-layer stack; version table Honeycomb to Pie with API levels; what an app is; development challenges; app building blocks); Week 7/Week 3 - Android Studio Fundamentals.pdf (what Android Studio is; six setup and usage steps; manifest, build.gradle, Git, debugger, App Inspection, build variants; the interface panes)"}
verified: false
---
# The Android platform and Android Studio

## Android in one paragraph

Android is a mobile operating system built on the Linux kernel. It runs phones, tablets, watches, TVs and cars, and device makers customise it. An app is one or more interactive screens. The course writes apps in Java with XML layouts, using the Android Software Development Kit (SDK), and the Android Runtime (ART) runs them.

## The stack

The slides describe five layers. Each layer uses the one below it:

```text
  5  System and user apps      Phone, SMS, your app (system apps have no special status)
  4  Java API framework        Views, Activity manager, Notification manager, ...
  3  Android Runtime (ART)     each app in its own process with its own runtime
     + native C/C++ libraries  core system components used by the framework
  2  Hardware Abstraction      standard interfaces for camera, Bluetooth, sensors
     Layer (HAL)
  1  Linux kernel              threads, memory, security, drivers
```

Two consequences for an app developer:

- **Your app calls the framework, not the hardware.** You ask the camera API for a photo. The HAL and the driver below it differ per phone, and you never see them.
- **Each app runs in its own process.** One app crashing does not crash another. Apps cannot read each other's files unless they share data on purpose, for example through an intent or a content provider.

"System apps have no special status" means your app can replace the default SMS or launcher app, and it can also hand work to them: send an intent and the system SMS app sends the message.

## Versions and API levels

Every Android version has an **API level**, a single integer the code uses. The slides stop at Android 9 Pie (API 28, 2018). The later ones:

| Version | API | Year |
|---|---|---|
| 10 | 29 | 2019 |
| 11 | 30 | 2020 |
| 12 / 12L | 31 / 32 | 2021-22 |
| 13 | 33 | 2022 |
| 14 | 34 | 2023 |
| 15 | 35 | 2024 |
| 16 | 36 | 2025 |

A project sets three numbers in its Gradle file:

- **minSdk:** the oldest version the app installs on. Lower reaches more phones but forbids newer APIs unless you check the version at run time. Lab Activity 1 suggests API 21 (Android 5.0).
- **targetSdk:** the version whose behaviour the app has been tested against. Google Play requires a recent target.
- **compileSdk:** the API level the code compiles against. Usually the newest.

## The building blocks

| Block | Written in | Where in the project |
|---|---|---|
| Resources: layouts, strings, colours, images | XML and media files | `app/src/main/res/` (`layout/`, `values/`, `drawable/`) |
| Components: activities, services, helpers | Java (or Kotlin) | `app/src/main/java/<package>/` |
| Manifest: the app's components, permissions, launcher activity | XML | `app/src/main/AndroidManifest.xml` |
| Build configuration: SDK levels, dependencies, variants | Gradle scripts | `build.gradle` or `build.gradle.kts` |

The build turns these into an installable package (APK, or an AAB bundle for Google Play). The **R class** is generated from the resources: `R.layout.activity_main` and `R.id.btnGreet` are integer IDs, which lesson 02 uses.

## Android Studio

Android Studio is the official IDE. The slides list its parts:

- **Templates** for projects and activities (Empty Activity is the usual start).
- **Layout editor** for XML layouts, with a design and a code view.
- **Gradle-based build**, with **build variants** (debug and release, or free and paid versions from one code base).
- **Emulators** via the Device Manager (AVDs), or a real phone over USB with developer options enabled.
- **Logcat and the debugger**: breakpoints in Java code, and the log of `Log.d(...)` calls.
- **App Inspection**: look into a running app's database (lesson 03), network calls and background work.
- **Git** built in.

The slides call build.gradle a Groovy file. Newer projects create `build.gradle.kts` files written in Kotlin; the settings are the same.

## What has changed since the slides

- **Kotlin is Google's preferred language** for Android since 2019. Java still works, and the course labs use it. The concepts (activities, views, resources, the lifecycle) are the same in both.
- **Jetpack Compose** builds UIs in Kotlin code instead of XML layouts. New Android Studio templates default to it. "Empty Views Activity" is the template that still gives you an XML layout and a Java option.
- **Development challenges** from the slides still hold: many screen sizes, performance (never block the main thread), security of user data, compatibility with old versions, and getting users to find the app.

## Summary

- Five layers: apps, Java API framework, ART with native libraries, HAL, Linux kernel. Apps talk to the framework and run in their own process.
- API levels are integers; minSdk, targetSdk and compileSdk control where the app runs and what it may use.
- Resources (XML), components (Java), the manifest and Gradle scripts make up an app; R gives resources integer IDs.
- Android Studio bundles templates, the layout editor, Gradle, emulators, Logcat, the debugger and App Inspection.
- Modern Android prefers Kotlin and Compose; the course's Java and XML still teach the same ideas.
