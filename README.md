# RegiisJoy Wireless Arcade Stick Driver for Steam Deck & Linux

A lightweight user-space Linux / SteamOS driver that converts the **RegiisJoy Wireless Arcade Game Console Gamepad Controller** (AA-battery powered, 2.4G USB dongle) into a native **Microsoft Xbox 360 Controller** with full Steam Input support, Smart Shift combos, and two-button chords.

![RegiisJoy Wireless Arcade Controller](controller.jpg)

## Supported Hardware
* **Brand / Layout:** RegiisJoy 1-Player Wireless Arcade Stick (`A–H`, `Coin`, `Play/Pause`, digital joystick, powered by 2x AA batteries)
* **Likely Retail Model IDs:** `WGC-S01` / `LKR-P2` (Pandora's Box style wireless sticks)
* **USB Dongle Identifier (`lsusb`):**
  ```text
  Bus 001 Device 008: ID 20bc:5500 ShenZhen ShanWan Technology Co., Ltd. Frostbite controller
  ```

### Why This Driver Is Needed
When plugged into a Steam Deck or Linux PC, the `20bc:5500` ShanWan 2.4G dongle exposes three virtual `Twin USB Joystick` interfaces (`bInterfaceNumber` `00`, `01`, and `02`), two of which are non-functional ghost devices that cause SteamOS to ignore all button presses. This package:
1. Hides the two dead USB interfaces (`01` and `02`) via a `udev` rule.
2. Bridges the active interface (`00`) into a clean virtual **Xbox 360 Controller** via Python `evdev`/`uinput`.
3. Adds **Smart Tap vs. Hold Shift** on `Play/Pause` and **80ms chord detection** so all 10 physical buttons can trigger up to 25 distinct Xbox 360 inputs inside Steam Input.

---

## Default Button & Combo Map

### Single Presses

| Arcade Button | Xbox 360 Output |
| :--- | :--- |
| **Joystick** | Left Analog Stick + D-Pad |
| **A / B / C / D** | `A` / `B` / `X` / `Y` |
| **E / F** | `LB` / `RB` |
| **G / H** | `LT` / `RT` |
| **Coin** | `Back / Select` |
| **Play/Pause** *(Quick Tap)* | `Start` |

### Smart Shift Combos (`Hold Play/Pause + Button`)

| Combo | Xbox 360 Output |
| :--- | :--- |
| **Play/Pause + Coin** | `Guide / Home` *(Steam / RetroArch Quick Menu)* |
| **Play/Pause + A** | `L3` *(Left Stick Click)* |
| **Play/Pause + B** | `R3` *(Right Stick Click)* |
| **Play/Pause + C / D / E / F** | Right Stick `Up` / `Down` / `Left` / `Right` |
| **Play/Pause + G / H** | Extra Gamepad Buttons (`TRIGGER_HAPPY7` / `8`) |

### Two-Button Chords (`Press Both Together`)

| Chord | Xbox 360 Output |
| :--- | :--- |
| **A + B** | `L3` *(Left Stick Click)* |
| **B + C** | `R3` *(Right Stick Click)* |
| **C + G / D + E / E + F / F + H** | Right Stick `Up` / `Down` / `Left` / `Right` |

---

## Installation (Steam Deck / SteamOS)

1. Switch your Steam Deck to **Desktop Mode** (**Power** -> **Switch to Desktop**).
2. Open **Konsole** and run:
   ```bash
   git clone https://github.com
   cd regiisjoy-steamdeck-driver
   chmod +x install.sh uninstall.sh
   ./install.sh
   ```
3. Unplug and re-plug the 2.4G USB dongle, then return to **Gaming Mode**.
4. Go to **Steam** -> **Settings** -> **Controller**, select **Xbox 360 Controller**, and customize your layout per game using Steam Input.

> **Note on SteamOS Updates:** Major SteamOS system updates overwrite `/etc/`. If the controller stops working after an OS update, simply re-run `./install.sh` from your saved folder.

---

## Uninstallation

To remove the background service, `udev` rule, and installed script:
```bash
cd ~/regiisjoy-steamdeck-driver
./uninstall.sh
```

This driver brought to you by Google Gemini and Goatheadman, Gatekeeper to the World of Drathos. It has been reviewed and refined by human eyes and hands. It brings this chinese crafted wireless game controller to the steamdeck. It must be installed in desktop mode but runs as a service in gaming mode.  It appears as an XBOX 360 controller in setup.  Go to setup>controller in gaming mode and program yours after you do the desktop mode install.  You can use the additional two button combos to round out the full suite of 360 buttons.  

I'm enjoying it mainly with ES-DE emulations. Its hearty joystick and mashable buttons bring back the feel of old school arcade games. I do wish I got the dual stick version as there is not a good way to play crazy climber with this one. 

Happy arcade gaming!
@goatheadman on github