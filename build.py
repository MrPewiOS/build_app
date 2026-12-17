import pathlib, sys, re

base = pathlib.Path(__file__).parent
tpl = (base / "src/index.template.html").read_text(encoding="utf-8")
core = (base / "src/core.js").read_text(encoding="utf-8")
ui = (base / "src/ui.js").read_text(encoding="utf-8")

# 避免模板中的闭合标签干扰
for name, code in (("core", core), ("ui", ui)):
    if "</script" in code.lower():
        sys.exit(f"{name}.js 含有 </script>，会截断内联脚本")

out = tpl.replace("{{{CORE}}}", core).replace("{{{UI}}}", ui)
if "{{{CORE}}}" in out or "{{{UI}}}" in out:
    sys.exit("模板占位符未替换成功")

target = base / "dist/index.html"
target.parent.mkdir(exist_ok=True)
target.write_text(out, encoding="utf-8")

# 同时输出工作区根目录的单文件，便于直接发送
root = pathlib.Path("/user/workspace/iOS-Package-Builder.html")
root.write_text(out, encoding="utf-8")
print(f"built: {target} ({target.stat().st_size} bytes)")
print(f"copy : {root} ({root.stat().st_size} bytes)")