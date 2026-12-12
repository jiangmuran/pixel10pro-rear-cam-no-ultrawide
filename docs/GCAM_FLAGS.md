# Pixel Camera internal flags, by device · Pixel 相机内部开关（按机型）

Source: Pixel Camera `11.3.038.1034874806.21` (`com.google.android.GoogleCamera`, `base.apk`), decompiled with jadx. The APK is universal, so one copy contains the defaults for every supported Pixel.

数据来源：Pixel 相机 `11.3.038.1034874806.21` 的 `base.apk`，用 jadx 反编译。这个 APK 是通用包，一份里包含所有受支持 Pixel 的默认值。

How these tables were produced: [METHODOLOGY.md](METHODOLOGY.md). 提取方法见 [METHODOLOGY.md](METHODOLOGY.md)。

## How to override a flag · 怎么覆盖一个开关

Every flag has a name such as `camera.p20_lens_setup`. At startup the app looks the name up as an **Android system property** before using its built-in default:

每个开关都有一个名字，例如 `camera.p20_lens_setup`。相机启动时会先把这个名字当作**系统属性**去读，读不到才用内置默认值：

```sh
su -c 'setprop camera.p20_lens_setup 0'      # set as root (this is how it was tested)
am force-stop com.google.android.GoogleCamera # flags are read once per process
```

- Lookup order: `<name>`, then `persist.<name>`. In the decompiled code the `persist.` fallback is skipped when SELinux is enforcing; only the plain name was tested here. 查找顺序是 `<name>`，然后 `persist.<name>`；从反编译代码看，SELinux 为 enforcing 时会跳过 `persist.` 这一步，本仓库只实测过不带前缀的写法。
- Booleans: `1 / true / t / on / yes / y` (case-insensitive) are true, anything else is false. 布尔值：`1 / true / t / on / yes / y`（不分大小写）为真，其余为假。
- Integers go through `Integer.decode`, so `0x10` works. 整数用 `Integer.decode` 解析，可以写 `0x10`。
- To make an override permanent, put it in a Magisk module's `system.prop`. 想长期生效就写进 Magisk 模块的 `system.prop`。

## Files · 文件

| File | Content | 内容 |
|---|---|---|
| [`data/gcam-flag-names.txt`](data/gcam-flag-names.txt) | All 1065 flag names found in the app | App 里找到的全部 1065 个开关名 |
| [`data/gcam-flags-by-device.csv`](data/gcam-flags-by-device.csv) | 460 flags that are set by a device config, one column per device family | 被机型配置设置过的 460 个开关，每个机型系列一列 |
| [`data/hal-props-blazer.txt`](data/hal-props-blazer.txt) | 1856 `vendor.camera.*` property names found in the Pixel 10 Pro camera HAL | Pixel 10 Pro 相机 HAL 里找到的 1856 个 `vendor.camera.*` 属性名 |

Reading the CSV · 读表说明:

- Empty cell: the device config does not set the flag, so the app-wide default applies (not extracted). 空格：该机型配置没有设置这个开关，用的是 App 全局默认值（未提取）。
- `(computed)`: the value is an expression, usually different between models of the same family (for example Pro vs non-Pro). `(computed)`：值是表达式，通常是同系列不同型号取值不同（如 Pro 与非 Pro）。
- `†`: set inside a conditional block, so it applies to only some models or conditions of that family. `†`：在条件分支里设置，只对该系列的部分型号或条件生效。
- Pixel 5a and older, and the Pixel Tablet, are configured by other code paths and are not in the CSV. Pixel 5a 及更早机型、Pixel Tablet 走的是别的代码路径，不在表里。

## Device families · 机型系列

The app picks one config function per device. Names in the first column are obfuscated and valid for this app version only.

App 按机型选择一个配置函数。第一列是混淆后的名字，只对这个版本有效。

