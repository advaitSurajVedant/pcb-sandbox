"""GPU check: does PyTorch's ROCm build run on this machine's GPU? (informational measurement)

--versions : print one JSON line with versions and relevant env; opens no device.
default    : write registry/runs/gpu-check.json (devices, timings, agreement, errors); exit 0 also when
             no GPU is available.
"""
import json
import os
import platform
import statistics
import sys
import time

OUT = "registry/runs/gpu-check.json"
REEXEC_MARK = "GPU_CHECK_REEXEC"


def versions(torch):
    return {
        "torch": torch.__version__,
        "hip": getattr(torch.version, "hip", None),
        "python": platform.python_version(),
        "HIP_VISIBLE_DEVICES": os.environ.get("HIP_VISIBLE_DEVICES"),
        "HSA_OVERRIDE_GFX_VERSION": os.environ.get("HSA_OVERRIDE_GFX_VERSION"),
    }


def choose_device(devices):
    """devices: list of dicts with index, name, total_memory. Returns (index or None, why).
    With two or more devices the discrete card is taken to be the one with most memory."""
    if not devices:
        return None, "no device listed"
    if len(devices) == 1:
        return devices[0]["index"], "only one device listed"
    best = max(devices, key=lambda d: d["total_memory"])
    return best["index"], "largest memory of %d devices (discrete card)" % len(devices)


def override_for(gfx):
    """HSA_OVERRIDE_GFX_VERSION value for a gfx target, or None if no override is known."""
    if not gfx:
        return None
    t = gfx.split(":")[0]
    if t in ("gfx1030", "gfx1031", "gfx1032", "gfx1034", "gfx1035", "gfx1036"):
        return "10.3.0"
    if t.startswith("gfx110") or t.startswith("gfx115"):
        return "11.0.0"
    return None


def build_record(vers, available, devices, device_used, why, env_set, timings, agreement, errors):
    return {
        "label": "informational",
        "versions": vers,
        "available": available,
        "devices": devices,
        "device_used": device_used,
        "device_used_why": why,
        "env_set_by_script": env_set,
        "timings": timings,
        "agreement": agreement,
        "errors": errors,
    }


def write_record(rec, path=OUT):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w") as f:
        json.dump(rec, f, indent=2)
        f.write("\n")


def _median_time(fn, sync, n=5):
    fn()  # warm-up
    sync()
    ts = []
    for _ in range(n):
        t = time.perf_counter()
        fn()
        sync()
        ts.append(time.perf_counter() - t)
    return statistics.median(ts)


def main(argv):
    import torch

    if "--versions" in argv:
        print(json.dumps(versions(torch)))
        return 0

    env_set = {}
    errors = {}
    devices = []
    avail = False
    idx, why = None, "not evaluated"
    try:
        avail = bool(torch.cuda.is_available())
        if avail:
            arch_list = []
            try:
                arch_list = list(torch.cuda.get_arch_list())
            except Exception as e:  # noqa
                errors["arch_list"] = repr(e)
            for i in range(torch.cuda.device_count()):
                p = torch.cuda.get_device_properties(i)
                devices.append({"index": i, "name": p.name, "total_memory": int(p.total_memory),
                                "gfx": getattr(p, "gcnArchName", None)})
            idx, why = choose_device(devices)
            gfx = next((d["gfx"] for d in devices if d["index"] == idx), None)
            base = (gfx or "").split(":")[0]
            ov = override_for(gfx)
            if (ov and arch_list and base not in arch_list
                    and not os.environ.get("HSA_OVERRIDE_GFX_VERSION")
                    and not os.environ.get(REEXEC_MARK)):
                # must be in the environment before torch loads: set it and re-exec once
                os.environ.setdefault("HSA_OVERRIDE_GFX_VERSION", ov)
                os.environ[REEXEC_MARK] = "1"
                os.execv(sys.executable, [sys.executable] + sys.argv)
            if os.environ.get(REEXEC_MARK) and os.environ.get("HSA_OVERRIDE_GFX_VERSION"):
                env_set["HSA_OVERRIDE_GFX_VERSION"] = os.environ["HSA_OVERRIDE_GFX_VERSION"]
        else:
            why = "torch.cuda.is_available() is false"
    except Exception as e:  # noqa
        errors["devices"] = repr(e)
        idx, why = None, "device listing failed"

    timings = {"cpu_threads": torch.get_num_threads()}
    agreement = {"tolerance": 1e-2}
    g = torch.Generator().manual_seed(0)
    a = torch.randn(4096, 4096, generator=g)
    b = torch.randn(4096, 4096, generator=g)
    x = torch.randn(16, 64, 128, 128, generator=g)
    w = torch.randn(64, 64, 3, 3, generator=g)
    conv = torch.nn.functional.conv2d
    cpu = {}
    for name, fn in (("matmul", lambda: a @ b), ("conv", lambda: conv(x, w, padding=1))):
        try:
            timings["cpu_%s_fp32_s" % name] = _median_time(fn, lambda: None)
            cpu[name] = fn()
        except Exception as e:  # noqa
            errors["cpu_" + name] = repr(e)

    if idx is not None:
        dev = torch.device("cuda", idx)
        sync = torch.cuda.synchronize
        ag = None
        try:
            ag, bg, xg, wg = (t.to(dev) for t in (a, b, x, w))
            sync()
        except Exception as e:  # noqa
            errors["transfer"] = repr(e)
        if ag is not None:
            def fp16():
                return ag.half() @ bg.half()

            stages = (("matmul_fp32", lambda: ag @ bg),
                      ("matmul_fp16", fp16),
                      ("conv_fp32", lambda: conv(xg, wg, padding=1)))
            for name, fn in stages:
                try:
                    timings["gpu_%s_s" % name] = _median_time(fn, sync)
                except Exception as e:  # noqa
                    errors["gpu_" + name] = repr(e)
            for name, fn in (("matmul", lambda: ag @ bg), ("conv", lambda: conv(xg, wg, padding=1))):
                try:
                    if name in cpu:
                        agreement["max_abs_diff_" + name] = float((fn().cpu() - cpu[name]).abs().max())
                except Exception as e:  # noqa
                    errors["agree_" + name] = repr(e)
            for name in ("matmul", "conv"):
                gt = timings.get("gpu_%s_fp32_s" % name)
                ct = timings.get("cpu_%s_fp32_s" % name)
                if gt and ct:
                    timings["gpu_over_cpu_" + name] = ct / gt  # speedup: cpu time / gpu time

    rec = build_record(versions(torch), avail, devices, idx, why, env_set, timings, agreement, errors)
    write_record(rec)
    print(json.dumps({"available": avail, "device_used": idx, "why": why, "n_devices": len(devices),
                      "gpu_matmul_fp32_s": timings.get("gpu_matmul_fp32_s"),
                      "gpu_matmul_fp16_s": timings.get("gpu_matmul_fp16_s"),
                      "gpu_conv_fp32_s": timings.get("gpu_conv_fp32_s"),
                      "n_errors": len(errors), "out": OUT}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
