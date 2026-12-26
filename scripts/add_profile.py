import json
import pathlib
import subprocess
import sys

kernel_path = sys.argv[1]
derive_script = sys.argv[2]
target_m_path = pathlib.Path(sys.argv[3])

raw_json = subprocess.check_output(
    [sys.executable, derive_script, kernel_path, "--machine", "iPhone14,5", "--build", "24A437"],
    text=True,
)
data = json.loads(raw_json)
addr = data["addresses"]

trace_counter = int(addr["trace_ring_counter"], 16)
scratch_base = f"0x{trace_counter - 0x3000:016x}"

# A15 (iPhone14,5) uses H14 ANE, matching the H12 legacy carrier geometry
entry = f"""    {{
        .identifier = "iphone14,5-24A437",
        .machine = "iPhone14,5",
        .build = "24A437",
        .capabilities = KRWCapabilityPersistentLifecycle,
        .staticKernelBase = {addr["static_kernel_base"]}ULL,
        .imageSize = {addr["image_size"]}ULL,
        .traceRingBase = {addr["trace_ring_base"]}ULL,
        .traceRingCounter = {addr["trace_ring_counter"]}ULL,
        .scratchBase = {scratch_base}ULL,
        .scratchSize = 0x3000ULL,
        .textExecBase = {addr["text_exec_base"]}ULL,
        .textExecProbeSize = {addr["text_exec_probe_size"]}ULL,
        .hostVMInfo64ControlBase = {addr["host_vm_info64_control_base"]}ULL,
        .hostVMInfo64DataBase = {addr["host_vm_info64_data_base"]}ULL,
        .hostVMInfo64Size = {addr["host_vm_info64_size"]},
        .readPostObjectLinkOffset = 0,
        .readSinkLowPlane = 235,
        .readSinkHighPlane = 236,
        .hwxCPUSubtype = 3,
        .readTemplate = "read_h12_template",
        .readTemplateSize = 65536,
        .readTemplateSHA256 =
            "d877368e572f5f2fb95f4a4597ad199b2cae84e4f7d574418e3272fc045bd20b",
        .writeTemplate = "write_max_template",
        .writeTemplateSize = 81920,
        .writeTemplateSHA256 =
            "e42142a4703dc6f575eda8ce3b3044a77a4b35b51b22a731455c3585d188e280",
        .writeLowPlane = 0,
        .writeHighPlane = 0,
        .exactBindVectorOffset = 0,
        .exactWriteTemplate = "write_exact6_template",
        .exactWriteTemplateSize = 81920,
        .exactWriteTemplateSHA256 =
            "8c176a4379c7c7ad30558ba5452c3f1f573f7b3bb430ddff48ae14a08cc8b636",
        .zeroTemplate = "zero_h12_template",
        .zeroTemplateSize = 65536,
        .zeroTemplateSHA256 =
            "f2bd0dbb4838a10763c8ba381cbedc551528b7c7dc40f285e0e1fd6e2fad16dc",
        .zeroMapCount = 1,
    }},
}};"""

content = target_m_path.read_text()
if '"iphone14,5-24A437"' in content:
    print("Profile already exists.")
    sys.exit(0)

marker = "\n};\n\nconst KRWTargetProfile *KRWTargetProfileFind"
assert marker in content, "Could not find end of kProfiles array"
updated = content.replace(marker, "\n" + entry + "\n\nconst KRWTargetProfile *KRWTargetProfileFind", 1)
target_m_path.write_text(updated)
print("Successfully injected iphone14,5-24A437 profile!")
