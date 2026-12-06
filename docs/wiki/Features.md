# Features

## Study modes

- **Explain:** step-by-step explanations and examples.
- **Hints:** prompts the student to attempt the next step.
- **Quiz:** short practice questions.
- **Flashcards:** concise question-and-answer revision cards.

## Image reading (OCR)

Image text is extracted in the browser. The OCR library and worker are loaded when the feature is first used, then the worker is reused for later images in that page session. Large images are reduced to a maximum dimension before OCR to reduce memory and processing load.

## Screen reading

The user explicitly chooses a screen or window. The app captures one frame, releases the screen stream, and then reads the image. Browser and operating-system support varies, especially on iPhone and iPad.

## Progressive Web App

The app shell can be installed where supported. Offline caching is limited to the app shell; AI questions require an internet connection.
