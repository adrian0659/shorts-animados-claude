"""Escala con IA (Real-ESRGAN general x4v3) los trozos de clips que usa un plan del motor de cómic.

Para cada clip del plan: recorta la parte vertical que se ve (sin franjas de cine, con su gamma/sat),
la escala x4 con IA y la guarda en 1080x1920 en clips_hd/. Escribe plan_hd.json, que usa esos trozos.

Uso: python3 escalar_clips.py MODELO.safetensors proyectos/x/plan.json
Modelo: hf_hub_download("OzzyGT/RealESRGAN_general_x4v3", "model.safetensors")  (~2.5 s por cuadro en CPU)
"""
import json, os, subprocess, sys, time
import numpy as np, torch, spandrel
from safetensors.torch import load_file

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "comic"))
import motor_comic as mc  # noqa: E402


def main():
    pesos, ruta_plan = sys.argv[1:3]
    base = os.path.dirname(os.path.abspath(ruta_plan))
    plan = json.load(open(ruta_plan))
    torch.set_num_threads(os.cpu_count())
    modelo = spandrel.ModelLoader().load_from_state_dict(load_file(pesos)).eval().model
    tiempos, _ = mc.tiempos_tomas(plan, base)
    vistas = mc.lista_vistas(plan, tiempos)
    os.makedirs(os.path.join(base, "clips_hd"), exist_ok=True)
    nuevos = {}
    for v, t0, t1 in vistas:
        if "clip" not in v:
            continue
        ruta = os.path.join(base, v["clip"])
        vel = v.get("vel", 1.0)
        dur = (t1 - t0) * vel + 0.3
        nombre = f"clips_hd/{os.path.splitext(os.path.basename(v['clip']))[0]}_{v.get('desde', 0):.2f}_{v.get('cx', 0.5)}.mp4"
        salida = os.path.join(base, nombre)
        nuevos[(v["clip"], v.get("desde", 0), v.get("cx", 0.5))] = nombre
        if os.path.exists(salida) and mc.duracion(salida) >= dur - 0.35:
            continue
        cx = v.get("cx", 0.5)
        filtro = (f"{mc.zona_activa(ruta)}fps={mc.FPS},crop='min(iw,ih*9/16)':ih:'(iw-ow)*{cx}':0,"
                  f"eq=gamma={v.get('gamma', 1.0)}:saturation={v.get('sat', 1.0)}")
        info = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{v.get('desde', 0):.3f}", "-t", f"{dur:.3f}", "-i", ruta,
                               "-an", "-vf", filtro, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                              capture_output=True).stdout
        lec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{v.get('desde', 0):.3f}", "-t", f"{dur:.3f}", "-i", ruta,
                                "-an", "-vf", filtro, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        # tamaño del recorte: lo deduce del primer cuadro
        h = int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=height",
                                "-of", "csv=p=0", ruta], capture_output=True, text=True).stdout)
        cr = mc.zona_activa(ruta)
        if cr:
            h = int(cr.split("=")[1].split(":")[1])
        w = len(info) // 3 // h
        esc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w * 4}x{h * 4}",
                                "-r", str(mc.FPS), "-i", "-", "-vf", "scale=1080:1920:flags=lanczos", "-c:v", "libx264",
                                "-preset", "slow", "-crf", "15", "-pix_fmt", "yuv420p", salida], stdin=subprocess.PIPE)
        t, n = time.time(), 0
        with torch.inference_mode():
            while True:
                b = lec.stdout.read(w * h * 3)
                if len(b) < w * h * 3:
                    break
                x = torch.from_numpy(np.frombuffer(b, np.uint8).reshape(h, w, 3).copy()).permute(2, 0, 1).float().div(255)[None]
                y = modelo(x)[0].clamp(0, 1).permute(1, 2, 0).mul(255).round().byte().numpy()
                esc.stdin.write(y.tobytes())
                n += 1
        esc.stdin.close(); esc.wait()
        print(f"{nombre}: {n} cuadros en {time.time() - t:.0f} s", flush=True)
    for tm in plan["tomas"]:
        for v in tm.get("vinetas") or [tm]:
            if "clip" in v:
                v["clip"] = nuevos[(v["clip"], v.get("desde", 0), v.get("cx", 0.5))]
                v["desde"] = 0
                for k in ("cx", "gamma", "sat", "encaje"):
                    v.pop(k, None)
    plan["salida"] = os.path.splitext(plan.get("salida", "salida/short.mp4"))[0] + "_hd.mp4"
    json.dump(plan, open(os.path.join(base, "plan_hd.json"), "w"), ensure_ascii=False, indent=1)
    print("Listo: plan_hd.json")


if __name__ == "__main__":
    main()
