# Pixel 10 Pro: bring back the rear camera after the ultrawide fails (Magisk module)

[中文](README.md) · **English**

On a Pixel 10 Pro (`blazer`), once the ultrawide camera drops off the bus (loose flex cable, dead module), **the entire rear camera disappears**. The main and telephoto cameras are healthy but cannot be opened either, and the system flashlight stops working.

This repository documents the cause, a workaround and every parameter that was tried, and ships a Magisk module that only sets system properties, so that the rear camera comes back as a "main + telephoto" combination.

| Document | Content |
|---|---|
| This page | Symptoms, cause, solution, parameter tables for the Pixel 10 Pro |
| [docs/GCAM_FLAGS.md](docs/GCAM_FLAGS.md) | Pixel Camera internal flags: how to override them, defaults for every device family from Pixel 6 to Pixel 10, device identification table |
| [docs/METHODOLOGY.md](docs/METHODOLOGY.md) | How the parameters were found, and how to redo it for another device or version |
| [docs/data/](docs/data) | Raw data: 1065 Pixel Camera flag names, per-device defaults as CSV, 1856 HAL property names |
| [tools/](tools) | The four scripts used for the analysis |

## Tested on

| Item | Value |
|---|---|
| Device | Pixel 10 Pro (`blazer`, platform `laguna`) |
| System | Android 17, `CP3A.261005.005` |
| Camera HAL | `com.google.pixel.camera.hal` APEX, versionCode `1915780552` |
| Pixel Camera | `11.3.038.1034874806.21` |
| Root | Magisk 30.7 (properties must be set early in boot) |

Other Pixels and other system versions were not tested. The property names come from strings in the HAL binary and may be renamed or removed in another build.

## Symptoms

- The stock camera app only works with the front camera; switching to the rear camera fails or crashes. Third-party apps find no rear camera.
- `dumpsys media.camera` reports `Number of camera devices: 1`, the front camera (ID 1) only.
- The system flashlight is unavailable.
- In the weeks before, the camera HAL crashed now and then with the same message in its tombstones:

```
cam3_sensor node in top_graph_for_camera_RearMultiFov failed to Start:
UNAVAILABLE: RearWide power up failed, FAILED_PRECONDITION: TAOTIE_UW Power up ReadSensor id failed.
```

## Cause

1. At startup the camera HAL (Lyric) powers up each lens and reads the sensor ID. For the ultrawide (sensor codename `TAOTIE_UW`) the read fails; I2C returns `-121` (no acknowledge).
2. The HAL marks `RearWide` (HAL ID 3) and `RearWideVirtual` (HAL ID 9) as `Not present`.
3. The rear camera is exposed as a single logical camera, `RearMultiFov` (public ID 0), which by default has six members including those two. If any member is missing, the whole logical camera is declared unavailable:

```
Physical camera ID(RearWide) is not present
Physical camera ID(RearWideVirtual) is not present
Logical camera ID(RearMultiFov) has physical cameras that are not present
camera id(0), device status(0)
```

4. The main and telephoto cameras have no public ID of their own, so they vanish with it. The flash belongs to the rear camera, so the flashlight goes too.

A hardware fault in one lens is amplified by software into the loss of three.

### How to check that you have the same problem

```sh
adb shell dumpsys media.camera | grep -E "Number of camera devices|hal id"
```

If you see `RearWide hal id: 3, status: Not present` while `Rear` and `RearTele` are `Present`, it is this problem. With root you can also read the probe reports under `/data/vendor/camera/peripheral_probe_results/`, which list the failing parts (`sensor-taotie-uw` and so on).

## Solution

The HAL has a set of debug properties that change which members make up the rear logical camera, and they are honoured on user builds. One combination is exactly "main + telephoto" without the ultrawide. Two internal flags of Pixel Camera then make the stock app accept that layout.

The module is a single `system.prop`:

```properties
vendor.camera.debug.expose_hexa_logical_rear_cam_only=false
vendor.camera.debug.expose_logical_rear_cam_only=true
camera.p20_lens_setup=0
camera.falcon_enabled=0
```

Magisk loads these in the `post-fs-data` stage, before the camera HAL starts, so the rear camera is ID 0 from boot.

### Install

1. Download `rear_cam_no_uw-v1.0.zip` from [Releases](../../releases).
2. In Magisk choose "Install from storage", then reboot.
3. Check that the stock camera opens the rear camera, that a third-party app (a QR scanner, for example) can use it, and that the flashlight tile works.

### Try it without rebooting

```sh
su
setprop vendor.camera.debug.expose_hexa_logical_rear_cam_only false
setprop vendor.camera.debug.expose_logical_rear_cam_only true
setprop camera.p20_lens_setup 0
setprop camera.falcon_enabled 0
am force-stop com.google.android.GoogleCamera
stop vendor.camera-provider-2-7-google; start vendor.camera-provider-2-7-google
```