| Config function | Devices | `camera.gouda.darwinn_product_class` |
|---|---|---|
| `fvt.by` | Pixel 6 (`oriole`), 6 Pro (`raven`), dev boards `slider` / `whitefin` | `P21` |
| `fvt.bF` | Pixel 6a (`bluejay`) | `P21` |
| `fvt.bE` | Pixel 7 (`panther`), 7 Pro (`cheetah`), dev board `cloudripper` | `P22` |
| `fvt.bz` | Pixel 7a (`lynx`) | `P22` |
| `fvt.bC` | Pixel Fold (`felix`) | `P22` |
| `kpl.a` | Pixel 8 (`shiba`), 8 Pro (`husky`) | `P23` |
| `fvt.bG` | Pixel 8a (`akita`) | `P23` |
| `fvt.bA` | Pixel 9 (`tokay`), 9 Pro (`caiman`), 9 Pro XL (`komodo`) | `P23` |
| `fvt.bD` | Pixel 9 Pro Fold (`comet`) | `P23` |
| `fvt.bv` | Pixel 9a (`tegu`) | `P23` |
| `hml.q` | Pixel 10 (`frankel`), 10 Pro (`blazer`), 10 Pro XL (`mustang`) | `P25` |
| `fvt.bx` | Pixel 10 Pro Fold (`rango`) | `P23` |
| `fvt.bw` | Pixel 10a (`stallion`) | (not set) |
| `fvt.bB` | `cubs`, `grizzly`, `kodiak` (not announced; codenames matched by hash only) | `P26` |

## Lens, zoom and multi-camera flags · 镜头、变焦、多摄相关开关

Subset of the CSV. `✓` true, `✗` false, `·` not set by the device config, `*` computed (model dependent), `†` conditional.

CSV 的子集。`✓` 真，`✗` 假，`·` 该机型配置未设置，`*` 表达式（随型号变化），`†` 条件分支。

