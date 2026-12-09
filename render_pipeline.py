"""Render a prepared private timeline with FFmpeg; never commit source media.
Usage: python render_pipeline.py private_manifest.json output.mp4
Manifest: {"timeline":[{"kind":"video","still":"page.jpg","v":"clip.mp4",
"reg":[x,y,width,height],"dur":19.95,"audio":true}, ...]}
Still/turn jobs use an already rendered page image or a transition MP4.
"""
import argparse, json, math, pathlib, subprocess, tempfile
FPS = 24

def ffmpeg(args):
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                    "-filter_threads", "1", "-filter_complex_threads", "1"] + args,
                   check=True)

def render(jobs, output):
    with tempfile.TemporaryDirectory() as tmp:
        root = pathlib.Path(tmp)
        segments = []
        for i, j in enumerate(jobs):
            out = root / f"{i:04}.mp4"
            duration = math.ceil(float(j["dur"]) * FPS) / FPS
            common = ["-c:v", "libx264", "-preset", "ultrafast", "-crf", "23",
                      "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac",
                      "-b:a", "128k", "-ar", "48000", "-ac", "2",
                      "-t", str(duration), str(out)]
            if j["kind"] == "video":
                x,y,w,h = j["reg"]
                args = ["-loop","1","-framerate",str(FPS),"-i",j["still"],"-i",j["v"]]
                if not j["audio"]:
                    args += ["-f","lavfi","-i","anullsrc=r=48000:cl=stereo"]
                args += ["-filter_complex",
                         f"[0:v]format=yuv420p[bg];[1:v]fps={FPS},scale={w}:{h}:flags=fast_bilinear,setsar=1,format=yuv420p[v];[bg][v]overlay={x}:{y}:eof_action=repeat[out]",
                         "-map","[out]","-map","1:a:0" if j["audio"] else "2:a:0","-af","apad"]
            else:
                args = (["-i",j["transition"]] if "transition" in j else
                        ["-loop","1","-framerate",str(FPS),"-i",j["still"]])
                args += ["-f","lavfi","-i","anullsrc=r=48000:cl=stereo","-map","0:v","-map","1:a"]
            ffmpeg(args + common)
            segments.append(out)
        concat = root / "concat.txt"
        concat.write_text("".join(f"file '{p.resolve()}'\n" for p in segments))
        ffmpeg(["-f","concat","-safe","0","-i",str(concat),"-c","copy",
                "-movflags","+faststart",str(output)])
if __name__ == "__main__":
    p=argparse.ArgumentParser()
    p.add_argument("manifest"); p.add_argument("output")
    a=p.parse_args()
    render(json.loads(pathlib.Path(a.manifest).read_text())["timeline"],a.output)
