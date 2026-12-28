HUNTER ASSASSIN ARENA - ANDROID PROJECT STARTER

Included:
- main.py: your uploaded Pygame game
- GRASS TILE.jpg: grass background cropped from your screenshot
- buildozer.spec: starting configuration for building an Android APK

IMPORTANT
This is an Android build project, not an APK yet. An APK cannot be built
inside this chat environment because the Android SDK/NDK + Buildozer toolchain
is not installed here.

Build on a Linux PC (or Windows using WSL2 Ubuntu):
1. Install Python 3, pip, Java, and the Android build dependencies required by
   the current Buildozer documentation.
2. Install Buildozer in a virtual environment: pip install buildozer
3. Open a terminal in this folder.
4. Run: buildozer android debug
5. When it finishes, the APK will be in the bin/ folder.

The project is configured for portrait (vertical) orientation with a 480x800 game layout. It includes touchscreen joystick, FIRE, DASH and STORE controls.
The game loads GRASS TILE.jpg from the same folder as main.py.