| flag | 6 / 6 Pro | 6a | 7 / 7 Pro | 7a | Fold | 8 / 8 Pro | 8a | 9 / 9 Pro / XL | 9 Pro Fold | 9a | 10 / 10 Pro / XL | 10 Pro Fold | 10a | next-gen |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `camcorder.audio_zoom` | * | · | ✓ | · | ✓ | ✓ | · | ✓ | ✓ | · | ✓ | ✓ | · | ✓ |
| `camcorder.max_zoom` | * | · | * | · | * | * | · | * | * | · | * | * | · | * |
| `camcorder.max_zoom_30fps` | · | · | * | · | · | · | · | * | · | · | · | · | · | · |
| `camcorder.max_zoom_default` | * | · | * | · | * | * | · | * | * | · | * | * | · | * |
| `camcorder.stokes_uw` | · | · | ✓ | · | ✓ | ✓ | · | ✓ | ✓ | · | * | ✓ | · | * |
| `camera.ark_lens_selector_available` | * | · | * | · | ✓ | · | · | · | ✓ | · | · | ✓ | · | · |
| `camera.boba_binning_zoom_factor_16x9` | · | · | · | · | · | 0.626f | · | 0.626f | 0.626f | · | 0.626f | 0.626f | · | 0.626f |
| `camera.boba_binning_zoom_factor_4x3_3x4` | · | · | · | · | · | 0.81f | · | 0.81f | 0.81f | · | 0.81f | 0.81f | · | 0.81f |
| `camera.catshark_hires_zoom_in_threshold` | · | · | · | · | · | · | · | -1.75f | · | · | -1.75f | -1.75f | · | -1.75f |
| `camera.catshark_hires_zoom_out_threshold` | · | · | · | · | · | · | · | -1.65f | · | · | -1.65f | -1.65f | · | -1.65f |
| `camera.crawfish_use_wide_virtual` | · | · | · | · | · | · | · | · | · | · | * | · | · | * |
| `camera.cuttle.extended.threshold.hires` | · | · | · | · | · | -5.2f | · | · | · | · | · | · | · | · |
| `camera.cuttle.extended.uwz.RESTART` | · | · | · | · | · | * | · | * | · | · | * | ✓ | · | * |
| `camera.cuttle.extended.uwz.threshold` | · | · | · | · | · | -5.0f | · | · | · | · | · | · | · | · |
| `camera.cuttle.extended.uwz.threshold.hires` | · | · | · | · | · | -4.5f | · | · | · | · | · | · | · | · |
| `camera.cyclops.model.tpu` | · | · | · | · | · | · | · | cyclops_tpu.tflite.uncompressed | · | · | cyclops_tpu_p25.tflite.uncompressed | cyclops_tpu.tflite.uncompressed | · | cyclops_tpu_26.tflite.uncompressed |
| `camera.cyclops_enabled` | · | · | · | · | · | · | · | ✓ | · | · | ✓ | ✗ | · | ✓ |
| `camera.cyclops_use_tpu` | · | · | · | · | · | · | · | ✓ | · | · | ✓ | ✗ | · | ✓ |
| `camera.dualev.limitUltrawide` | ✓ | · | ✓ | ✓ | ✓ | * | ✓ | · | · | ✓ | · | · | ✓ | · |
| `camera.enable_boba_ark_lens` | · | · | · | · | · | · | · | · | · | · | * | · | · | * |
| `camera.enable_boba_jelly_lobster` | · | · | · | · | · | · | · | · | · | · | * | · | · | * |
| `camera.enable_ghostshark_tele` | · | · | · | · | · | · | · | · | · | · | · | · | · | * |
| `camera.enable_macro_focus_badging` | · | · | · | · | · | · | · | · | · | ✓ | * | · | ✓ | ✓ |
| `camera.falcon_enabled` | ✓ | · | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| `camera.falcon_power_hint` | ✓ | · | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| `camera.fast_zoom_duration_hint` | · | · | · | · | · | · | · | · | · | · | · | · | · | ✓ |
| `camera.front_lens_indicator` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| `camera.gouda.enable_lancet` | · | · | · | · | · | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| `camera.gouda.pdstereo_remosaic_model` | · | · | · | · | · | * | · | · | · | · | · | · | · | · |
| `camera.gouda.rear_pdlearned_remosaic_model` | · | · | · | · | · | * | · | · | · | · | · | · | · | · |
| `camera.gouda.single_physical` | · | · | · | · | · | · | · | · | ✓ | · | · | ✓ | ✓ | ✓ |
| `camera.gyrfalcon_enabled` | · | · | · | · | · | ✓ | · | ✓ | ✓ | · | ✓ | ✓ | · | ✓ |
| `camera.hal_tracker_hybrid_for_zoom` | · | · | · | · | · | · | · | ✓ | · | · | · | · | · | · |
| `camera.hawk_boost_big_option` | · | · | · | · | · | · | · | 0.5f | · | · | 0.5f | 0.5f | · | 0.5f |
| `camera.hawk_boost_mid_option` | · | · | · | · | · | -1.0f | · | -1.0f | · | · | -1.0f | -1.0f | · | -1.0f |
| `camera.hawk_enabled` | · | · | * | · | · | * | · | * | · | · | * | ✗ | · | * |
| `camera.hawk_flow_asset_name` | · | · | · | · | · | · | · | · | · | · | · | · | · | hawk_05_18_2023_pwcnet_v0-custom_op-p26.tflite.uncompressed |
| `camera.hawk_full_fov_enhancement` | · | · | · | · | · | * | · | * | · | · | * | ✗ | · | * |
| `camera.hawk_luma_secondary_enabled` | · | · | · | · | · | * | · | * | · | · | * | ✗ | · | * |
| `camera.hawk_out_threshold` | · | · | · | · | · | · | · | * | · | · | * | · | · | 5.0f |
| `camera.hawk_supported_modes` | · | · | · | · | · | * | · | * | · | · | * | * | · | * |
| `camera.hawk_throttled_tele_frames_enabled` | · | · | · | · | · | * | · | * | · | · | * | ✗ | · | * |
| `camera.hawk_tpu_enabled` | · | · | · | · | · | * | · | * | · | · | * | ✗ | · | * |
| `camera.hawk_tpu_full_fov_asset_name` | · | · | · | · | · | hawk_full_fov_custom-op-p23.tflite.uncompressed | · | hawk_full_fov_custom-op-p23.tflite.uncompressed | · | · | hawk_full_fov_custom-op-p25.tflite.uncompressed | · | · | hawk_full_fov_custom-op-2.tflite.uncompressed |
| `camera.hawk_trim` | · | · | · | · | · | * | · | * | · | · | * | ✗ | · | * |
| `camera.kepler_lazy_init` | · | · | · | · | · | · | · | · | · | · | · | · | · | ✓ |
| `camera.kepler_min_zoom_allowed_on_tele` | · | · | · | · | · | · | · | · | · | · | * | · | · | * |
| `camera.kepler_v1_enabled` | · | · | · | · | · | · | · | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| `camera.kepler_v2_model_asset_name` | · | · | · | · | · | · | · | kepler_v2/p24 | kepler_v2/p24 | kepler_v2/p24 | kepler_v2/p25 | kepler_v2/p25 | kepler_v2/p24 | · |
| `camera.kepler_v3_model_asset_name` | · | · | · | · | · | · | · | · | · | · | · | · | · | kepler_v3/p26 |
| `camera.lancet_dsp_enabled` | · | · | ✓ | · | · | ✓ | ✓ | ✓ | · | ✓ | ✓ | ✓ | ✓ | ✓ |
| `camera.lancet_enabled` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| `camera.lancet_min_zoom_allowed_on_tele` | · | · | · | · | · | · | · | · | · | · | * | · | · | * |
| `camera.lancet_model_asset_name` | lancet-p21.tflite.uncompressed | lancet-p21.tflite.uncompressed | lancet-p22.tflite.uncompressed | lancet-p22.tflite.uncompressed | lancet-p22.tflite.uncompressed | lancet_alpha_v2-p23.tflite.uncompressed | lancet_alpha_v2-p23.tflite.uncompressed | lancet_alpha_v2-p24.tflite.uncompressed | lancet_alpha_v2-p24.tflite.uncompressed | lancet_alpha_v2-p24.tflite.uncompressed | lancet_alpha_v2-p25.tflite.uncompressed | lancet_alpha_v2-p25.tflite.uncompressed | lancet_alpha_v2-p24.tflite.uncompressed | lancet_alpha_v2-p26.tflite.uncompressed |
| `camera.leopard_rcam_min_zoom` | · | · | · | · | · | * | · | · | · | · | · | · | · | · |
| `camera.lobster.abort_captures` | · | · | · | · | · | ✗ | · | · | · | · | · | · | · | · |
| `camera.lobster.cuttle_extended_tripod_dropped_frame` | · | · | · | · | · | · | · | ✓ | · | · | · | · | · | · |
| `camera.lobster.cuttlefish_enabled` | · | · | · | · | · | * | · | * | · | · | * | · | · | * |
| `camera.lobster.enabled` | · | · | · | · | · | * | · | * | · | · | * | · | · | * |
| `camera.lobster.fast_af` | · | · | · | · | · | · | · | * | · | · | * | · | · | * |
| `camera.lobster.ismsm_override` | · | · | · | · | · | · | · | · | · | · | · | · | · | ✓ |
| `camera.lobster.leading_short_exposure_psl` | · | · | · | · | · | · | · | · | · | · | * | · | · | * |
| `camera.lobster.mrir` | · | · | · | · | · | · | · | · | · | · | * | · | · | ✓ |
| `camera.lobster.precapture_regular` | · | · | · | · | · | · | · | * | · | · | * | · | · | * |
| `camera.lobster.tracking` | · | · | · | · | · | · | · | · | · | · | * | · | · | * |
| `camera.lobster.uw_virtual` | · | · | · | · | · | · | · | * | · | · | * | · | · | * |
| `camera.lobster.wide_virtual` | · | · | · | · | · | · | · | * | · | · | ✗ | · | · | ✗ |
| `camera.lobster.zsl_delay_merge` | · | · | · | · | · | · | · | · | · | · | * | · | · | * |
| `camera.lobster.zsl_wide` | · | · | · | · | · | · | · | · | · | · | * | · | · | * |
| `camera.lobster_cuttle_upsample` | · | · | · | · | · | · | · | · | · | · | · | · | · | * |
| `camera.mafdet_wide_enabled` | · | · | · | · | · | · | · | · | · | · | · | · | · | * |
| `camera.manual_max_tele_zoom` | 20.0f | · | 30.0f | · | * | 30.0f | · | · | * | · | · | * | · | · |
| `camera.manual_max_ultrawide_zoom` | * | · | · | · | · | * | · | · | · | · | · | · | · | · |
| `camera.manual_max_wide_zoom` | · | · | * | · | * | * | · | · | · | · | · | · | · | · |
| `camera.manual_min_tele_zoom` | * | · | * | · | * | * | · | · | · | · | · | · | · | · |
| `camera.manual_min_ultrawide_zoom` | 0.7f | · | 0.5f | · | 0.6f | * | · | · | · | · | · | · | · | · |
| `camera.manual_min_wide_zoom` | * | · | * | · | * | * | · | · | · | · | · | · | · | · |
| `camera.mv_trigger_low_zoom` | · | · | ✓ | · | · | ✓ | · | ✓ | · | · | ✓ | ✓ | · | ✓ |
| `camera.nighthawk_linear_enabled` | · | · | · | · | · | · | · | · | · | · | · | · | · | ✓ |
| `camera.nighthawk_nonlinear_enabled` | · | · | · | · | · | · | · | · | · | · | · | · | · | ✓ |
| `camera.p20_lens_setup` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| `camera.panda_zooming` | · | · | · | · | · | ✓ | ✓ | ✓ | · | ✓ | ✓ | · | ✓ | ✓ |
| `camera.roshi_wide` | · | · | · | · | · | · | · | · | · | · | * | · | · | * |
| `camera.serengeti_zoom` | · | · | · | · | · | * | * | · | * | · | · | · | · | · |
| `camera.starfish_front_available_physical_camera` | · | · | · | · | ✓ | · | · | · | ✓ | · | · | ✓ | · | · |
| `camera.support_active_tracking_in_uw_macro` | · | · | · | · | · | · | · | · | · | · | * | ✓ | · | * |
| `camera.taxi_max_zoom_for_lobster` | · | · | · | · | · | * | · | · | · | · | · | · | · | · |
| `camera.tele_lens` | * | · | * | · | ✓ | * | · | * | ✓ | · | * | ✓ | · | ✓ |
| `camera.ultra_tele_zoom_ratio_facing_back` | 4.3f | · | · | 5.0f | · | · | 5.0f | · | 5.0f | 5.0f | · | 5.0f | 5.0f | · |
| `camera.ultra_wide_zoom_ratio_facing_back` | · | 0.600913f | * | 0.530602f | 0.661693f | * | 0.530602f | 0.507838f | 0.505887f | 0.550078f | 0.507838f | 0.505887f | 0.550078f | · |
| `camera.uw_binning_supported` | · | ✗ | · | · | · | · | · | · | ✗ | · | ✓ | ✗ | · | ✓ |
| `camera.video_zoom_hint` | · | · | · | · | · | · | · | · | · | · | · | · | · | ✓ |
| `camera.zoom_decimal_point_threshold` | * | 7.0f | * | 8.0f | 8.0f | * | 8.0f | * | 8.0f | 8.0f | * | 8.0f | 8.0f | · |
| `camera.zoom_ultra_wide_round_down` | · | · | * | ✓ | ✓ | * | ✓ | * | ✓ | ✓ | * | ✓ | ✓ | · |
| `gcam.lobster.clamp_min_exposure_time` | · | · | · | · | · | ✗ | · | ✗ | · | · | · | · | · | · |
| `use_physical_raw` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| `zoom_min_override_enabled` | · | · | ✗ | · | ✗ | ✗ | · | ✗ | ✗ | · | * | ✗ | · | * |

