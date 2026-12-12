# Pixel 10 Pro：超广角故障后恢复后置摄像头（Magisk 模块）

**中文** · [English](README_EN.md)

Pixel 10 Pro（`blazer`）的超广角摄像头一旦硬件失联（排线松动、模组损坏），**整个后置摄像头都会消失**：主摄、长焦明明是好的，也一起打不开，系统手电筒也跟着不可用。

这个仓库记录了原因、绕过方案和所有试过的参数，并提供一个只设置系统属性的 Magisk 模块：让后置摄像头以「主摄 + 长焦」的组合重新出现。

| 文档 | 内容 |
|---|---|
| 本页 | 现象、原因、解决方案、Pixel 10 Pro 的参数对照表 |
| [docs/GCAM_FLAGS.md](docs/GCAM_FLAGS.md) | Pixel 相机内部开关：怎么覆盖、Pixel 6 到 Pixel 10 各机型系列的默认值、机型识别表 |
| [docs/METHODOLOGY.md](docs/METHODOLOGY.md) | 这些参数是怎么找出来的，换机型或换版本时怎么重做一遍 |
| [docs/data/](docs/data) | 原始数据：1065 个相机开关名、按机型的默认值 CSV、1856 个 HAL 属性名 |
| [tools/](tools) | 分析用的四个脚本 |

## 适用范围

| 项目 | 验证时的值 |
|---|---|
| 机型 | Pixel 10 Pro（`blazer`，平台 `laguna`） |
| 系统 | Android 17，`CP3A.261005.005` |
| 相机 HAL | `com.google.pixel.camera.hal` APEX，versionCode `1915780552` |
| Pixel 相机 | `11.3.038.1034874806.21` |
| Root | Magisk 30.7（需要能在开机早期设置系统属性） |

其他 Pixel、其他系统版本没有验证过。属性名来自 HAL 二进制里的字符串，换版本后可能改名或失效。

## 现象

- 自带相机只能用前摄，切后摄报错或闪退；第三方 App 找不到后置摄像头。
- `dumpsys media.camera` 显示 `Number of camera devices: 1`，只有前摄（ID 1）。
- 系统手电筒不可用。
- 在这之前的几周里，相机 HAL 偶发崩溃，墓碑里是同一句话：

```
cam3_sensor node in top_graph_for_camera_RearMultiFov failed to Start:
UNAVAILABLE: RearWide power up failed, FAILED_PRECONDITION: TAOTIE_UW Power up ReadSensor id failed.
```

## 原因

1. 相机 HAL（Lyric）启动时给每颗镜头上电并读传感器 ID。超广角（传感器代号 `TAOTIE_UW`）读 ID 失败，I2C 返回 `-121`（无应答）。
2. HAL 把 `RearWide`（HAL ID 3）和 `RearWideVirtual`（HAL ID 9）标记为 `Not present`。
3. 后置摄像头对外只暴露一个逻辑摄像头 `RearMultiFov`（公开 ID 0），默认由 6 个成员组成，其中包含上面两个。只要有成员不在位，整个逻辑摄像头就被判为不可用：

```
Physical camera ID(RearWide) is not present
Physical camera ID(RearWideVirtual) is not present
Logical camera ID(RearMultiFov) has physical cameras that are not present
camera id(0), device status(0)
```

4. 主摄、长焦本身没有独立的公开 ID，所以也跟着消失。闪光灯挂在后置摄像头上，手电筒也就没了。

所以这是一个硬件故障被软件放大的问题：坏一颗，丢三颗。

### 怎么确认是同一个问题

```sh
adb shell dumpsys media.camera | grep -E "Number of camera devices|hal id"
```

如果看到 `RearWide hal id: 3, status: Not present`，而 `Rear` 和 `RearTele` 是 `Present`，就是这个问题。有 root 的话还可以看 `/data/vendor/camera/peripheral_probe_results/` 下的探测报告，里面会列出失败的器件（`sensor-taotie-uw` 等）。

## 解决方案

HAL 自带一组调试属性，可以改变后置逻辑摄像头的成员组合；在 user 版系统上同样生效。其中一种组合正好是「主摄 + 长焦」，不含超广角。再配合 Pixel 相机的两个内部开关，自带相机也能用。

