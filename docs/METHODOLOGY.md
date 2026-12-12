# How the parameters were found · 这些参数是怎么找出来的

[English](#english) · [中文](#中文)

Nothing here needs special tooling: `adb`, root on the phone, `strings`, `objdump` for AArch64 (binutils), [jadx](https://github.com/skylot/jadx), and the four small Python scripts in [`tools/`](../tools). No file on the phone is modified during the analysis.

---

## English

### 1. Confirm what the camera stack sees

```sh
adb shell dumpsys media.camera | grep -E "Number of camera devices|maps to|hal id"
```

The provider section of the dump prints a status line per physical camera (`RearWide hal id: 3, status: Not present`). That one line told us the fault is a single lens while the public device list had lost the whole rear camera.

### 2. Read the HAL's own reasoning

The HAL logs its decision at startup. Filter logcat by the provider's pid (root is needed to read another process's log lines on user builds):

```sh
adb shell su -c 'logcat -d --pid=$(pidof android.hardware.camera.provider@2.7-service-google)' \
  | grep -E "Powering up|Probing device|not present|device status"
```

Past crashes are in `/data/tombstones/`; `grep -h "^Abort message"` over them shows whether the same component has failed before and since when.

### 3. List every property the HAL knows

Property names are plain strings in the HAL libraries. They live in the HAL's APEX and are readable with root:

```sh
adb shell su -c 'cd /apex/com.google.pixel.camera.hal; for f in lib64/*.so bin/hw/*; do strings -n 6 $f; done' \
  | grep -E "^(persist\.)?vendor\.camera\.[A-Za-z0-9_.]+$" | sort -u
```

On this build that gives 1856 names ([`data/hal-props-blazer.txt`](data/hal-props-blazer.txt)). Grepping them for `expose`, `logical`, `physical`, `multicam`, `probe` produced the short list of candidates.

Whether debug properties are honoured on a user build has to be tested; here they are. A quick proof is a property with a visible effect in the log, such as `vendor.camera.peripheral_status_probe_enabled=false` removing the `Probing device` lines.

### 4. Test one property at a time, without rebooting

`vendor.*` properties set with `setprop` are not persistent, so every experiment is undone by a reboot. The HAL reads them when it starts, so restart only the HAL:

```sh
su
setprop vendor.camera.debug.<name> <value>
am force-stop com.google.android.GoogleCamera
stop vendor.camera-provider-2-7-google; start vendor.camera-provider-2-7-google
sleep 10
dumpsys media.camera | grep -E "Number of camera devices|maps to"
dumpsys media.camera | grep -A1 "logicalMultiCamera.physicalIds"
```

To remove a property again use Magisk's `resetprop -d <name>`. Change one thing per run and record the device list and the logical camera's member IDs; that is how the mode table in the README was filled in.

### 5. When testing is ambiguous, read the code

Setting `enable_ultrawide_logical_rear_cam=false` alone changed nothing, which could mean "ignored" or "overridden". To find out, pull the library and look at the function that reads the property:

```sh
adb exec-out "su -c 'cat /apex/com.google.pixel.camera.hal/lib64/liblyric_hwl.so'" > liblyric_hwl.so
strings -t x liblyric_hwl.so | grep expose_hexa        # file offset of the string
python3 tools/adrp_xref.py liblyric_hwl.so 21eb0c=hexa 21ebe7=enable_uw   # code that references it
aarch64-linux-gnu-objdump -d --start-address=0x11a9040 --stop-address=0x11a9200 liblyric_hwl.so
```

The property getter returns a status and a value. Two instruction patterns give the default without understanding the rest of the function:

| Pattern after the call | Meaning |
|---|---|
| `cset w9, ne` + `orr w, w9, value` | true when the property is unset or true: **defaults to true** |
| `cset w9, eq` + `and w, w9, value` | true only when the property is set and true: **defaults to false** |

Reading the branches in order showed a chain (hexa, penta, quad, triple, …) in which the first true entry wins and `hexa` defaults to true. That explained the test result and showed that `hexa` must be turned off before any other mode can apply.

### 6. Locate a HAL crash from its backtrace

A tombstone gives program counters inside the stripped library. Source file names and log strings referenced near a pc identify the module:

```sh
adb shell su -c 'grep -m12 -E "^ +#[0-9]+ pc" /data/tombstones/tombstone_NN'
python3 tools/func_strings.py liblyric_hwl.so 7cac10 7cd000
# -> .../multicam_fov_transition_resolver.cc, "Failed to find next transition state for zoom_ratio: ", ...
```

Combine this with the last log lines before the abort (`new lead: camera: 4(RearTele)`) to know which event triggers it.

### 7. Pixel Camera: from a crash to a flag

```sh
adb shell pm path com.google.android.GoogleCamera      # base.apk is enough for the Java side
adb pull <path>/base.apk
jadx --no-res -d src base.apk
adb logcat -d -b crash                                  # the Java stack of the crash
```

Class names are obfuscated but the stack is exact. Each crash was traced the same way:

1. Open the top frames of the stack in the decompiled source.
2. Find the condition that led there. It is almost always a call such as `ksv.n(kqt.af)`: a lookup of an internal flag.
3. Open the flag's definition to get its name (`new kqi("camera.p20_lens_setup", …)`).
4. Set a system property with that name, force-stop the app, try again. A different crash means progress; repeat from step 1.

Two rounds were enough here: `camera.p20_lens_setup` (the app took the telephoto for the main camera and asked it for RAW12) and `camera.falcon_enabled` (a fusion module dereferenced the missing ultrawide stream).

The override mechanism itself was found by following the flag lookup: the config class asks a helper for the string value of the flag name through `android.os.SystemProperties` (by reflection) before it uses the built-in default.

### 8. Pixel Camera: defaults for every device

The class that owns the flag map calls one configuration function per device family, selected by boolean fields of a device-identity class. Those fields are comparisons of a hash with constants, so two more steps are needed:

- [`tools/gcam_device_hash.py`](../tools/gcam_device_hash.py) reproduces the hash and matches the constants against known codenames.
- [`tools/gcam_flags.py`](../tools/gcam_flags.py) collects every flag definition, then every `set(flag, value)` call inside each configuration function, and writes [`data/gcam-flags-by-device.csv`](data/gcam-flags-by-device.csv).

```sh
python3 tools/gcam_device_hash.py src/sources/defpackage/vop.java
python3 tools/gcam_flags.py src/sources/defpackage docs/data
```

For another app version the obfuscated names differ. To find them again: search the decompiled source for a known flag name to get the flag classes; search for `"SHA-256"` or the string `|` concatenated with `Build.DEVICE` to get the identity class; search for the product-class strings (`"P21"` … `"P25"`) to get the configuration functions; then edit the tables at the top of the two scripts.

### Limits of this method

- The HAL list comes from one device's HAL build. Other Pixels ship a different HAL binary with a different set of properties.
- A property existing in the binary does not mean it does something useful on a retail device; each one in the README tables is marked tested or untested.
- The per-device CSV records what the configuration functions set. It does not contain app-wide defaults, server-side (Phenotype) overrides, or the exact condition behind entries marked `†` or `(computed)`.

---

## 中文

### 1. 先确认相机栈看到了什么

```sh
adb shell dumpsys media.camera | grep -E "Number of camera devices|maps to|hal id"
```

输出里 provider 那一段会给每个物理摄像头打一行状态（`RearWide hal id: 3, status: Not present`）。就是这一行说明了坏的只是一颗镜头，而对外的设备列表却把整个后摄都丢了。

### 2. 看 HAL 自己怎么说

HAL 启动时会把判定过程打进日志。按 provider 的 pid 过滤 logcat（user 版系统上读别的进程的日志需要 root）：

```sh
adb shell su -c 'logcat -d --pid=$(pidof android.hardware.camera.provider@2.7-service-google)' \
  | grep -E "Powering up|Probing device|not present|device status"
```

历史崩溃在 `/data/tombstones/` 里，`grep -h "^Abort message"` 扫一遍就能看出同一个部件以前有没有出过问题、从什么时候开始。

### 3. 列出 HAL 认识的所有属性

属性名在 HAL 的库里是明文字符串。库在 HAL 的 APEX 里，有 root 就能读：

```sh
adb shell su -c 'cd /apex/com.google.pixel.camera.hal; for f in lib64/*.so bin/hw/*; do strings -n 6 $f; done' \
  | grep -E "^(persist\.)?vendor\.camera\.[A-Za-z0-9_.]+$" | sort -u
```

这个版本上能得到 1856 个名字（[`data/hal-props-blazer.txt`](data/hal-props-blazer.txt)）。再用 `expose`、`logical`、`physical`、`multicam`、`probe` 这些词过滤，就得到一小批候选。

user 版系统上调试属性是否生效要实测，这台机器上是生效的。验证办法是找一个在日志里有明显效果的属性，比如 `vendor.camera.peripheral_status_probe_enabled=false` 会让 `Probing device` 那几行消失。

### 4. 一次只改一个属性，不重启手机

用 `setprop` 设的 `vendor.*` 属性不持久，所以任何试验重启手机就撤销了。HAL 在启动时读属性，因此只需要重启 HAL：

```sh
su
setprop vendor.camera.debug.<name> <value>
am force-stop com.google.android.GoogleCamera
stop vendor.camera-provider-2-7-google; start vendor.camera-provider-2-7-google
sleep 10
dumpsys media.camera | grep -E "Number of camera devices|maps to"
dumpsys media.camera | grep -A1 "logicalMultiCamera.physicalIds"
```

删除属性用 Magisk 的 `resetprop -d <name>`。每次只改一处，记下设备列表和逻辑摄像头的成员 ID，README 里的模式对照表就是这样填出来的。

### 5. 实测说不清的时候，读代码

单独设 `enable_ultrawide_logical_rear_cam=false` 没有任何变化，这可能是"被忽略"，也可能是"被别的覆盖"。要分清，就把库拉下来看读这个属性的函数：

```sh
adb exec-out "su -c 'cat /apex/com.google.pixel.camera.hal/lib64/liblyric_hwl.so'" > liblyric_hwl.so
strings -t x liblyric_hwl.so | grep expose_hexa        # 字符串的文件偏移
python3 tools/adrp_xref.py liblyric_hwl.so 21eb0c=hexa 21ebe7=enable_uw   # 引用它的代码位置
aarch64-linux-gnu-objdump -d --start-address=0x11a9040 --stop-address=0x11a9200 liblyric_hwl.so
```

读属性的函数返回一个状态和一个值。不用看懂整个函数，两种指令模式就能看出默认值：

| 调用之后的指令 | 含义 |
|---|---|
| `cset w9, ne` + `orr w, w9, value` | 属性未设置或为真时为真：**默认真** |
| `cset w9, eq` + `and w, w9, value` | 属性已设置且为真时才为真：**默认假** |

按顺序读分支，能看出一条链（hexa、penta、quad、triple……），第一个为真的生效，而 `hexa` 默认为真。这就解释了实测结果，也说明要用别的模式必须先关掉 `hexa`。

### 6. 从回溯定位 HAL 崩溃

墓碑文件给出的是去符号库里的地址。看地址附近引用了哪些源文件名和日志字符串，就知道在哪个模块：

```sh
adb shell su -c 'grep -m12 -E "^ +#[0-9]+ pc" /data/tombstones/tombstone_NN'
python3 tools/func_strings.py liblyric_hwl.so 7cac10 7cd000
# -> .../multicam_fov_transition_resolver.cc, "Failed to find next transition state for zoom_ratio: ", ...
```

再结合中止前最后几行日志（`new lead: camera: 4(RearTele)`），就知道是什么事件触发的。

### 7. Pixel 相机：从一次闪退找到一个开关

```sh
adb shell pm path com.google.android.GoogleCamera      # Java 部分只需要 base.apk
adb pull <path>/base.apk
jadx --no-res -d src base.apk
adb logcat -d -b crash                                  # 闪退的 Java 堆栈
```

类名是混淆过的，但堆栈是准确的。每次闪退都按同样的步骤追：

1. 在反编译源码里打开堆栈最上面几帧。
2. 找到把执行带到这里的条件。它几乎总是 `ksv.n(kqt.af)` 这样的调用，也就是查一个内部开关。
3. 打开开关的定义拿到名字（`new kqi("camera.p20_lens_setup", …)`）。
4. 用这个名字设一个系统属性，强制停止相机再试。闪退点变了就是有进展，回到第 1 步。

这里两轮就够了：`camera.p20_lens_setup`（相机把长焦当成主摄，向它要 RAW12）和 `camera.falcon_enabled`（融合模块去取不存在的超广角流）。

覆盖机制本身是顺着开关的查询路径找到的：配置类在用内置默认值之前，会通过反射调用 `android.os.SystemProperties`，按开关名取字符串值。

### 8. Pixel 相机：所有机型的默认值

持有开关表的那个类按机型系列调用一个配置函数，选哪个由机型识别类里的布尔字段决定。这些字段是哈希值和常量的比较，所以还需要两步：

- [`tools/gcam_device_hash.py`](../tools/gcam_device_hash.py) 复现哈希算法，用已知代号去匹配常量。
- [`tools/gcam_flags.py`](../tools/gcam_flags.py) 收集所有开关定义，再收集每个配置函数里的 `set(开关, 值)` 调用，输出 [`data/gcam-flags-by-device.csv`](data/gcam-flags-by-device.csv)。

```sh
python3 tools/gcam_device_hash.py src/sources/defpackage/vop.java
python3 tools/gcam_flags.py src/sources/defpackage docs/data
```

换一个 App 版本，混淆名会变。重新定位的办法：在反编译源码里搜一个已知的开关名，找到开关定义类；搜 `"SHA-256"` 或者和 `Build.DEVICE` 拼接的 `|`，找到机型识别类；搜产品代号字符串（`"P21"` … `"P25"`），找到配置函数；然后改两个脚本开头的表。

### 这套方法的局限

- HAL 的属性表来自一台机器的 HAL。别的 Pixel 用的是另一份 HAL 二进制，属性集合不一样。
- 属性名存在于二进制里，不代表它在零售机上有用；README 表里每一项都标了测过还是没测过。
- 按机型的 CSV 记录的是配置函数里设置的值，不包含 App 全局默认值、服务器下发（Phenotype）的覆盖，也不包含 `†` 和 `(computed)` 背后的具体条件。