### Flags used by this project · 本项目用到的开关

| Flag | Default on every family above | What it does | 作用 |
|---|---|---|---|
| `camera.p20_lens_setup` | true | The app sorts a logical camera's physical lenses by focal length into widest / middle / narrowest. When true, the main camera is the middle one, or the narrowest if there are only two (the layout since Pixel 5: ultrawide + wide). When false, the main camera is the widest. | App 按焦距把逻辑摄像头里的镜头分为最宽 / 中间 / 最窄。为真时主摄取"中间"，只有两颗时取"最窄"（Pixel 5 起的布局：超广角 + 广角）；为假时主摄取"最宽"。 |
| `camera.falcon_enabled` | true (not set on 6a) | Face-deblur fusion that needs RAW streams from both the main and the ultrawide camera. | 人脸去模糊融合，需要主摄和超广角两路 RAW。 |
| `use_physical_raw` | true | Second condition for the fusion above; not changed by this project. | 上面那个融合的另一个前提条件，本项目没有改它。 |

## Device identification · 机型识别

Pixel Camera does not contain device codenames. It hashes `Build.DEVICE` and `Build.MANUFACTURER` with a fixed salt (SHA-256 over the upper-cased UTF-16LE string, first 8 bytes read as a little-endian signed 64-bit integer) and compares the result with constants. A second hash also includes `Build.HARDWARE`. [`tools/gcam_device_hash.py`](../tools/gcam_device_hash.py) matches the constants against a list of known codenames.

