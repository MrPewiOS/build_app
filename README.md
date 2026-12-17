# iOS Package Builder（单文件网页工具）

一个**纯前端、零依赖、单文件**的 iOS 打包工作台：`deb / dylib / ipa / tipa` 四种产物的构建、解析、改写与体检，全部在浏览器本地完成，**不上传任何文件**。

- 产物文件：`/user/workspace/iOS-Package-Builder.html`（双击即用，离线可用）
- 源码：`src/core.js`（二进制引擎）、`src/ui.js`（界面）、`src/index.template.html`（模板）
- 构建：`python3 build.py`（把 core/ui 内联进模板，输出 `dist/index.html` 与根目录单文件）

## 功能

### ① deb
- 完整填写 control 字段（Package/Name/Version/Architecture/Maintainer/Section/Depends/Homepage/Description…），多行 Description 自动折行。
- rootless 开关：iPhone XS 及以上 / iOS 15+ 自动给载荷加 `var/jb` 前缀。
- 载荷文件拖放/选择，安装路径可逐行编辑，dylib 自动落到 `Library/MobileSubstrate/DynamicLibraries/`。
- 维护脚本 preinst/postinst/prerm/postrm（自动 0755）。
- 输出标准 `ar + control.tar.gz + data.tar.gz` 结构，`dpkg-deb -I/-c/-x` 可直接校验。
- 一键把 DYLIB 页的二进制 + 自动生成的 MobileSubstrate 过滤器 plist 加入载荷。

### ② dylib（Mach-O 工作台）
- 解析 arm64/arm64e/armv7/x86_64、fat（universal）二进制：filetype、平台/最低系统、install name、依赖列表、rpath、UUID、cryptid、embedded code signature（含 ad-hoc 判定与 entitlements）。
- 改写 `LC_ID_DYLIB`（等长或更短路径，原地覆盖）。
- 在 headerpad 里插入 `LC_LOAD_DYLIB` / `LC_LOAD_WEAK_DYLIB`（余量不足会明确报错并给出字节数）。
- fat 二进制按架构导出 thin slice。
- 生成 MobileSubstrate 过滤器 `.plist`。

### ③ ipa
- 从 `.app` 文件夹构建：自动定位 `.app`、读取 Info.plist 的 `CFBundleExecutable` 并把主程序设为 0755、补齐 `Payload/` 目录结构。
- 从现有 `.ipa` 重打包：结构体检、剔除 `__MACOSX`/`._` 残留、移除 PlugIns/Watch/AppClips。
- 注入 dylib：把文件放进 `Frameworks/` 并向主程序插入 `LC_LOAD_DYLIB`（要求未加密且有 headerpad）。

### ④ tipa（TrollStore）
- 体检：是否单 app、是否缺 Payload、是否 AppleDouble 残留、主程序是否有 embedded signature、是否 ad-hoc、cryptid、entitlements 关键项（`platform-application`、`skip-library-validation` 等）。
- 输出 `.tipa`（结构与 ipa 相同，TrollStore 靠后缀识别）。

## 关于签名（如实说明）
浏览器里**无法**执行 codesign/ldid。因此：
- 注入 `LC_LOAD_DYLIB` 或改写 Mach-O 后，二进制需要再用 ldid/codesign 重新签名才能被 iOS 加载；
- `.tipa` 能否被 TrollStore 安装取决于主程序自身签名状态，页面体检报告会明确给出结论，而不是假装签好了。

## 测试（全部真实执行过）
```bash
node --check src/core.js && node --check src/ui.js   # 语法
node test/core.test.mjs                              # 15 项：含 dpkg-deb/unzip/zipinfo/tar/ar/plutil 外部对拍
python3 test/uitest.py                               # 无头 Chromium 端到端：deb/dylib/ipa/tipa 全流程 + 页面自检
chromium --headless --no-sandbox --disable-gpu --virtual-time-budget=15000 \
  --dump-dom "file:///user/workspace/iOS-Package-Builder.html?selftest=1"   # 页面内置自检
```
外部校验工具链：`dpkg-deb`、`tar`、`ar`、`unzip`、`zipinfo`、`zip`、`file`、`radare2`、`python3 plistlib`。

## 浏览器兼容
需要 `CompressionStream/DecompressionStream`（Chrome 103+ / Safari 16.4+ / Firefox 113+）；读取 zip 的 deflate 条目在不支持 deflate-raw 的环境会自动回退到内置纯 JS inflate。
