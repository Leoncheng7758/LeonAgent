"""Compare FILM CPU reproducibility in independent processes; never admit samples."""
import argparse, hashlib, importlib.metadata, io, json, os, platform, subprocess, sys, time, zlib
from pathlib import Path

MODEL = "f1d044762913d2dba32a927c12b8b03384c04efe9bc9dd4cf6cbc13f98c3ded2"
MODEL_FILES = {
    "keras_metadata.pb": "0291f451e35e62a042fa49a1341af1dc8a94632188a24a16b71a9516e9fc6853",
    "variables/variables.index": "d19bb117eb9abe6121b5711649bb7d5d1c4fe1912b9deabbdafa2be3f5a273e5",
    "saved_model.pb": "4df311e80e9a7282b362a7e93bef22a1ce4f84e7cdeda01f246894545eaaf985",
    "variables/variables.data-00000-of-00001": "8c47323923bc4826b730dd882c8c7700761aa3ac03b2c8180d3ffc82d18111f9",
}
FRAME_NAMES = ("F0.png", "F1.png", "F2.png")
RECIPE = "leonvideo.film.cpu.cache.v2"
CONFIGS = [(0, 1), (1, 1), (1, 3)]

def sha(x):
    return hashlib.sha256(x).hexdigest()

def file_sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def canonical(x):
    return json.dumps(x, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()

def hardware_signature():
    cpu = Path("/proc/cpuinfo")
    lines = cpu.read_text().split("\n\n", 1)[0].splitlines() if cpu.is_file() else []
    names = {"vendor_id", "cpu family", "model", "model name", "stepping", "microcode", "flags", "Features"}
    values = dict((k.strip(), v.strip()) for k, v in (ln.split(":", 1) for ln in lines if ":" in ln) if k.strip() in names)
    return sha(canonical([platform.machine(), platform.system(), platform.release(), values]))

def load_args():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("index", type=Path)
    p.add_argument("sample")
    p.add_argument("frames", type=Path)
    p.add_argument("archive", type=Path)
    p.add_argument("model", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--worker", nargs=2, metavar=("ONEDNN", "THREADS"), type=int)
    return p.parse_args()

def validate(args):
    row = next(e for e in json.loads(args.index.read_text())["entries"] if e["sample_id"] == args.sample)
    assert row["license"] == "CC0-1.0" and row["frame_indices"] and row["frame_sha256"]
    for name in FRAME_NAMES:
        assert file_sha(args.frames / name) == row["frame_sha256"][name], "unexpected frame bytes"
    assert file_sha(args.archive) == MODEL, "unexpected model archive"
    present = {p.relative_to(args.model).as_posix() for p in args.model.rglob("*") if p.is_file()}
    assert present == set(MODEL_FILES), "unexpected SavedModel layout"
    for name, digest in MODEL_FILES.items():
        assert file_sha(args.model / name) == digest, "unexpected SavedModel file bytes"
    return row

def worker(args, row):
    import numpy as np
    from PIL import Image
    import tensorflow as tf
    from scipy.ndimage import gaussian_filter
    d, n = args.worker
    tf.config.set_visible_devices([], "GPU")
    tf.config.threading.set_inter_op_parallelism_threads(1)
    tf.config.threading.set_intra_op_parallelism_threads(n)
    tf.config.experimental.enable_op_determinism()
    frames = [np.asarray(Image.open(args.frames / name).convert("RGB")) for name in FRAME_NAMES]
    assert all(im.shape == (256, 256, 3) for im in frames), "unexpected frame size"
    a,y,b = frames
    with tf.device("/CPU:0"):
        model = tf.saved_model.load(str(args.model))
        before = time.perf_counter()
        z = model({"x0":tf.convert_to_tensor(a[None].astype("float32")/255),
                   "x1":tf.convert_to_tensor(b[None].astype("float32")/255),
                   "time":tf.constant([[.5]],tf.float32)})["image"]
        assert "/device:CPU:" in z.device
        z = z.numpy()[0]
    elapsed = time.perf_counter() - before
    assert z.shape == (256,256,3) and np.isfinite(z).all()
    u=(np.clip(z,0,1)*255).round().astype("uint8")
    data=io.BytesIO()
    Image.fromarray(u).save(data,format="PNG",compress_level=6)
    png=data.getvalue()
    provenance={"recipe":RECIPE,"script_sha256":file_sha(Path(__file__)),
                "teacher_archive":MODEL,"saved_model":MODEL_FILES,
                "endpoint_png":{k:row["frame_sha256"][k] for k in ("F0.png","F2.png")},
                "timestep":0.5, "device":"CPU", "dtype":"float32", "shape":[256,256,3],
                "python":platform.python_version(), "hardware_sha256":hardware_signature(),
                "onednn":d,"threads":n,"interop":1,"deterministic":True,
                "png_compress_level":6,"zlib":zlib.ZLIB_RUNTIME_VERSION,
                "python_packages":{p:importlib.metadata.version(p)
                   for p in ("tensorflow-cpu","numpy","scipy","Pillow","keras")}}
    key=sha(canonical(provenance))
    assert not args.out.exists()
    with args.out.open("xb") as f:
        f.write(png)
    if u.shape != y.shape: raise ValueError("size mismatch")
    yy=y.astype("float32")/255
    ux=u.astype("float32")/255
    g=lambda x: gaussian_filter(x,(1.5,1.5,0))
    mx,my=g(ux),g(yy)
    vx,vy,c=g(ux*ux)-mx*mx,g(yy*yy)-my*my,g(ux*yy)-mx*my
    ss=float(((2*mx*my+.0001)*(2*c+.0009)/((mx*mx+my*my+.0001)*(vx+vy+.0009)))[5:-5,5:-5].mean())
    ps=float(-10*np.log10(max(1e-12,np.square(ux-yy).mean())))
    mask=np.abs(a.astype("int16")-b.astype("int16")).max(2)>22
    roi=float(-10*np.log10(max(1e-12,np.square((u[mask].astype("float32")-y[mask])/255).mean()))) if mask.any() else None
    print(json.dumps({"key":key,"png_sha256":sha(png),"rgb_sha256":sha(u.tobytes()),"inference_s":elapsed,
                      "psnr":ps,"ssim":ss,"roi_psnr":roi,"provenance":provenance},allow_nan=False))

def main():
    args=load_args()
    row=validate(args)
    if args.worker:
        worker(args,row)
        return
    import numpy as np
    from PIL import Image
    args.out.mkdir(exist_ok=False,parents=True)
    results=[]
    pixels={}
    base=[sys.executable,str(Path(__file__).resolve()),str(args.index),args.sample,str(args.frames),
          str(args.archive),str(args.model)]
    clock=time.perf_counter()
    for d,n in CONFIGS:
        rec=[]
        for iteration in (1,2):
            path=args.out / f"onednn{d}-threads{n}-run{iteration}.png"
            env=os.environ.copy()
            env.update(CUDA_VISIBLE_DEVICES="-1",TF_CPP_MIN_LOG_LEVEL="2", TF_ENABLE_ONEDNN_OPTS=str(d),
                       TF_DETERMINISTIC_OPS="1",TF_NUM_INTEROP_THREADS="1",TF_NUM_INTRAOP_THREADS=str(n),
                       OMP_NUM_THREADS=str(n),OPENBLAS_NUM_THREADS=str(n),PYTHONHASHSEED="0")
            r=json.loads(subprocess.check_output(base+[str(path),"--worker",str(d),str(n)],env=env,timeout=90))
            assert sha(path.read_bytes())==r["png_sha256"]
            rec.append(r)
        assert rec[0]["key"]==rec[1]["key"]
        results.append({"onednn":d,"threads":n,"runs":rec,"exact_within_recipe":rec[0]["png_sha256"]==rec[1]["png_sha256"],
                        "legacy_sha_match":sum(x["png_sha256"]==row["prediction_sha256"] for x in rec)})
        pixels[(d,n)]=np.asarray(Image.open(args.out / f"onednn{d}-threads{n}-run1.png")).astype("int16")
    assert len({r["runs"][0]["key"] for r in results})==len(CONFIGS), "cache recipe collision"
    pair=[]
    for i,a in enumerate(CONFIGS):
        for b in CONFIGS[i+1:]:
            diff=np.abs(pixels[a]-pixels[b])
            pair.append({"a":a,"b":b,"different_pixels":int((diff>0).any(axis=2).sum()),
                         "different_channels":int((diff>0).sum()),"max_of_255":int(diff.max())})
    report={"sample_id":args.sample,"wall_s":time.perf_counter()-clock,"actual_cpu_calls":2*len(CONFIGS),
            "results":results,"rgb_pairwise":pair,"tracked_old_cache_replaced":False,"admitted":False}
    (args.out/"report.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
    print(json.dumps(report,allow_nan=False))

if __name__=="__main__":
    main()
