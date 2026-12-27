<p align="center"><img src="assets/logo.png" width="140" alt="MST Team logo"></p>
<h1 align="center">MST Clicker</h1>
<p align="center">A minimal black and white auto clicker for Windows 10 and 11, by MST Team.</p>
<p align="center"><a href="../../releases/latest"><b>Download the latest setup</b></a></p>

![MST Clicker](docs/screenshot.png)

## Features
- Left, right and middle button, millisecond intervals with CPS readout
- Unlimited or fixed click count
- On-screen point marking with multi-point sequences
- Custom shortcuts (keyboard or mouse buttons), toggle or hold
- Profiles, session statistics, update check
- English, Türkçe, Русский

## Run from source
    pip install -r requirements.txt
    python main.py

## Build the installer
Install Python and Inno Setup 6, then run `build.bat`. The result is `release/MSTClicker-Setup.exe`.

## Notes
- The setup file is not code-signed, so Windows SmartScreen may show a warning.
- Programs running as administrator need MST Clicker to run as administrator too.
- Some games and services forbid auto clickers. Check their rules before use.

## License
Source code: [MIT](LICENSE). The MST Team name and logo are not covered by the license.