模块只有一个 `system.prop`：

```properties
vendor.camera.debug.expose_hexa_logical_rear_cam_only=false
vendor.camera.debug.expose_logical_rear_cam_only=true
camera.p20_lens_setup=0
camera.falcon_enabled=0
```

Magisk 在 `post-fs-data` 阶段加载这些属性，早于相机 HAL 启动，所以后置摄像头从开机起就是 ID 0。

### 安装

1. 从 [Releases](../../releases) 下载 `rear_cam_no_uw-v1.0.zip`。
2. 在 Magisk 里「从本地安装」，重启。
3. 检查：自带相机能进后摄、第三方 App（如扫码）能用后摄、下拉快捷开关的手电筒能点亮。

### 不重启临时试用

```sh
su
setprop vendor.camera.debug.expose_hexa_logical_rear_cam_only false
setprop vendor.camera.debug.expose_logical_rear_cam_only true
setprop camera.p20_lens_setup 0
setprop camera.falcon_enabled 0
am force-stop com.google.android.GoogleCamera
stop vendor.camera-provider-2-7-google; start vendor.camera-provider-2-7-google
```

这些属性不持久，重启手机即还原。临时试用后如果手电筒不可用，见下面的[手电筒说明](#手电筒不可用)。

### 卸载

在 Magisk 里禁用或删除模块，重启即恢复原状。**超广角硬件修好之后必须删掉模块**，否则它会一直被屏蔽。

## 生效后的状态

| 项目 | 状态 |
|---|---|
| 后置摄像头（公开 ID 0） | 逻辑摄像头，成员为主摄（HAL ID 2）+ 长焦（HAL ID 4） |
| 变焦范围 | 1×–30×（HAL 上报值） |
| 闪光灯 / 手电筒 | 可用 |
| 超广角、0.5×、微距 | 不可用 |
| 第三方 App | 微信扫一扫实测正常 |
| Pixel 相机 | 能打开后摄并拍照，高倍变焦有问题，见下 |

## 已知问题

### Pixel 相机高倍变焦时 HAL 崩溃

主镜头从主摄切换到长焦的那一刻，HAL 会中止并自动重启，相机表现为卡死或闪退：

```
multicam_node.cc: new lead: camera: 4(RearTele) ...
raw_hash_map.h: Check failed: it != this->end()
```

崩溃点在 `multicam_fov_transition_resolver.cc`（视场切换状态机）里的一次哈希表查找。

- 光线充足时，大约 4.8× 以上触发（4.8× 是默认的长焦接管倍率）。
- 暗处或近距离时，3A 模块会投票阻止长焦接管（日志里的 `BlockTele ... zoom range [1, 8)`），触发点推迟到 8× 左右。
- 点 10× 按钮必然触发。

目前没有找到能绕过它的属性，下面的[试过但无效的参数](#试过但无效或更糟的参数)里列了试过的几种。**建议在 Pixel 相机里不要超过 4×。**

只在 Pixel 相机上确认过这个崩溃；第三方 App 高倍变焦是否同样触发没有测过。

### 手电筒不可用

SystemUI 的手电筒控制器只在第一次找到带闪光灯的后置摄像头时记住它的 ID，之后不再重查。如果后置摄像头的布局在 SystemUI 运行期间发生变化（比如临时试用了别的组合），它会一直拿着旧 ID，表现为手电筒灰掉：

```sh
adb shell dumpsys activity service com.android.systemui/.SystemUIService | grep -A3 "FlashlightController state"
# mCameraId=5  mTorchAvailable=false   ← 记住了一个已经不存在的 ID
```

重启 SystemUI 或重启手机即可。用模块开机生效时不会出现这个问题。

### 其他

- 人脸去模糊（Falcon）被关闭，因为它需要主摄和超广角同时出 RAW。
- 人像、夜景、视频等模式没有逐个测试。
- 临时切换属性后，Pixel 相机头一两次打开后摄时 HAL 可能崩溃一次再恢复；开机生效时是否还有没有验证。

## 参数对照表

### 摄像头 ID

| 名称 | HAL ID | 传感器代号 | 说明 |
|---|---|---|---|
| `RearMultiFov` | 0（公开） | — | 后置逻辑摄像头 |
| `FrontMultiFov` | 1（公开） | — | 前置逻辑摄像头，成员 `[8, 7]` |
| `Rear` | 2 | `boitata` | 后置主摄 |
| `RearWide` | 3 | `taotie-uw` | 后置超广角（本例中故障） |
| `RearTele` | 4 | `taotie-tele` | 后置长焦 |
| `RearVirtual` | 5 | `boitata` | 主摄的虚拟实例 |
| `RearTeleVirtual` | 6 | `taotie-tele` | 长焦的虚拟实例 |
| `Front` | 7 | `taotie-front` | 前摄 |
| `FrontVirtual` | 8 | `taotie-front` | 前摄的虚拟实例 |
| `RearWideVirtual` | 9 | `taotie-uw` | 超广角的虚拟实例 |

### 后置逻辑摄像头的组成模式（HAL 属性，前缀 `vendor.camera.debug.`）

HAL 按下表顺序依次判断，命中第一个为真的模式。`hexa` 未设置时默认为真，其余默认为假，所以要用后面的模式必须先把 `hexa` 设为 `false`。

| 顺序 | 属性 | 超广角故障时的结果 |
|---|---|---|
| 1 | `expose_hexa_logical_rear_cam_only`（默认） | 6 个成员，含超广角 → 后置摄像头消失 |
| 2 | `expose_penta_logical_rear_cam_only=true` | 仍含超广角 → 后置摄像头消失 |
| 3 | `expose_quad_logical_rear_cam_only=true` | 仍含超广角 → 后置摄像头消失 |
| 4 | `expose_triple_logical_rear_cam_only=true` | 仍含超广角 → 后置摄像头消失 |
| 5 | `enable_ultrawide_logical_rear_cam=true` | 未测试（从名字看含超广角） |
| 6 | `expose_boitata_virtual_logical_rear_cam=true` | 成员 `[2, 5]`，仅主摄。后置摄像头出现，但 Pixel 相机会把 HAL 带崩 |
| 7 | **`expose_logical_rear_cam_only=true`** | **成员 `[2, 4]`，主摄 + 长焦。本方案采用** |
| — | 只设 `hexa=false`，其余都不设 | HAL 反复崩溃，连前摄也没有。**不要这样设** |

模式 2–4 的具体成员没有逐一确认，只确认了它们在超广角故障时同样不可用。

### 把物理摄像头单独暴露出来（HAL 属性，前缀 `vendor.camera.debug.`）

这组属性与上面的模式独立，可以叠加。

| 属性 | 效果 |
|---|---|
| `expose_physical_rear_virtual_cam=true` | 主摄作为独立的后置摄像头出现，公开 ID 5，带闪光灯 |
| `expose_physical_rear_tele_virtual_cam=true` | 长焦作为独立的后置摄像头出现，公开 ID 6，带闪光灯 |
| `expose_physical_rear_wide_virtual_cam` | 超广角的对应开关，未测试 |
| `expose_physical_front_virtual_cam` | 前摄的对应开关，未测试 |
| `expose_logical_front_cam` | 前置逻辑摄像头开关，未测试 |

只开前两项、不改逻辑摄像头模式时，系统里有 3 个摄像头（1、5、6），没有 ID 0。Pixel 相机在这种布局下启动即闪退（`No supported output sizes found!!`），所以本方案没有采用。

### Pixel 相机内部开关

Pixel 相机的内部开关可以用同名系统属性覆盖，相机进程启动时读取一次。全部开关名、各机型默认值和取值规则见 [docs/GCAM_FLAGS.md](docs/GCAM_FLAGS.md)。

| 属性 | 本方案的值 | 作用 | 不设的后果 |
|---|---|---|---|
| `camera.p20_lens_setup` | `0` | 相机按焦距把镜头分为最宽 / 中间 / 最窄。为真时把"中间"当主摄，没有中间就用"最窄"；为假时把"最宽"当主摄。 | 只剩两颗镜头时把长焦当成主摄，向它要 RAW12 输出 → `No supported output sizes found!!` 闪退 |
| `camera.falcon_enabled` | `0` | 关闭人脸去模糊融合（需要主摄 + 超广角两路 RAW） | 构造融合模块时取不到超广角流 → 空指针闪退 |

### 试过但无效或更糟的参数

| 属性 | 试的值 | 结果 |
|---|---|---|
| `vendor.camera.debug.enable_ultrawide_logical_rear_cam` | `false`（单独设） | 无变化，`hexa` 优先 |
| `vendor.camera.peripheral_status_probe_enabled` | `false` | 跳过了外设探测，但上电失败本身就足以判定超广角不在位，后置摄像头仍然消失 |
| `vendor.camera.debug.multicam.enable_toggle_zoom` | `false` | 想避开点按变焦的崩溃，无效：崩溃与按钮无关，只要长焦接管就崩 |
| `vendor.camera.debug.multicam.lead_cam` | `Rear` | 想把主镜头锁在主摄上。属性被读到，但只有"参与视场切换"的镜头才能被锁，主摄不在其中，未生效 |
| `vendor.camera.debug.tele_transition_zoom_ratio` | `40` | 想让长焦永不接管。结果更糟：会话一开始就可能选长焦当主镜头，照样崩 |

### 没有试过、可能相关的属性

`vendor.camera.debug.ftr_params.*`、`vendor.camera.debug.multicam.dynamic_lock_cam_enabled`、`vendor.camera.debug.multicam.follower_cam`、`vendor.camera.debug.st_force_cameras`，以及 Pixel 相机一侧的 `camera.tele_lens`、`camera.manual_max_tele_zoom`、`camera.manual_max_wide_zoom`。如果有人想修高倍变焦的崩溃，可以从这里入手。

## 换一台机型怎么办

本页的 HAL 属性和摄像头 ID 只在 Pixel 10 Pro 上验证过。别的 Pixel 遇到「坏一颗镜头、整个后摄消失」时，思路相同但参数要重新找：

1. 用下面的命令确认是哪颗镜头 `Not present`、逻辑摄像头有哪些成员。
2. 在自己机器的 HAL 里列出 `expose_*` 一类的属性，逐个实测哪种组合不含坏掉的那颗。步骤见 [docs/METHODOLOGY.md](docs/METHODOLOGY.md)。
3. Pixel 相机一侧，查 [docs/GCAM_FLAGS.md](docs/GCAM_FLAGS.md) 里自己机型那一列。`camera.p20_lens_setup` 在 Pixel 6 到 Pixel 10 的所有机型上默认都是开的，`camera.falcon_enabled` 除 Pixel 6a 外也都是开的，缺超广角时大概率同样需要关掉；其余依赖超广角的功能按闪退堆栈逐个找。

Pixel 相机的开关表来自通用 APK，对各机型都适用；HAL 属性表（[docs/data/hal-props-blazer.txt](docs/data/hal-props-blazer.txt)）只来自 Pixel 10 Pro，其他机型仅供参考。

## 排查方法备忘

```sh
# 摄像头数量、各物理摄像头是否在位
adb shell dumpsys media.camera | grep -E "Number of camera devices|maps to|hal id"

# 逻辑摄像头的成员
adb shell dumpsys media.camera | grep -A1 "logicalMultiCamera.physicalIds"

# HAL 启动日志里的判定过程（需要 root）
adb shell su -c 'logcat -d --pid=$(pidof android.hardware.camera.provider@2.7-service-google)' \
  | grep -E "Powering up|Probing device|not present|device status"

# HAL 崩溃原因（需要 root）
adb shell su -c 'grep -h "^Abort message" /data/tombstones/tombstone_??'

# 列出 HAL 支持的全部调试属性（需要 root）
adb shell su -c 'strings /apex/com.google.pixel.camera.hal/lib64/liblyric_hwl.so' \
  | grep -E "^(persist\.)?vendor\.camera\."
```

## 风险说明

- 模块只设置系统属性，不替换任何文件。最坏情况是相机 HAL 崩溃重启，不影响开机。
- 这些都是未公开的调试开关，系统更新后可能失效。
- 这是硬件故障的绕过方案，不是修复。排线或模组的问题仍然建议送修。
- 使用风险自负。

## License

MIT