Pixel 相机里没有机型代号的明文。它把 `Build.DEVICE` 和 `Build.MANUFACTURER` 加固定盐后做哈希（大写、UTF-16LE、SHA-256，取前 8 字节按小端有符号 64 位整数），再和常量比较；另有一组哈希还带上 `Build.HARDWARE`。[`tools/gcam_device_hash.py`](../tools/gcam_device_hash.py) 用已知代号列表去撞这些常量。

52 of 70 constants were matched. Names marked "unreleased" or "unknown" are dictionary hits only and have not been confirmed against a real device.

70 个常量里对上了 52 个。标着 unreleased / unknown 的只是字典命中，没有在真机上确认过。

| field | hash (first 8 bytes of SHA-256, LE, signed) | codename | device |
|---|---|---|---|
| `Y` | `8476275058780644385` | `slider` | (Pixel 6 dev board) |
| `Z` | `-1152407906810979636` | `whitefin` | (Pixel 6 dev board) |
| `q` | `-1047407971738119953` | `cloudripper` | (Pixel 7 dev board) |
| `aa` | `-2846298906185802293` | `tangor` | (Pixel Tablet variant) |
| `ad` | `-2336920489430415671` | `eos` | (unknown) |
| `ae` | `8596668348865534343` | `aurora` | (unknown) |
| `i` | `1128693008105137506` | `needlefish` | (unreleased, Pixel 4 era) |
| `o` | `-1280572264377593363` | `pipit` | (unreleased, Pixel 6 era) |
| `I` | `-4794605107090586198` | `cubs` | (unreleased, next generation) |
| `J` | `6216485049319374687` | `kodiak` | (unreleased, next generation) |
| `K` | `-764175103016223108` | `grizzly` | (unreleased, next generation) |
| `M` | `-7983734291186032592` | `hammerhead` | Nexus 5 |
| `N` | `-581109009164414440` | `bullhead` | Nexus 5X |
| `O` | `-4666976373999463993` | `shamu` | Nexus 6 |
| `P` | `8668087955081141264` | `angler` | Nexus 6P |
| `Q` | `-2398083415379664855` | `flounder` | Nexus 9 |
| `d` | `2353878190013225779` | `sailfish` | Pixel |
| `D` | `-1327620726597895569` | `frankel` | Pixel 10 |
| `F` | `6711030153786009696` | `blazer` | Pixel 10 Pro |
| `G` | `-108965144777878060` | `rango` | Pixel 10 Pro Fold |
| `E` | `1654406025704590690` | `mustang` | Pixel 10 Pro XL |
| `H` | `-4509035945357187479` | `stallion` | Pixel 10a |
| `e` | `1998349393618216766` | `walleye` | Pixel 2 |
| `f` | `-3048193804805810922` | `taimen` | Pixel 2 XL |
| `U` | `7819589124620182093` | `blueline` | Pixel 3 |
| `T` | `-1134170917312626182` | `crosshatch` | Pixel 3 XL |
| `W` | `-6540513541338685385` | `sargo` | Pixel 3a |
| `V` | `1863053326329578117` | `bonito` | Pixel 3a XL |
| `h` | `4736388726057620427` | `flame` | Pixel 4 |
| `g` | `8020350475331722164` | `coral` | Pixel 4 XL |
| `X` | `8617630140713188829` | `sunfish` | Pixel 4a |
| `k` | `-6176613516764112573` | `bramble` | Pixel 4a 5G |
| `j` | `-2165063365505996463` | `redfin` | Pixel 5 |
| `l` | `-5619725207126906835` | `barbet` | Pixel 5a |
| `m` | `4003097551557419468` | `oriole` | Pixel 6 |
| `n` | `-3704938238089310216` | `raven` | Pixel 6 Pro |
| `p` | `-381037733589485599` | `bluejay` | Pixel 6a |
| `s` | `-8315270892160693163` | `panther` | Pixel 7 |
| `r` | `-8855284661636827676` | `cheetah` | Pixel 7 Pro |
| `t` | `8742890211663261537` | `lynx` | Pixel 7a |
| `v` | `-7689325198775259129` | `shiba` | Pixel 8 |
| `w` | `523122668435921514` | `husky` | Pixel 8 Pro |
| `x` | `431255487411657830` | `akita` | Pixel 8a |
| `A` | `4170861815979786498` | `tokay` | Pixel 9 |
| `z` | `-2232617303854396113` | `caiman` | Pixel 9 Pro |
| `B` | `-6292427525077219593` | `comet` | Pixel 9 Pro Fold |
| `y` | `-3413669084386384083` | `komodo` | Pixel 9 Pro XL |
| `C` | `7410031657857767569` | `tegu` | Pixel 9a |
| `S` | `-1181909560337748989` | `dragon` | Pixel C |
| `u` | `6662093836018699494` | `felix` | Pixel Fold |
| `ab` | `-7371889686577558909` | `tangorpro` | Pixel Tablet |
| `c` | `5177423953723387160` | `marlin` | Pixel XL |
| `a` | `-8977428044353436645` | `?` | unresolved |
| `R` | `1938362633813361533` | `?` | unresolved |
| `L` | `7156748711473600912` | `?` | unresolved |
| `ac` | `-1382335652420774941` | `?` | unresolved |
| `b` | `-5238078545268050332` | `?` | unresolved |
| `b` | `-6484838752004453339` | `?` | unresolved |
| `af` | `1023628278078225909` | `?` | unresolved (DEVICE+MANUFACTURER+HARDWARE hash) |
| `ag` | `-2627109138927994667` | `?` | unresolved (DEVICE+MANUFACTURER+HARDWARE hash) |
| `ah` | `5548592425810758430` | `?` | unresolved (DEVICE+MANUFACTURER+HARDWARE hash) |
| `ai` | `-6275142522872619409` | `?` | unresolved (DEVICE+MANUFACTURER+HARDWARE hash) |
| `aj` | `-3079710105790338973` | `?` | unresolved (DEVICE+MANUFACTURER+HARDWARE hash) |
| `ak` | `-5626993677870195627` | `?` | unresolved (DEVICE+MANUFACTURER+HARDWARE hash) |
| `al` | `-7260668319799640484` | `?` | unresolved (DEVICE+MANUFACTURER+HARDWARE hash) |
| `am` | `-6267093707715141749` | `?` | unresolved (DEVICE+MANUFACTURER+HARDWARE hash) |
| `an` | `2378386369230322989` | `?` | unresolved (DEVICE+MANUFACTURER+HARDWARE hash) |
| `ao` | `5168187218114920087` | `?` | unresolved (DEVICE+MANUFACTURER+HARDWARE hash) |
| `ap` | `2705197074048153271` | `?` | unresolved (DEVICE+MANUFACTURER+HARDWARE hash) |
| `aq` | `8097775814314482931` | `?` | unresolved (DEVICE+MANUFACTURER+HARDWARE hash) |