These properties are not persistent; a reboot restores the original state. If the flashlight is unavailable after trying this, see [the flashlight note](#flashlight-unavailable).

### Uninstall

Disable or remove the module in Magisk and reboot. **Remove the module once the ultrawide hardware is repaired**, otherwise the ultrawide stays masked.

## State with the module active

| Item | State |
|---|---|
| Rear camera (public ID 0) | Logical camera made of main (HAL ID 2) + telephoto (HAL ID 4) |
| Zoom range | 1×–30× (as reported by the HAL) |
| Flash / flashlight | Available |
| Ultrawide, 0.5×, macro | Not available |
| Third-party apps | WeChat QR scanning works |
| Pixel Camera | Opens the rear camera and takes photos; high zoom is broken, see below |

## Known issues

### HAL crash at high zoom in Pixel Camera

At the moment the lead camera switches from main to telephoto, the HAL aborts and restarts itself. The app freezes or closes:

```
multicam_node.cc: new lead: camera: 4(RearTele) ...
raw_hash_map.h: Check failed: it != this->end()
```

The failing lookup is in `multicam_fov_transition_resolver.cc`, the field-of-view transition state machine.

- In good light it triggers above roughly 4.8× (the default telephoto hand-over ratio).
- In low light or at close range the 3A module votes against the hand-over (`BlockTele ... zoom range [1, 8)` in the log), which delays the trigger to about 8×.
- Tapping the 10× button always triggers it.

No property was found that avoids it; the attempts are listed under [Parameters that did not help](#parameters-that-did-not-help-or-made-it-worse). **Stay at or below 4× in Pixel Camera.**

The crash was confirmed with Pixel Camera only. Whether third-party apps trigger it at high zoom was not tested.

### Flashlight unavailable

SystemUI's flashlight controller remembers the ID of the first rear camera with a flash that it finds, and never looks again. If the rear camera layout changes while SystemUI is running (for example while trying other combinations), it keeps the stale ID and the tile is greyed out:

```sh
adb shell dumpsys activity service com.android.systemui/.SystemUIService | grep -A3 "FlashlightController state"
# mCameraId=5  mTorchAvailable=false   <- an ID that no longer exists
```

Restart SystemUI or reboot. This does not happen when the module applies the properties at boot.

### Other

- Face deblur (Falcon) is turned off because it needs RAW from both the main and the ultrawide camera.
- Portrait, Night Sight, video and other modes were not tested one by one.
- After switching properties at runtime, the HAL may crash once or twice the first time Pixel Camera opens the rear camera, then recover. Whether this also happens when the properties are applied at boot was not verified.

## Parameters

### Camera IDs

| Name | HAL ID | Sensor codename | Notes |
|---|---|---|---|
| `RearMultiFov` | 0 (public) | — | Rear logical camera |
| `FrontMultiFov` | 1 (public) | — | Front logical camera, members `[8, 7]` |
| `Rear` | 2 | `boitata` | Rear main |
| `RearWide` | 3 | `taotie-uw` | Rear ultrawide (the faulty one here) |
| `RearTele` | 4 | `taotie-tele` | Rear telephoto |
| `RearVirtual` | 5 | `boitata` | Virtual instance of the main camera |
| `RearTeleVirtual` | 6 | `taotie-tele` | Virtual instance of the telephoto |
| `Front` | 7 | `taotie-front` | Front |
| `FrontVirtual` | 8 | `taotie-front` | Virtual instance of the front camera |
| `RearWideVirtual` | 9 | `taotie-uw` | Virtual instance of the ultrawide |

### Rear logical camera modes (HAL properties, prefix `vendor.camera.debug.`)

The HAL checks these in order and takes the first one that is true. `hexa` defaults to true when unset and the others default to false, so `hexa` must be set to `false` before a later mode can apply.

| Order | Property | Result with a failed ultrawide |
|---|---|---|
| 1 | `expose_hexa_logical_rear_cam_only` (default) | Six members including the ultrawide → rear camera gone |
| 2 | `expose_penta_logical_rear_cam_only=true` | Still includes the ultrawide → rear camera gone |
| 3 | `expose_quad_logical_rear_cam_only=true` | Still includes the ultrawide → rear camera gone |
| 4 | `expose_triple_logical_rear_cam_only=true` | Still includes the ultrawide → rear camera gone |
| 5 | `enable_ultrawide_logical_rear_cam=true` | Not tested (the name suggests it includes the ultrawide) |
| 6 | `expose_boitata_virtual_logical_rear_cam=true` | Members `[2, 5]`, main sensor only. The rear camera appears, but Pixel Camera makes the HAL abort |
| 7 | **`expose_logical_rear_cam_only=true`** | **Members `[2, 4]`, main + telephoto. Used by this module** |
| — | `hexa=false` with nothing else set | The HAL crash-loops and even the front camera is gone. **Do not do this** |

The exact members of modes 2–4 were not determined, only that they are unusable with a failed ultrawide.

### Exposing physical cameras on their own (HAL properties, prefix `vendor.camera.debug.`)

Independent of the modes above and can be combined with them.

| Property | Effect |
|---|---|
| `expose_physical_rear_virtual_cam=true` | The main camera appears as a standalone rear camera, public ID 5, with flash |
| `expose_physical_rear_tele_virtual_cam=true` | The telephoto appears as a standalone rear camera, public ID 6, with flash |
| `expose_physical_rear_wide_virtual_cam` | Same switch for the ultrawide, not tested |
| `expose_physical_front_virtual_cam` | Same switch for the front camera, not tested |
| `expose_logical_front_cam` | Front logical camera switch, not tested |

With only the first two set and the logical mode unchanged, the system has three cameras (1, 5, 6) and no ID 0. Pixel Camera crashes on launch in that layout (`No supported output sizes found!!`), so this module does not use it.

### Pixel Camera internal flags

Pixel Camera's internal flags can be overridden by a system property of the same name, read once when the app process starts. All flag names, per-device defaults and value rules are in [docs/GCAM_FLAGS.md](docs/GCAM_FLAGS.md).

| Property | Value used | What it does | Without it |
|---|---|---|---|
| `camera.p20_lens_setup` | `0` | The app sorts lenses by focal length into widest / middle / narrowest. When true the main camera is the middle one, or the narrowest if there is no middle; when false it is the widest. | With two lenses left it takes the telephoto for the main camera and asks it for RAW12 output → crash with `No supported output sizes found!!` |
| `camera.falcon_enabled` | `0` | Turns off face-deblur fusion (needs RAW from main + ultrawide) | The fusion module cannot get the ultrawide stream → null pointer crash |

### Parameters that did not help or made it worse

| Property | Value tried | Result |
|---|---|---|
| `vendor.camera.debug.enable_ultrawide_logical_rear_cam` | `false` (alone) | No change; `hexa` takes precedence |
| `vendor.camera.peripheral_status_probe_enabled` | `false` | Skips the peripheral probe, but the failed power-up alone marks the ultrawide as absent; the rear camera is still gone |
| `vendor.camera.debug.multicam.enable_toggle_zoom` | `false` | Meant to avoid the crash on tapping a zoom button. No effect: the crash is not about the button, it happens whenever the telephoto takes over |
| `vendor.camera.debug.multicam.lead_cam` | `Rear` | Meant to lock the lead camera to main. The property is read, but only cameras that take part in field-of-view transitions can be locked, and the main camera is not one of them here |
| `vendor.camera.debug.tele_transition_zoom_ratio` | `40` | Meant to keep the telephoto from ever taking over. Worse: the telephoto may be chosen as lead right at session start, and it still crashes |

### Untested properties that may be relevant

`vendor.camera.debug.ftr_params.*`, `vendor.camera.debug.multicam.dynamic_lock_cam_enabled`, `vendor.camera.debug.multicam.follower_cam`, `vendor.camera.debug.st_force_cameras`, and on the Pixel Camera side `camera.tele_lens`, `camera.manual_max_tele_zoom`, `camera.manual_max_wide_zoom`. A starting point for anyone who wants to fix the high-zoom crash.

## Another device?

The HAL properties and camera IDs on this page were verified on the Pixel 10 Pro only. On another Pixel with the same "one dead lens, whole rear camera gone" problem the approach is the same but the parameters have to be found again:

1. Use the commands below to see which lens is `Not present` and what the logical camera's members are.
2. List the `expose_*` style properties in your own HAL and test which combination leaves out the dead lens. Steps are in [docs/METHODOLOGY.md](docs/METHODOLOGY.md).
3. For Pixel Camera, look at your device's column in [docs/GCAM_FLAGS.md](docs/GCAM_FLAGS.md). `camera.p20_lens_setup` is on by default on every device from Pixel 6 to Pixel 10, and `camera.falcon_enabled` on all of them except the Pixel 6a, so both will most likely need to be turned off when the ultrawide is missing. Find any other feature that depends on the ultrawide from the crash stack.

The Pixel Camera tables come from the universal APK and apply to every device. The HAL property list ([docs/data/hal-props-blazer.txt](docs/data/hal-props-blazer.txt)) comes from the Pixel 10 Pro only and is a reference at best for other devices.

## Diagnostic commands

```sh
# number of cameras, presence of each physical camera
adb shell dumpsys media.camera | grep -E "Number of camera devices|maps to|hal id"

# members of the logical cameras
adb shell dumpsys media.camera | grep -A1 "logicalMultiCamera.physicalIds"

# the HAL's decision at startup (root)
adb shell su -c 'logcat -d --pid=$(pidof android.hardware.camera.provider@2.7-service-google)' \
  | grep -E "Powering up|Probing device|not present|device status"

# why the HAL crashed (root)
adb shell su -c 'grep -h "^Abort message" /data/tombstones/tombstone_??'

# every debug property the HAL knows (root)
adb shell su -c 'strings /apex/com.google.pixel.camera.hal/lib64/liblyric_hwl.so' \
  | grep -E "^(persist\.)?vendor\.camera\."
```

## Risks

- The module only sets system properties and replaces no file. The worst case is a camera HAL crash and restart; booting is not affected.
- These are undocumented debug switches and may stop working after a system update.
- This works around a hardware fault; it does not repair it. Getting the cable or module fixed is still the real solution.
- Use at your own risk.

## License

MIT
